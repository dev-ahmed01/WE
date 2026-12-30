"""solution module -- the brain (function file).

Defines the module's admin add/edit form, its database table, and drives
the front-end template. One module = this file + solution_template.py; there are
no per-element files and no separate dashboard logic (it lives here). The
shared look comes from elements/. Reference only; not used by the build.
"""
from solution_template import SECTIONS  # noqa: F401

MODULE = 'solution'

# Singleton: one page only (won't multiply) vs a module that has many pages.
SINGLETON = False

# The add/edit form shown in the admin dashboard for this module.
ADMIN_FORM = [
    {
        "name": "benefits_row",
        "label": "Benefits row",
        "type": "text"
    },
    {
        "name": "faqs",
        "label": "FAQs",
        "type": "repeater"
    },
    {
        "name": "hero_heading",
        "label": "Hero heading",
        "type": "text"
    },
    {
        "name": "hero_offer_ticket",
        "label": "Hero offer ticket",
        "type": "text"
    },
    {
        "name": "options",
        "label": "Options",
        "type": "repeater"
    },
    {
        "name": "steps",
        "label": "Steps",
        "type": "repeater"
    },
    {
        "name": "values",
        "label": "Values",
        "type": "repeater"
    },
    {
        "name": "values_heading",
        "label": "Values heading",
        "type": "text"
    }
]

# The database table this module stores its content in.
DATABASE_TABLE = {
    "name": "solutions",
    "columns": [
        {
            "name": "benefits_row",
            "type": "varchar(300)"
        },
        {
            "name": "faqs",
            "type": "json"
        },
        {
            "name": "hero_heading",
            "type": "varchar(300)"
        },
        {
            "name": "hero_offer_ticket",
            "type": "varchar(300)"
        },
        {
            "name": "options",
            "type": "json"
        },
        {
            "name": "steps",
            "type": "json"
        },
        {
            "name": "values",
            "type": "json"
        },
        {
            "name": "values_heading",
            "type": "varchar(300)"
        }
    ]
}


def template():
    """Drive the front-end template: the section composition to render."""
    return SECTIONS

# Approved built site page used as the immutable visual base.
# All editable content is applied to this layout without replacing its CSS/JS.
PUBLIC_TEMPLATE = "/managed-office/one-person-office/"
PUBLIC_BINDINGS = {
    "hero_heading": {
        "selector": "#heroTitle"
    },
    "hero_offer_ticket": {
        "selector": ".ticket-title"
    },
    "benefits_row": {
        "selector": "#benefits .bn-row-heading"
    },
    "values_heading": {
        "selector": "#valuesTitle"
    },
    "values": {
        "selector": "#values .we-hl__card"
    },
    "options": {
        "selector": "#options .sol-card"
    },
    "steps": {
        "selector": "#how-it-works .hs-step"
    },
    "faqs": {
        "selector": "#faqs .faq-item"
    }
}
