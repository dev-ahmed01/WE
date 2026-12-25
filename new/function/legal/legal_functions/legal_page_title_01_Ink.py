"""legal_page_title_01_Ink — legal page design element. Reference only; not used by the build."""
from legal_base import *  # noqa: F401,F403


def legal_page_title_01_Ink():
    return {"element": "Legal document title — e.g. 'Meeting & Conference Room Policy'",
            "selector": ".legal h1",
            "html": '<h1>Meeting &amp; Conference Room Policy</h1>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700}}
