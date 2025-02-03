import anvil.server
import functools
from itertools import cycle
import re


def parse_number_list(str, sep):
    # raises value ValueError
    if not str.strip():
        return []
    return list(
        map(lambda n: float(n.strip()), str.strip().replace(",", ".").split(sep))
    )


def calculate_cumulative_discount(str):
    # 10+10+10 = 27.1
    # raises value ValueError
    discounts = parse_number_list(str, "+")
    return 100 - functools.reduce(
        lambda val, disc: val * (1 - disc / 100),
        discounts,
        100,
    )


def calculate_average_period(str):
    # 30/60/90/120 = 75.0
    # raises value ValueError
    periods = parse_number_list(str, "/")
    if len(periods) == 0:
        return 0
    return sum(periods) / len(periods)


def validate_cnpj(cnpj: str) -> bool:
    LENGTH_CNPJ = 14
    cnpj = cnpj.replace(".", "").replace("/", "").replace("-", "")

    if len(cnpj) != LENGTH_CNPJ:
        return False

    if cnpj in (c * LENGTH_CNPJ for c in "1234567890"):
        return False

    cnpj_r = cnpj[::-1]
    for i in range(2, 0, -1):
        cnpj_enum = zip(cycle(range(2, 10)), cnpj_r[i:])
        dv = sum(map(lambda x: int(x[1]) * x[0], cnpj_enum)) * 10 % 11
        if cnpj_r[i - 1 : i] != str(dv % 10):
            return False

    return True


def format_as_cnpj(text):
    cpf = "".join(re.findall(r"\d+", text))
    if len(cpf) == 14:
        return "".join(
            [cpf[0:2], ".", cpf[2:5], ".", cpf[5:8], "/", cpf[8:12], "-", cpf[12:14]]
        )
    return None


def format_as_cpf(text):
    cpf = "".join(re.findall(r"\d+", text))
    if len(cpf) == 11:
        return "".join([cpf[0:3], ".", cpf[3:6], ".", cpf[6:9], "-", cpf[9:11]])
    return None


def to_upper(x):
    try:
        return x.strip().upper()
    except Exception:
        return x


def form_config_prefix_key(form_config: list, prefix: str):
    def map_fn(item):
        if type(item) == list:
            return [*list(map(map_fn, item))]
        elif type(item) == dict:
            item = {**item}
            if "key" in item:
                item["key"] = f"{prefix}{item['key']}"
            return item
        raise Exception("form_config must be a list or dict")

    return list(map(map_fn, [*form_config]))


def check_email(email):
    if not email:
        return False
    email_regex = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b"
    return bool(re.fullmatch(email_regex, email))
