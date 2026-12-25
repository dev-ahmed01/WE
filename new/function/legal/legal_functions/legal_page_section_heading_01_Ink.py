"""legal_page_section_heading_01_Ink — legal page design element. Reference only; not used by the build."""
from legal_base import *  # noqa: F401,F403


def legal_page_section_heading_01_Ink():
    return {"element": "Legal section heading (h2)", "selector": ".legal h2",
            "html": '<h2>Section heading</h2>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 600}}
