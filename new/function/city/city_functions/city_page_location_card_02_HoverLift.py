"""city_page_location_card_02_HoverLift — city page design element. Reference only; not used by the build."""
from city_base import *  # noqa: F401,F403


def city_page_location_card_02_HoverLift():
    return {"element": "City location card — hover lift", "state_of": "city_page_location_card_01_Default",
            "trigger": ":hover", "motion": "translateY(-4px); shadow deepens"}
