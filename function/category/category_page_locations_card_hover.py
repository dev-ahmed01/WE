"""category_page_locations_card_hover — category page design element. Reference only; not used by the build."""
from category_base import *  # noqa: F401,F403


def category_page_locations_card_hover():
    return {"element": "Locations card — hover lift", "state_of": "category_page_locations_card",
            "trigger": ":hover", "motion": "translateY(-4px); shadow deepens"}
