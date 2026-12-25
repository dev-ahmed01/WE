"""category_page_locations_card_02_HoverLift — category page design element. Reference only; not used by the build."""
from category_base import *  # noqa: F401,F403


def category_page_locations_card_02_HoverLift():
    return {"element": "Locations card — hover lift", "state_of": "category_page_locations_card_01_Default",
            "trigger": ":hover", "motion": "translateY(-4px); shadow deepens"}
