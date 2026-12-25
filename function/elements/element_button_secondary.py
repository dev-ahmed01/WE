"""element_button_secondary — shared element (secondary CTA). Reference only; not used by the build."""
from element_base import *  # noqa: F401,F403


def element_button_secondary():
    r = secondary_button("Talk with us", href="tel:+919814953954")
    r["states"] = ["element_button_secondary_hover"]
    return r
