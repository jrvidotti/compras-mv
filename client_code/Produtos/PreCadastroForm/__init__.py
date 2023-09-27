from ._anvil_designer import PreCadastroFormTemplate
from anvil import *
import anvil.server
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.users
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
from anvil_extras import routing

from ...Globals import consts

@routing.route(consts.produto_pre, title=f"Pré-cadastro de {consts.produto_plural} | {consts.app_name}")
class PreCadastroForm(PreCadastroFormTemplate):
    def __init__(self, **properties):
        # Set Form properties and Data Bindings.
        self.init_components(**properties)

        self.tabulator.data = [{
            'departamento': 'ROUPAS - BOTTOMS',
            'classificacao': 'MASC - CASUAL',
            'grupo': 'CALCA',
            'modelo': 'SLIM',
            'material': 'JEANS',
            'marca': 'MAX DENIM',
            'ref_fabricante': '12301',
        }, {
            'departamento': 'ROUPAS - BOTTOMS',
            'classificacao': 'MASC - CASUAL',
            'grupo': 'CALCA',
            'modelo': 'SLIM',
            'material': 'JEANS',
            'marca': 'MAX DENIM',
            'ref_fabricante': '12302',            
        }, {
            'departamento': 'ROUPAS - BOTTOMS',
            'classificacao': 'MASC - CASUAL',
            'grupo': 'CALCA',
            'modelo': 'SLIM',
            'material': 'JEANS',
            'marca': 'MAX DENIM',
            'ref_fabricante': '12303',
        }]
        self.tabulator.columns = [
            {"title":"Name", "field": "grupo", "width":150, "editor": True},
    	 	{"title":"Age", "field":"age", "hoz_align":"left", "formatter":"progress", "editor": True},
    	 	{"title":"Favourite Color", "field":"col", "editor": "list", 'editorParams': {
                'values': ["red", "green", "blue", 'orange'], 
                # 'valuesURL': "http://myvalues.com", #//a url to load the values from
                # 'valuesLookup': "active", #//get the values from the currently active rows in this column
                # valuesLookupField:"color", //the field to lookup values from
            
                # #//General Options
                "clearable": True, 
                # itemFormatter:(label, value, item, element){
                #     //label - the text lable for the item
                #     //value - the value for the item
                #     //item - the original value object for the item
                #     //element - the DOM element for the item
            
                #     return "<strong>" + label + " </strong><br/><div>" + item.subtitle + "</div>" : "");
                # },
                # elementAttributes:{ //set attributes on input element
                #     maxlength:"10", //set the maximum character length of the input element to 10 characters
                # },
                # verticalNavigation:"hybrid", //navigate to new row when at the top or bottom of the selection list
                # sort:"asc", sort direction for the values list
                # defaultValue:"Steve Johnson", //the value that should be selected by default if the cells value is undefined
                # emptyValue:null, //the value that should be asigned to the cell if the editor is left with an empty value
                # maxWidth:true, prevent width of list item from exceeding width of cell
                "placeholderLoading": "Carregando lista...", #set custom placeholder when loading list values
                "placeholderEmpty": "Nenhum item foi encontrado", #set custom placeholder when list is empty
            
                # //Select Options (only available when autocomplete:false)
                # multiselect:true, //allow selection of multiple items from the list
            
                # //Autocomplete Options (only available when autocomplete:true)
                "autocomplete": True, #//enable autocomplete mode,
                # filterFunc:function(term, label, value, item){ //replace built in filter function with custom
                #     //term - the string being searched for
                #     //label - the text lable for the item
                #     //value - the value for the item
                #     //item - the original value object for the item
            
                #     return label === term;
                # },
                # filterRemote:true, //pass filter term to remote server in request instead of filtering
                # filterDelay:100, //delay in milliseconds after typing before filter begins
                # allowEmpty:true, //allow the user to leave the cell empty
                "listOnEmpty": True, #//show all values in the list if the input is empty
                # mask:"AAA-999", //apply input mask to text entry
                "freetext": True, #//allow the user to set the value of the cell to a free text entry
            }},
    	 	{"title":"Date Of Birth", "field":"dob", "sorter":"date", "hoz_align":"center", "editor": True},
        ]

    def form_show(self, **event_args):
        """This method is called when the column panel is shown on the screen"""
        pass
        