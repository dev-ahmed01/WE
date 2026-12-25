"""error_page_heading_01_Ink — error page design element. Reference only; not used by the build."""
from error_base import *  # noqa: F401,F403


def error_page_heading_01_Ink():
    return {"element": "404 heading — 'This page has moved out.'",
            "selector": ".error h1",
            "html": '<h1>This page has moved out.</h1>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700},
            "note": "Centred; the largest element on the page."}
