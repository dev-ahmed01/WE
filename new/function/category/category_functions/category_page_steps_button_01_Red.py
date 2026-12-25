"""category_page_steps_button_01_Red — category page design element. Reference only; not used by the build."""
from category_base import *  # noqa: F401,F403


def category_page_steps_button_01_Red():
    r = button_record("Talk with us", "btn-red", href="tel:+919814953954")
    r["selector"] = ".hs-cta a.btn-red"
    return r
