"""home_page_nav_button_01_Line — home page design element. Reference only; not used by the build."""
from home_base import *  # noqa: F401,F403


def home_page_nav_button_01_Line():
    r = button_record("Talk to our team", "btn-line")
    r["states"] = ["home_page_nav_button_02_HoverOnLine"]
    return r
