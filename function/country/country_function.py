"""country module -- the brain (function file).

Defines the module's admin add/edit form, its database table, and drives
the front-end template. One module = this file + country_template.py; there are
no per-element files and no separate dashboard logic (it lives here). The
shared look comes from elements/. Reference only; not used by the build.
"""
from country_template import SECTIONS  # noqa: F401

MODULE = 'country'

# Singleton: one page only (won't multiply) vs a module that has many pages.
SINGLETON = False

# The add/edit form shown in the admin dashboard for this module.
ADMIN_FORM = [
    {
        "name": "benefits",
        "label": "Benefits",
        "type": "repeater"
    },
    {
        "name": "benefits_heading",
        "label": "Benefits heading",
        "type": "text"
    },
    {
        "name": "city",
        "label": "City",
        "type": "repeater"
    },
    {
        "name": "hero_heading",
        "label": "Hero heading",
        "type": "text"
    }
]

# The database table this module stores its content in.
DATABASE_TABLE = {
    "name": "country_pages",
    "columns": [
        {
            "name": "benefits",
            "type": "json"
        },
        {
            "name": "benefits_heading",
            "type": "varchar(300)"
        },
        {
            "name": "city",
            "type": "json"
        },
        {
            "name": "hero_heading",
            "type": "varchar(300)"
        }
    ]
}


def template():
    """Drive the front-end template: the section composition to render."""
    return SECTIONS
