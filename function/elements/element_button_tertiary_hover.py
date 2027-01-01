"""element_button_tertiary_hover — shared element (general-detail button, hover). Reference only; not used by the build."""
from element_base import *  # noqa: F401,F403


def element_button_tertiary_hover():
    return hover_record("element_button_tertiary",
                        color={"bg": "#303030", "fg": COLORS["white"]},
                        motion="shadow 0 6px 16px rgba(22,22,22,.07); 0.22s ease")
