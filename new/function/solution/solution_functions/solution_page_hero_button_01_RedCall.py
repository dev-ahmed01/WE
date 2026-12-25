"""solution_page_hero_button_01_RedCall — solution page design element. Reference only; not used by the build."""
from solution_base import *  # noqa: F401,F403


def solution_page_hero_button_01_RedCall():
    r = button_record("Talk with us", "btn-red", href="tel:+919814953954")
    r["states"] = ["solution_page_hero_button_04_HoverOnRed"]
    return r
