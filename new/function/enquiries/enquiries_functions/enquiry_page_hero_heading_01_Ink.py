"""enquiry_page_hero_heading_01_Ink — enquiries page design element. Reference only; not used by the build."""
from enquiries_base import *  # noqa: F401,F403


def enquiry_page_hero_heading_01_Ink():
    return {"element": "Page heading — 'Talk with us.'", "selector": ".we-enquiry-page h1",
            "html": '<h1>Talk with us.</h1>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700}}
