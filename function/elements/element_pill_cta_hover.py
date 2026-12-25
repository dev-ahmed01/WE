"""element_pill_cta_hover — shared element (CTA pill, hover). Reference only; not used by the build."""
from element_base import *  # noqa: F401,F403


def element_pill_cta_hover():
    return hover_record("element_pill_cta",
                        color={"bg": COLORS["red"], "fg": COLORS["white"]},
                        motion="fills red when active / hovered; 0.2s ease")
