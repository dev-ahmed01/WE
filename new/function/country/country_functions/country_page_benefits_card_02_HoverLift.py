"""country_page_benefits_card_02_HoverLift — country page design element. Reference only; not used by the build."""
from country_base import *  # noqa: F401,F403


def country_page_benefits_card_02_HoverLift():
    return {"element": "Country benefit card — hover lift", "state_of": "country_page_benefits_card_01_Default",
            "trigger": ":hover", "motion": "translateY(-4px); shadow deepens"}
