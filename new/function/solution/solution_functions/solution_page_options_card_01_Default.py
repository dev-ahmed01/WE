"""solution_page_options_card_01_Default — solution page design element. Reference only; not used by the build."""
from solution_base import *  # noqa: F401,F403


def solution_page_options_card_01_Default():
    return {"element": "Plan / room option card (options-section)",
            "selector": ".options-section .option-card",
            "color": {"bg": COLORS["white"], "border": COLORS["line"]}, "box": {"radius": "16px"},
            "states": ["solution_page_options_card_02_HoverLift"]}
