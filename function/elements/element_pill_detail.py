"""element_pill_detail — shared element (detail pill). Reference only; not used by the build."""
from element_base import *  # noqa: F401,F403


def element_pill_detail():
    return pill_record("High-speed Wi-Fi", "general detail", ".hero-tag, .we-pill",
                       interactive=False, hover_state="element_pill_detail_hover")
