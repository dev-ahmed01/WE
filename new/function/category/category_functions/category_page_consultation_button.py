"""category_page_consultation_button — category page design element. Reference only; not used by the build."""
from category_base import *  # noqa: F401,F403


def category_page_consultation_button():
    r = button_record("Talk with us", "btn-red", href="/enquiry/", extra_class="lm-cta")
    r["selector"] = "a.lm-cta"
    r["states"] = ["category_page_consultation_button_hover"]
    return r
