"""legal_page_paragraph_01_Body — legal page design element. Reference only; not used by the build."""
from legal_base import *  # noqa: F401,F403


def legal_page_paragraph_01_Body():
    return {"element": "Legal body paragraph", "selector": ".legal p",
            "html": '<p>Body copy…</p>',
            "color": {"fg": COLORS["muted"]}, "type": {"family": "Poppins", "weight": 400, "line": "1.7"},
            "note": "Constrained to a comfortable reading measure (~70ch)."}
