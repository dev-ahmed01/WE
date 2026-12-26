"""enquiries module -- front-end template.

The page, top to bottom, as sections. Each section composes the shared
elements/ primitives (see `uses`) and renders the module's stored
content (see `content`); nav/footer come from the shared chrome. All
styling lives in the master (elements/, nav-and-footer/) -- this file only
arranges. Driven by enquiries_function.py. Reference only; not used by the build.
"""

SECTIONS = [
    {
        "section": "header",
        "chrome": "MINIMAL_HEADER"
    },
    {
        "section": "about",
        "content": [
            "about_block"
        ]
    },
    {
        "section": "clientele",
        "content": [
            "clientele_logo"
        ]
    },
    {
        "section": "faq",
        "content": [
            "faqs"
        ]
    },
    {
        "section": "form",
        "uses": [
            "primary_button"
        ],
        "content": [
            "form_consent_checkbox",
            "form_field",
            "form_heading"
        ]
    },
    {
        "section": "hero",
        "content": [
            "hero_heading"
        ]
    },
    {
        "section": "footer",
        "chrome": "FOOTER"
    }
]
