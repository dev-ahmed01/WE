"""category module -- front-end template.

The page, top to bottom, as sections. Each section composes the shared
elements/ primitives (see `uses`) and renders the module's stored
content (see `content`); nav/footer come from the shared chrome. All
styling lives in the master (elements/, nav-and-footer/) -- this file only
arranges. Driven by category_function.py. Reference only; not used by the build.
"""

SECTIONS = [
    {
        "section": "header",
        "chrome": "MINIMAL_HEADER"
    },
    {
        "section": "benefits",
        "content": [
            "benefits_eyebrow",
            "benefits_row"
        ]
    },
    {
        "section": "consultation",
        "uses": [
            "primary_button"
        ],
        "content": [
            "consultation_banner",
            "consultation_offer_ticket"
        ]
    },
    {
        "section": "enquiry",
        "uses": [
            "highlight_card"
        ],
        "content": [
            "enquiry_value"
        ]
    },
    {
        "section": "hero",
        "uses": [
            "primary_button",
            "secondary_button",
            "bullet_point"
        ],
        "content": [
            "hero_heading",
            "hero_intro"
        ]
    },
    {
        "section": "locations",
        "uses": [
            "navigation_card"
        ],
        "content": [
            "locations"
        ]
    },
    {
        "section": "steps",
        "uses": [
            "primary_button",
            "navigation_card"
        ],
        "content": [
            "steps"
        ]
    },
    {
        "section": "testimonial",
        "uses": [
            "navigation_card"
        ],
        "content": [
            "testimonial"
        ]
    },
    {
        "section": "footer",
        "chrome": "FOOTER"
    }
]
