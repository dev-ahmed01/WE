"""property_page_hero_button_01_Red — properties page design element. Reference only; not used by the build."""
from properties_base import *  # noqa: F401,F403


def property_page_hero_button_01_Red():
    r = button_record("Enquire now", "btn-red")
    r["states"] = ["property_page_hero_button_02_HoverOnRed"]
    return r
