"""legal module -- front-end template.

The page, top to bottom, as sections. Each section composes the shared
elements/ primitives (see `uses`) and renders the module's stored
content (see `content`); nav/footer come from the shared chrome. All
styling lives in the master (elements/, nav-and-footer/) -- this file only
arranges. Driven by legal_function.py. Reference only; not used by the build.
"""

SECTIONS = [
    {
        "section": "header",
        "chrome": "MINIMAL_HEADER"
    },
    {
        "section": "link",
        "content": [
            "link"
        ]
    },
    {
        "section": "list",
        "content": [
            "list"
        ]
    },
    {
        "section": "paragraph",
        "content": [
            "paragraph"
        ]
    },
    {
        "section": "section",
        "content": [
            "section_heading"
        ]
    },
    {
        "section": "subheading",
        "content": [
            "subheading"
        ]
    },
    {
        "section": "title",
        "content": [
            "title"
        ]
    },
    {
        "section": "updated",
        "content": [
            "updated_line"
        ]
    },
    {
        "section": "footer",
        "chrome": "FOOTER"
    }
]
