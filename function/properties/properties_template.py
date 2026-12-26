"""properties module -- front-end template.

The page, top to bottom, as sections. Each section composes the shared
elements/ primitives (see `uses`) and renders the module's stored
content (see `content`); nav/footer come from the shared chrome. All
styling lives in the master (elements/, nav-and-footer/) -- this file only
arranges. Driven by properties_function.py. Reference only; not used by the build.
"""

SECTIONS = [
    {
        "section": "nav",
        "chrome": "FULL_NAV"
    },
    {
        "section": "about",
        "content": [
            "about_body",
            "about_heading"
        ]
    },
    {
        "section": "amenity",
        "content": [
            "amenity"
        ]
    },
    {
        "section": "hero",
        "uses": [
            "primary_button"
        ],
        "content": [
            "hero_address",
            "hero_heading"
        ]
    },
    {
        "section": "highlight",
        "uses": [
            "highlight_card"
        ],
        "content": [
            "highlight"
        ]
    },
    {
        "section": "map",
        "content": [
            "map_embed"
        ]
    },
    {
        "section": "room",
        "uses": [
            "navigation_card"
        ],
        "content": [
            "room"
        ]
    },
    {
        "section": "footer",
        "chrome": "FOOTER"
    }
]
