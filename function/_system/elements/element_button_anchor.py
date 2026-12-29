"""element_button_anchor — shared element (anchor text link). Reference only; not used by the build."""
from element_base import *  # noqa: F401,F403


def element_button_anchor():
    return anchor_record("See all workspaces", hover_state="element_button_anchor_hover")
