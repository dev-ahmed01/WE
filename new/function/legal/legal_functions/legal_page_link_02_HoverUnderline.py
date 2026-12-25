"""legal_page_link_02_HoverUnderline — legal page design element. Reference only; not used by the build."""
from legal_base import *  # noqa: F401,F403


def legal_page_link_02_HoverUnderline():
    return {"element": "Inline link — hover state", "state_of": "legal_page_link_01_Red",
            "trigger": ":hover", "motion": "underline grows", "color": {"fg": COLORS["red"]}}
