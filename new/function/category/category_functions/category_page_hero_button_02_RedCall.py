"""category_page_hero_button_02_RedCall — category page design element. Reference only; not used by the build."""
from category_base import *  # noqa: F401,F403


def category_page_hero_button_02_RedCall():
    r = button_record("Talk with us", "btn-red", href="tel:+919814953954")
    r["states"] = ["category_page_hero_button_03_HoverOnRed"]
    return r
