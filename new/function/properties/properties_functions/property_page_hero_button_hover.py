"""property_page_hero_button_hover — properties page design element. Reference only; not used by the build."""
from properties_base import *  # noqa: F401,F403


def property_page_hero_button_hover():
    return {"element": "Property hero CTA — hover state", "state_of": "property_page_hero_button",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]}}
