"""city module -- the brain (function file).

Defines the module's admin add/edit form, its database table, and drives
the front-end template. One module = this file + city_template.py; there are
no per-element files and no separate dashboard logic (it lives here). The
shared look comes from elements/. Reference only; not used by the build.
"""
from city_template import SECTIONS  # noqa: F401

MODULE = 'city'

# Singleton: one page only (won't multiply) vs a module that has many pages.
SINGLETON = False

# The add/edit form shown in the admin dashboard for this module.
ADMIN_FORM = [
    {
        "name": "category",
        "label": "Category",
        "type": "repeater"
    },
    {
        "name": "hero_collage_image",
        "label": "Hero collage image",
        "type": "image"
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
        "name": "location",
        "label": "Location",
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
    "name": "city_pages",
    "columns": [
        {
            "name": "category",
            "type": "json"
        },
        {
            "name": "hero_collage_image",
            "type": "varchar(500)"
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
            "name": "location",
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
PUBLIC_TEMPLATE = "/locations/bangalore/"
PUBLIC_BINDINGS = {
    "hero_heading": {
        "selector": "#city-hero h1"
    },
    "hero_intro": {
        "selector": "#city-hero .we-landing-intro"
    },
    "hero_collage_image": {
        "selector": "#city-hero img"
    },
    "category": {
        "selector": "#city-services a"
    },
    "location": {
        "selector": "#city-locations a"
    },
    "testimonial": {
        "selector": "#stories .tq"
    }
}

CHROME_BINDINGS = {
    "nav": "city_nav",
    "footer": "city_footer"
}
