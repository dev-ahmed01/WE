"""property_archive module (Property Archive) -- front-end template.

The page, top to bottom, as sections. Each section composes the shared
elements/ primitives (see `uses`) and renders the module's stored
content (see `content`); nav/footer come from the shared chrome. All
styling lives in the master (elements/, nav-and-footer/) -- this file only
arranges. Driven by property_archive_function.py. Reference only; not used by the build.
"""

SECTIONS = [
    {
        "section": "header",
        "chrome": "MINIMAL_HEADER"
    },
    {
        "section": "callback",
        "uses": [
            "primary_button"
        ],
        "content": [
            "callback_field"
        ]
    },
    {
        "section": "country",
        "content": [
            "country_group_heading"
        ]
    },
    {
        "section": "hero",
        "content": [
            "hero_heading",
            "hero_intro"
        ]
    },
    {
        "section": "listing",
        "uses": [
            "navigation_card"
        ],
        "content": [
            "listing"
        ]
    },
    {
        "section": "footer",
        "chrome": "FOOTER"
    }
]
