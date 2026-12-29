"""property_archive module (Property Archive) -- the brain (function file).

Defines the module's admin add/edit form, its database table, and drives
the front-end template. One module = this file + property_archive_template.py; there are
no per-element files and no separate dashboard logic (it lives here). The
shared look comes from elements/. Reference only; not used by the build.
"""
from property_archive_template import SECTIONS  # noqa: F401

MODULE = 'property_archive'

# Singleton: one page only (won't multiply) vs a module that has many pages.
SINGLETON = True

# The add/edit form shown in the admin dashboard for this module.
ADMIN_FORM = [
    {
        "name": "callback_field",
        "label": "Callback field",
        "type": "text"
    },
    {
        "name": "country_group_heading",
        "label": "Country group heading",
        "type": "text"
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
        "name": "listing",
        "label": "Listing",
        "type": "repeater"
    }
]

# The database table this module stores its content in.
DATABASE_TABLE = {
    "name": "property_archive",
    "columns": [
        {
            "name": "callback_field",
            "type": "varchar(300)"
        },
        {
            "name": "country_group_heading",
            "type": "varchar(300)"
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
            "name": "listing",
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
    "callback_field": {
        "selector": "#enquiry h3"
    },
    "country_group_heading": {
        "selector": "#locations h2"
    },
    "hero_heading": {
        "selector": "#hp-title"
    },
    "hero_intro": {
        "selector": ".hp-sub"
    },
    "listing": {
        "selector": "#solutions .we-solution-tab"
    }
}
