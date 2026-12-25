"""property_page_room_card_02_HoverLift — properties page design element. Reference only; not used by the build."""
from properties_base import *  # noqa: F401,F403


def property_page_room_card_02_HoverLift():
    return {"element": "Room card — hover lift", "state_of": "property_page_room_card_01_Default",
            "trigger": ":hover", "motion": "translateY(-4px); shadow deepens"}
