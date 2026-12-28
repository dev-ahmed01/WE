"""solution_archive module (Solution Archive) -- the brain (function file).

Defines the module's admin add/edit form, its database table, and drives
the front-end template. One module = this file + solution_archive_template.py; there are
no per-element files and no separate dashboard logic (it lives here). The
shared look comes from elements/. Reference only; not used by the build.
"""
from solution_archive_template import SECTIONS  # noqa: F401

MODULE = 'solution_archive'

# Singleton: one page only (won't multiply) vs a module that has many pages.
SINGLETON = True

# The add/edit form shown in the admin dashboard for this module.
ADMIN_FORM = [
    {
        "name": "catalogue",
        "label": "Catalogue",
        "type": "repeater"
    },
    {
        "name": "cta_heading",
        "label": "Cta heading",
        "type": "text"
    },
    {
        "name": "hero_heading",
        "label": "Hero heading",
        "type": "text"
    },
    {
        "name": "hero_subcopy",
        "label": "Hero subcopy",
        "type": "textarea"
    }
]

# The database table this module stores its content in.
DATABASE_TABLE = {
    "name": "solution_archive",
    "columns": [
        {
            "name": "catalogue",
            "type": "json"
        },
        {
            "name": "cta_heading",
            "type": "varchar(300)"
        },
        {
            "name": "hero_heading",
            "type": "varchar(300)"
        },
        {
            "name": "hero_subcopy",
            "type": "text"
        }
    ]
}


def template():
    """Drive the front-end template: the section composition to render."""
    return SECTIONS
