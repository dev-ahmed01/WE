"""home module -- front-end template.

The page, top to bottom, as sections. Each section composes the shared
elements/ primitives (see `uses`) and renders the module's stored
content (see `content`); nav/footer come from the shared chrome. All
styling lives in the master (elements/, nav-and-footer/) -- this file only
arranges. Driven by home_function.py. Reference only; not used by the build.
"""

SECTIONS = [
    {
        "section": "nav",
        "chrome": "FULL_NAV"
    },
    {
        "section": "amenity",
        "uses": [
            "detail_pill"
        ],
        "content": [
            "amenity"
        ]
    },
    {
        "section": "clientele",
        "content": [
            "clientele_logo"
        ]
    },
    {
        "section": "findfit",
        "uses": [
            "navigation_card"
        ],
        "content": [
            "findfit"
        ]
    },
    {
        "section": "hero",
        "content": [
            "hero_heading",
            "hero_heading_accent",
            "hero_subtitle",
            "hero_wordmask"
        ]
    },
    {
        "section": "section",
        "content": [
            "section_heading"
        ]
    },
    {
        "section": "stories",
        "content": [
            "stories_quote"
        ]
    },
    {
        "section": "footer",
        "chrome": "FOOTER"
    }
]
