"""category_page_hero_button_primary — category page design element. Reference only; not used by the build."""
from category_base import *  # noqa: F401,F403


def category_page_hero_button_primary():
    r = button_record("Enquire Now", "btn-red")
    r["states"] = ["category_page_hero_button_hover"]
    return r
