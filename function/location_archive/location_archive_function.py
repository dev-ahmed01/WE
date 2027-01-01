"""location_archive module -- the brain (function file).

Defines the module's admin add/edit form, its database table, and drives
the front-end template. Singleton archive page that aggregates published
city and country pages. One module = this file + location_archive_template.py;
there are no per-element files and no separate dashboard logic (it lives
here). The shared look comes from elements/. Reference only; not used by
the build.
"""
from location_archive_template import SECTIONS  # noqa: F401

MODULE = 'location_archive'

SINGLETON = True

ADMIN_FORM = [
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
        "name": "country",
        "label": "Country",
        "type": "repeater"
    },
    {
        "name": "city",
        "label": "City",
        "type": "repeater"
    },
    {
        "name": "cta_heading",
        "label": "CTA heading",
        "type": "text"
    }
]

DATABASE_TABLE = {
    "name": "location_archive",
    "columns": [
        {
            "name": "hero_heading",
            "type": "varchar(300)"
        },
        {
            "name": "hero_intro",
            "type": "text"
        },
        {
            "name": "country",
            "type": "json"
        },
        {
            "name": "city",
            "type": "json"
        },
        {
            "name": "cta_heading",
            "type": "varchar(300)"
        }
    ]
}


def template():
    """Drive the front-end template: the section composition to render."""
    return SECTIONS

PUBLIC_TEMPLATE = "/locations/"
PUBLIC_BINDINGS = {
    "hero_heading": {
        "selector": "main h1"
    },
    "hero_intro": {
        "selector": "main h1 + p"
    },
    "country": {
        "selector": ".we-location-grid a"
    },
    "city": {
        "selector": ".we-city-grid a"
    },
    "cta_heading": {
        "selector": "main h2"
    }
}

CHROME_BINDINGS = {
    "nav": "location_nav",
    "footer": "location_footer"
}
