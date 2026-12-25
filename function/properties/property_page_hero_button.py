"""property_page_hero_button — properties page design element. Reference only; not used by the build."""
from properties_base import *  # noqa: F401,F403


def property_page_hero_button():
    r = primary_button("Enquire now")
    r["states"] = ["property_page_hero_button_hover"]
    return r
