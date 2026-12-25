"""element_button_secondary — shared element (secondary CTA). Reference only; not used by the build."""
from element_base import *  # noqa: F401,F403


def element_button_secondary():
    r = button_record("Talk with us", "btn-line", href="tel:+919814953954")
    r["use"] = "navigation / secondary CTA (Second CTA)"
    r["states"] = ["element_button_secondary_hover"]
    return r
