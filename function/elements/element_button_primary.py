"""element_button_primary — shared element (primary CTA). Reference only; not used by the build."""
from element_base import *  # noqa: F401,F403


def element_button_primary():
    r = button_record("Enquire Now", "btn-red")
    r["use"] = "highlight / primary CTA (Main CTA)"
    r["states"] = ["element_button_primary_hover"]
    return r
