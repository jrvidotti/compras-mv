from anvil import *
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
# from .Input import Input
from ..nested_dict import nested_dict
from .build_input import build_input

def form_builder(container, inputs, validate_event, initial_data = {}):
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
                    )
                # else: # section
                #   x = RepeatingPanel()

                container.add_component(section_card)
            else:
                # input = Input(**entry)
                input = build_input(**entry)
                # input.add_event_handler("validate", validate_event)
                # input.value = initial_data.get_value(entry['key'])
                output_fields.append(input)
                container.add_component(input)
        elif type(entry) == list:
            row_container = FlowPanel()
            for sub_entry in entry:
                if type(sub_entry) != dict:
                    raise Exception(f"Input em fornecedor invalido: {sub_entry}")
                # input = Input(**sub_entry)
                input = build_input(**sub_entry)
                # input.add_event_handler("validate", validate_event)
                # input.value = initial_data.get_value(sub_entry['key'])
                output_fields.append(input)
                row_container.add_component(input, expand=True)
            container.add_component(row_container)
        else:
            raise Exception(f"Input em fornecedor invalido: {entry}")
    return output_fields
