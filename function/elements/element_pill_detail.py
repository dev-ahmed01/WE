"""element_pill_detail — shared element (detail pill). Reference only; not used by the build."""
from element_base import *  # noqa: F401,F403


def element_pill_detail():
    return detail_pill("High-speed Wi-Fi", selector=".hero-tag, .we-pill",
                       hover_state="element_pill_detail_hover")
