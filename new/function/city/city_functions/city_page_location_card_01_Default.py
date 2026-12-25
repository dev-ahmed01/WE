"""city_page_location_card_01_Default — city page design element. Reference only; not used by the build."""
from city_base import *  # noqa: F401,F403


def city_page_location_card_01_Default():
    return {"element": "City location card (e.g. Jayanagar)", "selector": ".we-city-section .lc-card",
            "color": {"bg": COLORS["white"], "border": COLORS["line"]}, "box": {"radius": "16px"},
            "states": ["city_page_location_card_02_HoverLift"]}
