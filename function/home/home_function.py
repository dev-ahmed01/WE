"""home module -- the brain (function file).

Defines the module's admin add/edit form, its database table, and drives
the front-end template. One module = this file + home_template.py; there are
no per-element files and no separate dashboard logic (it lives here). The
shared look comes from elements/. Reference only; not used by the build.
"""
from home_template import SECTIONS  # noqa: F401

MODULE = 'home'

# Singleton: one page only (won't multiply) vs a module that has many pages.
SINGLETON = True

# The add/edit form shown in the admin dashboard for this module.
ADMIN_FORM = [
    {
        "name": "amenity",
        "label": "Amenity",
        "type": "repeater"
    },
    {
        "name": "clientele_logo",
        "label": "Clientele logo",
        "type": "image"
    },
    {
        "name": "findfit",
        "label": "Findfit",
        "type": "repeater"
    },
    {
        "name": "hero_heading",
        "label": "Hero heading",
        "type": "text"
    },
    {
        "name": "hero_heading_accent",
        "label": "Hero heading accent",
        "type": "text"
    },
    {
        "name": "hero_subtitle",
        "label": "Hero subtitle",
        "type": "textarea"
    },
    {
        "name": "hero_wordmask",
        "label": "Hero wordmask",
        "type": "text"
    },
    {
        "name": "section_heading",
        "label": "Section heading",
        "type": "text"
    },
    {
        "name": "stories_quote",
        "label": "Stories quote",
        "type": "textarea"
    }
]

# The database table this module stores its content in.
DATABASE_TABLE = {
    "name": "home_page",
    "columns": [
        {
            "name": "amenity",
            "type": "json"
        },
        {
            "name": "clientele_logo",
            "type": "varchar(500)"
        },
        {
            "name": "findfit",
            "type": "json"
        },
        {
            "name": "hero_heading",
            "type": "varchar(300)"
        },
        {
            "name": "hero_heading_accent",
            "type": "varchar(300)"
        },
        {
            "name": "hero_subtitle",
            "type": "text"
        },
        {
            "name": "hero_wordmask",
            "type": "varchar(300)"
        },
        {
            "name": "section_heading",
            "type": "varchar(300)"
        },
        {
            "name": "stories_quote",
            "type": "text"
        }
    ]
}


def template():
    """Drive the front-end template: the section composition to render."""
    return SECTIONS
