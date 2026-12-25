"""solution_page_steps_card_01_Default — solution page design element. Reference only; not used by the build."""
from solution_base import *  # noqa: F401,F403


def solution_page_steps_card_01_Default():
    return {"element": "How-it-works step card (steps-section)", "selector": ".steps-section .hs-card",
            "color": {"bg": COLORS["white"], "num": COLORS["red"]}, "box": {"radius": "16px"}}
