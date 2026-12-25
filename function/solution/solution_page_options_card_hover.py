"""solution_page_options_card_hover — solution page design element. Reference only; not used by the build."""
from solution_base import *  # noqa: F401,F403


def solution_page_options_card_hover():
    return {"element": "Option card — hover lift", "state_of": "solution_page_options_card",
            "trigger": ":hover", "motion": "translateY(-4px); red border accent"}
