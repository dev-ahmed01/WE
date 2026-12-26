"""error module -- front-end template.

The page, top to bottom, as sections. Each section composes the shared
elements/ primitives (see `uses`) and renders the module's stored
content (see `content`); nav/footer come from the shared chrome. All
styling lives in the master (elements/, nav-and-footer/) -- this file only
arranges. Driven by error_function.py. Reference only; not used by the build.
"""

SECTIONS = [
    {
        "section": "cta",
        "uses": [
            "primary_button"
        ]
    },
    {
        "section": "heading",
        "content": [
            "heading"
        ]
    },
    {
        "section": "message",
        "content": [
            "message"
        ]
    }
]
