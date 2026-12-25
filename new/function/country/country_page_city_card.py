"""country_page_city_card — country page design element. Reference only; not used by the build."""
from country_base import *  # noqa: F401,F403


def country_page_city_card():
    return {"element": "City card within country page (links to a city)",
            "selector": ".we-city-section .lc-card",
            "color": {"bg": COLORS["white"], "border": COLORS["line"]}, "box": {"radius": "16px"},
            "states": ["country_page_city_card_hover"]}
