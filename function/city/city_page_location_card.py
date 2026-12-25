"""city_page_location_card — city page design element. Reference only; not used by the build."""
from city_base import *  # noqa: F401,F403


def city_page_location_card():
    r = navigation_card("City location card", selector=".we-city-section .lc-card",
                        hover_state="city_page_location_card_hover")
    r["note"] = "e.g. Jayanagar"
    return r
