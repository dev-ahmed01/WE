"""element_card_navigation — shared element (navigation card). Reference only; not used by the build."""
from element_base import *  # noqa: F401,F403


def element_card_navigation():
    return navigation_card("Navigation tile", selector=".office-tile, .we-lc__card",
                           hover_state="element_card_navigation_hover",
                           note="A card whose whole surface links elsewhere (category, location, solution).")
