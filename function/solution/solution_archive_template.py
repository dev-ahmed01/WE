"""solution_archive module (Solution Archive) -- front-end template.

The page, top to bottom, as sections. Each section composes the shared
elements/ primitives (see `uses`) and renders the module's stored
content (see `content`); nav/footer come from the shared chrome. All
styling lives in the master (elements/, nav-and-footer/) -- this file only
arranges. Driven by solution_archive_function.py. Reference only; not used by the build.
"""

SECTIONS = [
    {
        "section": "header",
        "chrome": "MINIMAL_HEADER"
    },
    {
        "section": "catalogue",
        "uses": [
            "navigation_card"
        ],
        "content": [
            "catalogue"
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
        "section": "hero",
        "content": [
            "hero_heading",
            "hero_subcopy"
        ]
    },
    {
        "section": "footer",
        "chrome": "FOOTER"
    }
]
