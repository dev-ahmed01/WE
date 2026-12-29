"""Home is a fixed public page: one row, defined by this function file.

The master site design is preserved in do-not-touch/source/pages/static/;
this schema defines editable content but does not replace its approved renderer.
"""
from home_template import SECTIONS
MODULE = "home"
SINGLETON = True
ADMIN_FORM = [
    {
        "name": "hero_heading",
        "label": "Hero heading",
        "type": "text"
    },
    {
        "name": "hero_intro",
        "label": "Hero introduction",
        "type": "textarea"
    },
    {
        "name": "office_spaces_heading",
        "label": "Office spaces heading",
        "type": "text"
    },
    {
        "name": "highlights",
        "label": "Highlights",
        "type": "repeater"
    },
    {
        "name": "solutions",
        "label": "Solutions",
        "type": "repeater"
    },
    {
        "name": "locations",
        "label": "Locations",
        "type": "repeater"
    }
]
DATABASE_TABLE = {"name": "home_pages", "columns": [
    {
        "name": "hero_heading",
        "type": "varchar(300)"
    },
    {
        "name": "hero_intro",
        "type": "text"
    },
    {
        "name": "office_spaces_heading",
        "type": "varchar(300)"
    },
    {
        "name": "highlights",
        "type": "json"
    },
    {
        "name": "solutions",
        "type": "json"
    },
    {
        "name": "locations",
        "type": "json"
    }
]}
def template():
    return SECTIONS

# Approved built site page used as the immutable visual base.
# All editable content is applied to this layout without replacing its CSS/JS.
PUBLIC_TEMPLATE = "/"
PUBLIC_BINDINGS = {
    "hero_heading": {
        "selector": ".hero h1"
    },
    "hero_intro": {
        "selector": ".hero .main p"
    },
    "office_spaces_heading": {
        "selector": "#home-solutions-title"
    },
    "highlights": {
        "selector": ".hero-tag"
    },
    "solutions": {
        "selector": ".home-solution-group"
    },
    "locations": {
        "selector": "#locations .lk-property-card"
    }
}
