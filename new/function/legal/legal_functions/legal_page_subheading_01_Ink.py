"""legal_page_subheading_01_Ink — legal page design element. Reference only; not used by the build."""
from legal_base import *  # noqa: F401,F403


def legal_page_subheading_01_Ink():
    return {"element": "Legal subheading (h3)", "selector": ".legal h3",
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Poppins", "weight": 600}}
