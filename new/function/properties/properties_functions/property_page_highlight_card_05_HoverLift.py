"""property_page_highlight_card_05_HoverLift — properties page design element. Reference only; not used by the build."""
from properties_base import *  # noqa: F401,F403


def property_page_highlight_card_05_HoverLift():
    return {"element": "Highlight card — hover lift", "state_of": "property highlight card",
            "trigger": ":hover", "motion": "translateY(-4px); shadow deepens; red accent reveal"}
