"""category_page_locations_card — category page design element. Reference only; not used by the build."""
from category_base import *  # noqa: F401,F403


def category_page_locations_card():
    # navigation-card geometry from the shared hub; category keeps its selector + hover.
    return navigation_card("Locations section card", selector=".locations-section .office-tile",
                           hover_state="category_page_locations_card_hover")
