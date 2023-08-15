from anvil import *
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
# from .Input import Input
from ..nested_dict import nested_dict
from .FormInput import FormInput
from .RowTemplate import RowTemplate

def form_builder(container, inputs, validate_event, initial_data = {}, parent_key = "", expand = False):
    output_fields = []
    initial_data = nested_dict(initial_data)
    for entry in inputs:
        if type(entry) == dict:
            if entry["type"] == "section" or entry["type"] == "form_list":
                section_card = ColumnPanel(role="outlined-card")
                header_panel = FlowPanel()
                header_panel.add_component(Label(text=entry["label"], role="title"))
                section_card.add_component(header_panel)

                if entry["type"] == "section":
                    output_fields += form_builder(
                        container=section_card, 
                        inputs=entry["content"],
                        validate_event=validate_event,
                        initial_data=initial_data,
                        parent_key=parent_key,
                    )
                else: 
                    header_panel.add_component(Button(text="Adicionar", role="outlined-button"))
                    form_list = ColumnPanel()
                    list_data = initial_data.get_value(entry["key"])
                    for i, data_row in enumerate(list_data):
                        output_fields += form_builder(
                            container=form_list, 
                            inputs=entry["content"],
                            validate_event=validate_event,
                            initial_data=nested_dict(data_row),
                            parent_key=f"{entry['key']}.{i}.",
                        )
                        components = form_list.get_components()
                        btn_delete = Link(text="", icon="fa:trash-o", role="centered")
                        def handle_delete(**event_args):
                            components[-1].remove_from_parent()
                            list_data.pop(i)
                        btn_delete.add_event_handler('click', handle_delete)
                        components[-1].add_component(btn_delete)
                    section_card.add_component(form_list)
                container.add_component(section_card)
            else:
                input = FormInput(**{**entry, 'key': f"{parent_key}{entry['key']}"})
                input.add_event_handler("validate", validate_event)
                input.value = initial_data.get_value(entry['key'])
                output_fields.append(input)
                container.add_component(input, expand=expand)
        elif type(entry) == list:            
            row_container = FlowPanel()
            output_fields += form_builder(
                container=row_container, 
                inputs=entry,
                validate_event=validate_event,
                initial_data=initial_data,
                parent_key=parent_key,
                expand=True
            )
            # for sub_entry in entry:
            #     if type(sub_entry) != dict:
            #         raise Exception(f"Input em fornecedor invalido: {sub_entry}")
            #     input = FormInput(**{**sub_entry, 'key': f"{parent_key}{sub_entry['key']}"})
            #     input.add_event_handler("validate", validate_event)
            #     input.value = initial_data.get_value(sub_entry['key'])
            #     output_fields.append(input)
            #     row_container.add_component(input, expand=True)
            container.add_component(row_container)
        else:
            raise Exception(f"Input em fornecedor invalido: {entry}")
    return output_fields
