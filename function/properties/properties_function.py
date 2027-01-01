"""properties module -- the brain (function file).

Defines the module's admin add/edit form, its database table, and drives
the front-end template. One module = this file + properties_template.py; there are
no per-element files and no separate dashboard logic (it lives here). The
shared look comes from elements/. Reference only; not used by the build.
"""
from properties_template import SECTIONS  # noqa: F401

MODULE = 'properties'

# Singleton: one page only (won't multiply) vs a module that has many pages.
SINGLETON = False

# The add/edit form shown in the admin dashboard for this module.
ADMIN_FORM = [
    {
        "name": "about_body",
        "label": "About body",
        "type": "textarea"
    },
    {
        "name": "about_heading",
        "label": "About heading",
        "type": "textarea"
    },
    {
        "name": "amenity",
        "label": "Amenity item",
        "type": "repeater"
    },
    {
        "name": "hero_address",
        "label": "Hero address",
        "type": "text"
    },
    {
        "name": "hero_heading",
        "label": "Hero heading",
        "type": "text"
    },
    {
        "name": "highlight",
        "label": "Highlight",
        "type": "repeater"
    },
    {
        "name": "map_embed",
        "label": "Map embed",
        "type": "text"
    },
    {
        "name": "room",
        "label": "Room",
        "type": "repeater"
    }
]

# The database table this module stores its content in.
DATABASE_TABLE = {
    "name": "properties",
    "columns": [
        {
            "name": "about_body",
            "type": "text"
        },
        {
            "name": "about_heading",
            "type": "text"
        },
        {
            "name": "amenity",
            "type": "json"
        },
        {
            "name": "hero_address",
            "type": "varchar(300)"
        },
        {
            "name": "hero_heading",
            "type": "varchar(300)"
        },
        {
            "name": "highlight",
            "type": "json"
        },
        {
            "name": "map_embed",
            "type": "varchar(300)"
        },
        {
            "name": "room",
            "type": "json"
        }
    ]
}


def template():
    """Drive the front-end template: the section composition to render."""
    return SECTIONS

# Approved built site page used as the immutable visual base.
# All editable content is applied to this layout without replacing its CSS/JS.
PUBLIC_TEMPLATE = "/workspaces/"
PUBLIC_BINDINGS = {
    "hero_heading": {
        "selector": "#hp-title"
    },
    "hero_address": {
        "selector": ".hp-sub"
    },
    "about_heading": {
        "selector": "#property-about h2"
    },
    "about_body": {
        "selector": "#property-about p"
    },
    "amenity": {
        "selector": "#amenities .we-am__item"
    },
    "highlight": {
        "selector": "#highlights .we-hl__card"
    },
    "map_embed": {
        "selector": "#locations iframe"
    },
    "room": {
        "selector": "#solutions .we-solution-tab"
    }
}

CHROME_BINDINGS = {
    "nav": "property_nav",
    "footer": "property_footer"
}
