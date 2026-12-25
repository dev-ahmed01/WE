"""city_page_location_card_hover — city page design element. Reference only; not used by the build."""
from city_base import *  # noqa: F401,F403


def city_page_location_card_hover():
    return {"element": "City location card — hover lift", "state_of": "city_page_location_card",
            "trigger": ":hover", "motion": "translateY(-4px); shadow deepens"}
