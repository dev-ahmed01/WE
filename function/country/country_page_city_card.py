"""country_page_city_card — country page design element. Reference only; not used by the build."""
from country_base import *  # noqa: F401,F403


def country_page_city_card():
    return navigation_card("City card within country page (links to a city)",
                           selector=".we-city-section .lc-card",
                           hover_state="country_page_city_card_hover")
