from anvil import *
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
# from .Input import Input
from ..nested_dict import nested_dict
from .FormInput import FormInput
from .RowTemplate import RowTemplate

def form_builder(container, inputs, validate_event, initial_data = {}, parent_key = ""):
    output_fields = []
    initial_data = nested_dict(initial_data)
    for entry in inputs:
        if type(entry) == dict:
            if entry["type"] == "section" or entry["type"] == "form_list":
                section_card = ColumnPanel(role="outlined-card")
                title_label = Label(text=entry["label"], role="title")
                section_card.add_component(title_label)

                if entry["type"] == "section":
                    output_fields += form_builder(
                        container=section_card, 
                        inputs=entry["content"],
                        validate_event=validate_event,
                        initial_data=initial_data,
                        parent_key=parent_key,
                    )
                else: 
                    form_list = ColumnPanel()
                    for i, data_row in enumerate(initial_data.get_value(entry["key"])):
                        output_fields += form_builder(
                            container=form_list, 
                            inputs=entry["content"],
                            validate_event=validate_event,
                            initial_data=nested_dict(data_row),
                            parent_key=f"{entry['key']}.{i}",
                        )
                    section_card.add_component(form_list)
                container.add_component(section_card)
            else:
                input = FormInput(**{**entry, 'key': f"{parent_key}{entry['key']}"})
                input.add_event_handler("validate", validate_event)
                input.value = initial_data.get_value(entry['key'])
                output_fields.append(input)
                container.add_component(input)
        elif type(entry) == list:
            row_container = FlowPanel()
            for sub_entry in entry:
                if type(sub_entry) != dict:
                    raise Exception(f"Input em fornecedor invalido: {sub_entry}")
                input = FormInput(**{**sub_entry, 'key': f"{parent_key}{sub_entry['key']}"})
                input.add_event_handler("validate", validate_event)
                input.value = initial_data.get_value(sub_entry['key'])
                output_fields.append(input)
                row_container.add_component(input, expand=True)
            container.add_component(row_container)
        else:
            raise Exception(f"Input em fornecedor invalido: {entry}")
    return output_fields
