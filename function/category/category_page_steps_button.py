"""category_page_steps_button — category page design element. Reference only; not used by the build."""
from category_base import *  # noqa: F401,F403


def category_page_steps_button():
    r = primary_button("Talk with us", href="tel:+919814953954")
    r["selector"] = ".hs-cta a.btn-red"
    return r
