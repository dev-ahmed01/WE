"""city module -- front-end template.

The page, top to bottom, as sections. Each section composes the shared
elements/ primitives (see `uses`) and renders the module's stored
content (see `content`); nav/footer come from the shared chrome. All
styling lives in the master (elements/, nav-and-footer/) -- this file only
arranges. Driven by city_function.py. Reference only; not used by the build.
"""

SECTIONS = [
    {
        "section": "header",
        "chrome": "MINIMAL_HEADER"
    },
    {
        "section": "brochure",
        "uses": [
            "primary_button"
        ]
    },
    {
        "section": "category",
        "uses": [
            "navigation_card"
        ],
        "content": [
            "category"
        ]
    },
    {
        "section": "hero",
        "uses": [
            "primary_button"
        ],
        "content": [
            "hero_collage_image",
            "hero_heading",
            "hero_intro"
        ]
    },
    {
        "section": "location",
        "uses": [
            "navigation_card"
        ],
        "content": [
            "location"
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
