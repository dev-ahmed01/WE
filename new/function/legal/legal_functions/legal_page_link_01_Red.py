"""legal_page_link_01_Red — legal page design element. Reference only; not used by the build."""
from legal_base import *  # noqa: F401,F403


def legal_page_link_01_Red():
    return {"element": "Inline legal link", "selector": ".legal a",
            "html": '<a href="/enquiry/">contact us</a>',
            "color": {"fg": COLORS["red"]}, "states": ["legal_page_link_02_HoverUnderline"]}
