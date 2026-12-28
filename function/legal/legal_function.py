"""legal module -- the brain (function file).

Defines the module's admin add/edit form, its database table, and drives
the front-end template. One module = this file + legal_template.py; there are
no per-element files and no separate dashboard logic (it lives here). The
shared look comes from elements/. Reference only; not used by the build.
"""
from legal_template import SECTIONS  # noqa: F401

MODULE = 'legal'

# Singleton: one page only (won't multiply) vs a module that has many pages.
SINGLETON = False

# The add/edit form shown in the admin dashboard for this module.
ADMIN_FORM = [
    {
        "name": "link",
        "label": "Link",
        "type": "text"
    },
    {
        "name": "list",
        "label": "List item",
        "type": "repeater"
    },
    {
        "name": "paragraph",
        "label": "Paragraph",
        "type": "textarea"
    },
    {
        "name": "section_heading",
        "label": "Section heading",
        "type": "text"
    },
    {
        "name": "subheading",
        "label": "Subheading",
        "type": "text"
    },
    {
        "name": "title",
        "label": "Title",
        "type": "text"
    },
    {
        "name": "updated_line",
        "label": "Updated line",
        "type": "text"
    }
]

# The database table this module stores its content in.
DATABASE_TABLE = {
    "name": "legal_pages",
    "columns": [
        {
            "name": "link",
            "type": "varchar(300)"
        },
        {
            "name": "list",
            "type": "json"
        },
        {
            "name": "paragraph",
            "type": "text"
        },
        {
            "name": "section_heading",
            "type": "varchar(300)"
        },
        {
            "name": "subheading",
            "type": "varchar(300)"
        },
        {
            "name": "title",
            "type": "varchar(300)"
        },
        {
            "name": "updated_line",
            "type": "varchar(300)"
        }
    ]
}


def template():
    """Drive the front-end template: the section composition to render."""
    return SECTIONS
