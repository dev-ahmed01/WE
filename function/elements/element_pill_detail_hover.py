"""element_pill_detail_hover — shared element (detail pill, hover). Reference only; not used by the build."""
from element_base import *  # noqa: F401,F403


def element_pill_detail_hover():
    return hover_record("element_pill_detail",
                        motion="gentle lift; soft card shadow; icon tints red")
