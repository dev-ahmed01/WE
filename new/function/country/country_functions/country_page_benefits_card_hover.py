"""country_page_benefits_card_hover — country page design element. Reference only; not used by the build."""
from country_base import *  # noqa: F401,F403


def country_page_benefits_card_hover():
    return {"element": "Country benefit card — hover lift", "state_of": "country_page_benefits_card",
            "trigger": ":hover", "motion": "translateY(-4px); shadow deepens"}
