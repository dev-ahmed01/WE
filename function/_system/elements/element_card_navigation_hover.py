"""element_card_navigation_hover — shared element (navigation card, hover). Reference only; not used by the build."""
from element_base import *  # noqa: F401,F403


def element_card_navigation_hover():
    return hover_record("element_card_navigation", trigger=":hover",
                        motion="translateY(-4px); shadow deepens; red accent border")
