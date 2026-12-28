"""error module -- the brain (function file).

Defines the module's admin add/edit form, its database table, and drives
the front-end template. One module = this file + error_template.py; there are
no per-element files and no separate dashboard logic (it lives here). The
shared look comes from elements/. Reference only; not used by the build.
"""
from error_template import SECTIONS  # noqa: F401

MODULE = 'error'

# Singleton: one page only (won't multiply) vs a module that has many pages.
SINGLETON = True

# The add/edit form shown in the admin dashboard for this module.
ADMIN_FORM = [
    {
        "name": "heading",
        "label": "Heading",
        "type": "text"
    },
    {
        "name": "message",
        "label": "Message",
        "type": "textarea"
    }
]

# The database table this module stores its content in.
DATABASE_TABLE = {
    "name": "error_pages",
    "columns": [
        {
            "name": "heading",
            "type": "varchar(300)"
        },
        {
            "name": "message",
            "type": "text"
        }
    ]
}


def template():
    """Drive the front-end template: the section composition to render."""
    return SECTIONS
