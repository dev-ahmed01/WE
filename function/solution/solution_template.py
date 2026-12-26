"""solution module -- front-end template.

The page, top to bottom, as sections. Each section composes the shared
elements/ primitives (see `uses`) and renders the module's stored
content (see `content`); nav/footer come from the shared chrome. All
styling lives in the master (elements/, nav-and-footer/) -- this file only
arranges. Driven by solution_function.py. Reference only; not used by the build.
"""

SECTIONS = [
    {
        "section": "header",
        "chrome": "MINIMAL_HEADER"
    },
    {
        "section": "benefits",
        "content": [
            "benefits_row"
        ]
    },
    {
        "section": "faq",
        "content": [
            "faqs"
        ]
    },
    {
        "section": "hero",
        "uses": [
            "primary_button",
            "secondary_button"
        ],
        "content": [
            "hero_heading",
            "hero_offer_ticket"
        ]
    },
    {
        "section": "options",
        "uses": [
            "navigation_card"
        ],
        "content": [
            "options"
        ]
    },
    {
        "section": "steps",
        "uses": [
            "navigation_card"
        ],
        "content": [
            "steps"
        ]
    },
    {
        "section": "values",
        "uses": [
            "highlight_card"
        ],
        "content": [
            "values",
            "values_heading"
        ]
    },
    {
        "section": "footer",
        "chrome": "FOOTER"
    }
]
