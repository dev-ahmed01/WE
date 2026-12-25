"""location_page_card_05_HoverLift — all_locations page design element. Reference only; not used by the build."""
from all_locations_base import *  # noqa: F401,F403


def location_page_card_05_HoverLift():
    return {"element": "Location card — hover lift", "state_of": "location card",
            "trigger": ":hover", "motion": "translateY(-4px); shadow deepens; red accent"}
