"""home_page_findfit_card_01_Default — home page design element. Reference only; not used by the build."""
from home_base import *  # noqa: F401,F403


def home_page_findfit_card_01_Default():
    return {"element": "Find-your-fit card (hover card) — default",
            "selector": "#find-fit .card",
            "note": "Workspace-type choice card; one per solution category.",
            "color": {"bg": COLORS["white"], "border": COLORS["line"]},
            "box": {"radius": "16px", "shadow": "resting card shadow"},
            "states": ["home_page_findfit_card_02_HoverLift"]}
