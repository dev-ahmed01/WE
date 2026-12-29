"""category module -- the brain (function file).

Defines the module's admin add/edit form, its database table, and drives
the front-end template. One module = this file + category_template.py; there are
no per-element files and no separate dashboard logic (it lives here). The
shared look comes from elements/. Reference only; not used by the build.
"""
from category_template import SECTIONS  # noqa: F401

MODULE = 'category'

# Singleton: one page only (won't multiply) vs a module that has many pages.
SINGLETON = False

# The add/edit form shown in the admin dashboard for this module.
ADMIN_FORM = [
    {
        "name": "benefits_eyebrow",
        "label": "Benefits eyebrow",
        "type": "text"
    },
    {
        "name": "benefits_row",
        "label": "Benefits row",
        "type": "text"
    },
    {
        "name": "consultation_banner",
        "label": "Consultation banner",
        "type": "text"
    },
    {
        "name": "consultation_offer_ticket",
        "label": "Consultation offer ticket",
        "type": "text"
    },
    {
        "name": "enquiry_value",
        "label": "Enquiry value",
        "type": "repeater"
    },
    {
        "name": "hero_heading",
        "label": "Hero heading",
        "type": "text"
    },
    {
        "name": "hero_intro",
        "label": "Hero intro",
        "type": "textarea"
    },
    {
        "name": "locations",
        "label": "Locations",
        "type": "repeater"
    },
    {
        "name": "steps",
        "label": "Steps",
        "type": "repeater"
    },
    {
        "name": "testimonial",
        "label": "Testimonial",
        "type": "repeater"
    }
]

# The database table this module stores its content in.
DATABASE_TABLE = {
    "name": "categories",
    "columns": [
        {
            "name": "benefits_eyebrow",
            "type": "varchar(300)"
        },
        {
            "name": "benefits_row",
            "type": "varchar(300)"
        },
        {
            "name": "consultation_banner",
            "type": "varchar(300)"
        },
        {
            "name": "consultation_offer_ticket",
            "type": "varchar(300)"
        },
        {
            "name": "enquiry_value",
            "type": "json"
        },
        {
            "name": "hero_heading",
            "type": "varchar(300)"
        },
        {
            "name": "hero_intro",
            "type": "text"
        },
        {
            "name": "locations",
            "type": "json"
        },
        {
            "name": "steps",
            "type": "json"
        },
        {
            "name": "testimonial",
            "type": "json"
        }
    ]
}


def template():
    """Drive the front-end template: the section composition to render."""
    return SECTIONS

# Approved built site page used as the immutable visual base.
# All editable content is applied to this layout without replacing its CSS/JS.
PUBLIC_TEMPLATE = "/managed-office/south-bangalore/"
PUBLIC_BINDINGS = {
    "hero_heading": {
        "selector": "section.hero h1"
    },
    "hero_intro": {
        "selector": "section.hero .copy > p"
    },
    "benefits_eyebrow": {
        "selector": "#benefits-heading"
    },
    "benefits_row": {
        "selector": "#benefits .bn-title"
    },
    "consultation_banner": {
        "selector": "#consult-heading"
    },
    "consultation_offer_ticket": {
        "selector": "#office-checklist"
    },
    "enquiry_value": {
        "selector": "#why-us .we-enquiry-value"
    },
    "locations": {
        "selector": "#offices .office-grid a"
    },
    "steps": {
        "selector": "#benefits .bn-card"
    },
    "testimonial": {
        "selector": "#why-us .we-enquiry-value"
    }
}
