"""element_button_secondary_hover — shared element (secondary CTA, hover). Reference only; not used by the build."""
from element_base import *  # noqa: F401,F403


def element_button_secondary_hover():
    return hover_record("element_button_secondary",
                        color={"bg": COLORS["surface"], "fg": COLORS["ink"]},
                        motion="border darkens to --ink; 0.22s ease")
