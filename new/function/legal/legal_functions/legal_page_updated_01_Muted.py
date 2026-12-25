"""legal_page_updated_01_Muted — legal page design element. Reference only; not used by the build."""
from legal_base import *  # noqa: F401,F403


def legal_page_updated_01_Muted():
    return {"element": "Last-updated line", "selector": ".legal .legal-updated",
            "html": '<p class="legal-updated">Last updated: …</p>',
            "color": {"fg": COLORS["muted"]}, "type": {"family": "Poppins", "weight": 400, "size": "13px"}}
