"""element_pill_cta — shared element (CTA pill). Reference only; not used by the build."""
from element_base import *  # noqa: F401,F403


def element_pill_cta():
    return cta_pill("Private Office", hover_state="element_pill_cta_hover")
