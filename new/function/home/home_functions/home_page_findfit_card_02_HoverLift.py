"""home_page_findfit_card_02_HoverLift — home page design element. Reference only; not used by the build."""
from home_base import *  # noqa: F401,F403


def home_page_findfit_card_02_HoverLift():
    return {"element": "Find-your-fit card — hover lift", "state_of": "home_page_findfit_card_01_Default",
            "trigger": ":hover", "motion": "translateY(-4px); shadow deepens; red accent reveal"}
