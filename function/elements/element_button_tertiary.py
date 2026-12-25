"""element_button_tertiary — shared element (general-detail button). Reference only; not used by the build."""
from element_base import *  # noqa: F401,F403


def element_button_tertiary():
    r = tertiary_button("View details")
    r["states"] = ["element_button_tertiary_hover"]
    return r
