"""location_page_listing_card_hover — all_locations page design element. Reference only; not used by the build."""
from all_locations_base import *  # noqa: F401,F403


def location_page_listing_card_hover():
    return {"element": "Location card — hover lift", "state_of": "location card",
            "trigger": ":hover", "motion": "translateY(-4px); shadow deepens; red accent"}
