"""Enquiry is a fixed public page: one row, defined by this function file.

The master site design is preserved in do-not-touch/source/pages/static/;
this schema defines editable content but does not replace its approved renderer.
"""
from enquiry_template import SECTIONS
MODULE = "enquiry"
SINGLETON = True
ADMIN_FORM = [
    {
        "name": "hero_heading",
        "label": "Hero heading",
        "type": "text"
    },
    {
        "name": "founder_note",
        "label": "Founder note",
        "type": "textarea"
    },
    {
        "name": "clientele",
        "label": "Clientele",
        "type": "repeater"
    },
    {
        "name": "about_body",
        "label": "About",
        "type": "textarea"
    },
    {
        "name": "locations",
        "label": "Locations",
        "type": "repeater"
    },
    {
        "name": "faqs",
        "label": "FAQs",
        "type": "repeater"
    }
]
DATABASE_TABLE = {"name": "enquiry_pages", "columns": [
    {
        "name": "hero_heading",
        "type": "varchar(300)"
    },
    {
        "name": "founder_note",
        "type": "text"
    },
    {
        "name": "clientele",
        "type": "json"
    },
    {
        "name": "about_body",
        "type": "text"
    },
    {
        "name": "locations",
        "type": "json"
    },
    {
        "name": "faqs",
        "type": "json"
    }
]}
def template():
    return SECTIONS
