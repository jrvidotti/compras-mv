from anvil import *
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
# from .Input import Input
from ..nested_dict import nested_dict
from .FormInput import FormInput

def form_builder(container, inputs, validate_event, initial_data = {}):
    output_fields = []
    initial_data = nested_dict(initial_data)
    for entry in inputs:
        if type(entry) == dict:
            if entry["type"] == "section":
                section_card = ColumnPanel(role="outlined-card")
                section_card.add_component(Label(text=entry["label"], role="title"))
                output_fields += form_builder(
                    container=section_card, 
                    inputs=entry["content"],
                    validate_event=validate_event,
                    initial_data=initial_data,
                )
                container.add_component(section_card)
            else:
                input = FormInput(**entry)
                input.add_event_handler("validate", validate_event)
                input.value = initial_data.get_value(entry['key'])
                output_fields.append(input)
                container.add_component(input, expand=True)
        elif type(entry) == list:            
            row_container = FlowPanel()
            output_fields += form_builder(
                container=row_container, 
                inputs=entry,
                validate_event=validate_event,
                initial_data=initial_data,
            )
            container.add_component(row_container)
        else:
            raise Exception(f"Invalid form config entry: {entry}")
    return output_fields
