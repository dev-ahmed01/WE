"""location_archive module (Location Archive) -- front-end template.

The page, top to bottom, as sections. Each section composes the shared
elements/ primitives (see `uses`) and renders the module's stored
content (see `content`); nav/footer come from the shared chrome. All
styling lives in the master (elements/, nav-and-footer/) -- this file only
arranges. Driven by location_archive_function.py. Reference only; not
used by the build.
"""

SECTIONS = [
    {
        "section": "header",
        "chrome": "MINIMAL_HEADER"
    },
    {
        "section": "hero",
        "content": [
            "hero_heading",
            "hero_intro"
        ]
    },
    {
        "section": "countries",
        "uses": [
            "navigation_card"
        ],
        "content": [
            "country"
        ]
    },
    {
        "section": "cities",
        "uses": [
            "navigation_card"
        ],
        "content": [
            "city"
        ]
    },
    {
        "section": "cta",
        "uses": [
            "primary_button"
        ],
        "content": [
            "cta_heading"
        ]
    },
    {
        "section": "footer",
        "chrome": "FOOTER"
    }
]
