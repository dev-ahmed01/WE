"""solution_page_hero_button_secondary — solution page design element. Reference only; not used by the build."""
from solution_base import *  # noqa: F401,F403


def solution_page_hero_button_secondary():
    r = primary_button("Talk with us", href="tel:+919814953954")
    r["states"] = ["solution_page_hero_button_secondary_hover"]
    return r
