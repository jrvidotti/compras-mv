from collections import namedtuple
import types

import anvil.server

from .utils import check_email, validate_cnpj

invalid_type_msg = "Tipo inválido"
validation_error_msg = "Existem erros de validação"


class ValidationError(Exception):
    def __init__(self, field: str, message: str):
        super().__init__(f"{message} ({field})")
        self.field = field
        self.msg = message


class TypeValidationError(ValidationError):
    def __init__(self, field: str, message: str = invalid_type_msg):
        super().__init__(field, message)


class ValueValidationError(ValidationError):
    pass


class ValidationErrors(anvil.server.AnvilWrappedError):
    """
    ValidationErrors is a custom exception that can be raised by DataRow.validate method.

    It is used to return a list of validation errors of a object to the client, so it can be displayed in the UI.

    It is also used to return a list of errors to the server, so it can be logged.

    Each error can be a TypeValidationError or a ValueValidationError. Both inherit from ValidationError.

    TypeValidationError is raised when the type of a field is invalid.

    ValueValidationError is raised when the value of a field is invalid.
    """

    def __init__(self, message: str = validation_error_msg, errors: list = []):
        super().__init__(message)
        self.errors = errors


anvil.server._register_exception_type("ValidationErrors", ValidationErrors)


Field = namedtuple(
    "Field",
    [
        "name",
        "type",
        "validators",
        "options",
    ],
    defaults=[None, str, [], None],
)


class DataRow(dict):
    fields: list = []

    def __init__(self, **data):
        super().__init__(**data)

    def __setattr__(self, name: str, value):
        if name not in [field.name for field in self.fields]:
            raise AttributeError(
                f"{self.__class__.__name__} does not have attribute {name}"
            )
        self[name] = value

    def __getattr__(self, name: str):
        if name not in [field.name for field in self.fields]:
            raise AttributeError(
                f"{self.__class__.__name__} does not have attribute {name}"
            )
        return self.get(name)

    def __delattr__(self, name: str):
        if name not in [field.name for field in self.fields]:
            raise AttributeError(
                f"{self.__class__.__name__} does not have attribute {name}"
            )
        if name in self:
            del self[name]

    def validate(self):
        errors = []
        for field in self.fields:
            value = getattr(self, field.name)
            # if value is not None, validate type
            type_error = None
            if value is not None:
                # if field.type is a GenericAlias (e.g. list[str]), get the origin type (e.g. list, dict, etc.)
                is_generic_alias = type(field.type) == types.GenericAlias
                t = field.type.__origin__ if is_generic_alias else field.type
                if not isinstance(value, t):
                    type_error = TypeValidationError(field.name, invalid_type_msg)
                if is_generic_alias and t == list:
                    for i, r in enumerate(value):
                        if not isinstance(r, field.type.__args__):
                            # item type is invalid
                            type_error = TypeValidationError(
                                field.name, invalid_type_msg
                            )
                            break
                        else:
                            try:
                                # if item has validate method, run it and catch errors if any
                                hasattr(r, "validate") and r.validate()
                            except ValidationErrors as e:
                                for err in e.errors:
                                    err.field = f"{field.name}.{i}.{err.field}"
                                    errors.append(err)

            # if has type error, don't run other validators
            if type_error:
                errors.append(type_error)
            else:
                if field.validators:
                    for validator in field.validators:
                        error = validator(value)
                        if error:
                            errors.append(ValueValidationError(field.name, error))
                            # if error, don't run other validators
                            break
        if len(errors):
            raise ValidationErrors(validation_error_msg, errors)

    def save(self):
        if "id" not in [field.name for field in self.fields]:
            raise AttributeError(
                f"{self.__class__.__name__} does not support this method"
            )
        self.id = anvil.server.call(f"{self.__class__.__name__.lower()}_save", self)

    def delete(self):
        if "id" not in [field.name for field in self.fields]:
            raise AttributeError(
                f"{self.__class__.__name__} does not support this method"
            )
        anvil.server.call(f"{self.__class__.__name__.lower()}_delete", self.id)
        self.id = None

    @classmethod
    def get_by_id(cls, id):
        resp: DataRow = anvil.server.call(f"{cls.__name__.lower()}_get", id)
        return resp

    def to_dict(self):
        # TODO: to_dict and from_dict has the same logic, maybe it can be refactored
        dct = {}
        for field in self.fields:
            value = self.get(field.name)
            if value is not None:
                field_type = type(value)
                if issubclass(field_type, DataRow):
                    dct[field.name] = value.to_dict()
                else:
                    # if field.type is a GenericAlias (e.g. list[str]), get the origin type (e.g. list, dict, etc.)
                    is_generic_alias = field_type == types.GenericAlias
                    if is_generic_alias:
                        cls_origin = field_type.__origin__
                        cls_arg = field_type.__args__[0]
                        if cls_origin == list and issubclass(cls_arg, DataRow):
                            dct[field.name] = [r.to_dict() for r in value]
                if not dct.get(field.name):
                    dct[field.name] = value

        return dct

    @classmethod
    def from_dict(cls, data):
        dct = {}
        for field in cls.fields:
            value = data.get(field.name)
            if value is not None:
                field_type = field.type
                if issubclass(field_type, DataRow):
                    data[field.name] = field_type.from_dict(value)
                else:
                    # if field.type is a GenericAlias (e.g. list[str]), get the origin type (e.g. list, dict, etc.)
                    is_generic_alias = field_type == types.GenericAlias
                    if is_generic_alias:
                        cls_origin = field_type.__origin__
                        cls_arg = field_type.__args__[0]
                        if cls_origin == list and issubclass(cls_arg, DataRow):
                            data[field.name] = [cls_arg.from_dict(r) for r in value]
                if not dct.get(field.name):
                    dct[field.name] = value

        return cls(**dct)

    def __serialize__(self, global_data=None):
        return self.to_dict()

    @classmethod
    def __new_deserialized__(cls, data, global_data=None):
        return cls.from_dict(data)


def is_required(message=None):
    def fn(value):
        if value is None:
            return message or "Atributo obrigatório"

    return fn


def is_email(message=None):
    def fn(value):
        if value and not check_email(value):
            return message or "E-mail inválido"

    return fn


def has_min_length(min_length, message=None):
    def fn(value):
        if not value or len(value) < min_length:
            return message or f"Tamanho mínimo: {min_length}"

    return fn


def has_valid_cnpj(message=None):
    def fn(value):
        if not validate_cnpj(value):
            return message or "CNPJ inválido"

    return fn
