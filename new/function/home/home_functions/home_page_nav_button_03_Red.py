"""home_page_nav_button_03_Red — home page design element. Reference only; not used by the build."""
from home_base import *  # noqa: F401,F403


def home_page_nav_button_03_Red():
    r = button_record("Enquire now", "btn-red")
    r["states"] = ["home_page_nav_button_04_HoverOnRed"]
    return r
