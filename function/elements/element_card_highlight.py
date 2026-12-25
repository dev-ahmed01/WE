"""element_card_highlight — shared element (highlight card). Reference only; not used by the build."""
from element_base import *  # noqa: F401,F403


def element_card_highlight():
    return card_record("Highlight illustration", "highlight", ".we-hl__card",
                       radius="30px", hover_state="element_card_highlight_hover",
                       note="Dotted-art shell used for Benefits / Highlights on every page.")
