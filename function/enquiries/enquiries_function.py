"""enquiries module -- the brain (function file).

Defines the module's admin add/edit form, its database table, and drives
the front-end template. One module = this file + enquiries_template.py; there are
no per-element files and no separate dashboard logic (it lives here). The
shared look comes from elements/. Reference only; not used by the build.
"""
from enquiries_template import SECTIONS  # noqa: F401

MODULE = 'enquiries'

# Singleton: one page only (won't multiply) vs a module that has many pages.
SINGLETON = True

# The add/edit form shown in the admin dashboard for this module.
ADMIN_FORM = [
    {
        "name": "about_block",
        "label": "About block",
        "type": "textarea"
    },
    {
        "name": "clientele_logo",
        "label": "Clientele logo",
        "type": "image"
    },
    {
        "name": "faqs",
        "label": "FAQs",
        "type": "repeater"
    },
    {
        "name": "form_consent_checkbox",
        "label": "Form consent checkbox",
        "type": "checkbox"
    },
    {
        "name": "form_field",
        "label": "Form field",
        "type": "text"
    },
    {
        "name": "form_heading",
        "label": "Form heading",
        "type": "text"
    },
    {
        "name": "hero_heading",
        "label": "Hero heading",
        "type": "text"
    }
]

# The database table this module stores its content in.
DATABASE_TABLE = {
    "name": "lead_submissions",
    "columns": [
        {
            "name": "about_block",
            "type": "text"
        },
        {
            "name": "clientele_logo",
            "type": "varchar(500)"
        },
        {
            "name": "faqs",
            "type": "json"
        },
        {
            "name": "form_consent_checkbox",
            "type": "boolean"
        },
        {
            "name": "form_field",
            "type": "varchar(300)"
        },
        {
            "name": "form_heading",
            "type": "varchar(300)"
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
