"""element_button_anchor_hover — shared element (anchor text link, hover). Reference only; not used by the build."""
from element_base import *  # noqa: F401,F403


def element_button_anchor_hover():
    return hover_record("element_button_anchor",
                        color={"fg": COLORS["red"]},
                        motion="underline sweeps in left-to-right; 0.2s ease")
