"""country module -- front-end template.

The page, top to bottom, as sections. Each section composes the shared
elements/ primitives (see `uses`) and renders the module's stored
content (see `content`); nav/footer come from the shared chrome. All
styling lives in the master (elements/, nav-and-footer/) -- this file only
arranges. Driven by country_function.py. Reference only; not used by the build.
"""

SECTIONS = [
    {
        "section": "header",
        "chrome": "MINIMAL_HEADER"
    },
    {
        "section": "benefits",
        "uses": [
            "highlight_card"
        ],
        "content": [
            "benefits",
            "benefits_heading"
        ]
    },
    {
        "section": "brochure",
        "uses": [
            "primary_button"
        ]
    },
    {
        "section": "city",
        "uses": [
            "navigation_card"
        ],
        "content": [
            "city"
        ]
    },
    {
        "section": "hero",
        "uses": [
            "primary_button"
        ],
        "content": [
            "hero_heading"
        ]
    },
    {
        "section": "footer",
        "chrome": "FOOTER"
    }
]
