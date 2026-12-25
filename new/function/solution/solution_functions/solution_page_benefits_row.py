"""solution_page_benefits_row — solution page design element. Reference only; not used by the build."""
from solution_base import *  # noqa: F401,F403


def solution_page_benefits_row():
    return {"element": "Benefit row (bn-section)", "selector": ".bn-section .bn-row",
            "color": {"fg": COLORS["ink"]}, "note": "Shared benefits design; alternating sides."}
