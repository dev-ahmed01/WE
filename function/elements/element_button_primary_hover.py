"""element_button_primary_hover — shared element (primary CTA, hover). Reference only; not used by the build."""
from element_base import *  # noqa: F401,F403


def element_button_primary_hover():
    return hover_record("element_button_primary",
                        color={"bg": COLORS["red"], "fg": COLORS["white"]},
                        motion="lift; glow 0 8px 18px rgba(237,32,36,.16); 0.22s ease")
