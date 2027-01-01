"""element_card_highlight_hover — shared element (highlight card, hover). Reference only; not used by the build."""
from element_base import *  # noqa: F401,F403


def element_card_highlight_hover():
    return hover_record("element_card_highlight", trigger=":hover",
                        motion="red radial wash rises from cursor; text + art invert to white; 0.8s")
