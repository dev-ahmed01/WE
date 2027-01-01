"""Static locations directory module bound to the approved HTML."""
from locations_index_template import SECTIONS

MODULE = "locations_index"
SINGLETON = True
ADMIN_FORM = [
    {"name": "hero_heading", "label": "Hero heading", "type": "text"},
    {"name": "help_heading", "label": "Location help heading", "type": "text"},
    {"name": "help_body", "label": "Location help paragraph", "type": "textarea"},
]
DATABASE_TABLE = {
    "name": "locations_index_pages",
    "columns": [
        {"name": "hero_heading", "type": "varchar(300)"},
        {"name": "help_heading", "type": "varchar(300)"},
        {"name": "help_body", "type": "text"},
    ],
}
PUBLIC_TEMPLATE = "/locations/"
PUBLIC_BINDINGS = {
    "hero_heading": {"selector": "main h1"},
    "help_heading": {"selector": "#we-location-help-title"},
    "help_body": {"selector": ".we-location-help-glass p"},
}

def template():
    return SECTIONS
