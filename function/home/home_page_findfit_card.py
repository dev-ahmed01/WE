"""home_page_findfit_card — home page design element. Reference only; not used by the build."""
from home_base import *  # noqa: F401,F403


def home_page_findfit_card():
    r = navigation_card("Find-your-fit card (hover card)", selector="#find-fit .card",
                        hover_state="home_page_findfit_card_hover")
    r["note"] = "Workspace-type choice card; one per solution category."
    return r
