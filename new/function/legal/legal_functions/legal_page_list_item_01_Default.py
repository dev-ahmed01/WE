"""legal_page_list_item_01_Default — legal page design element. Reference only; not used by the build."""
from legal_base import *  # noqa: F401,F403


def legal_page_list_item_01_Default():
    return {"element": "Legal list item", "selector": ".legal li",
            "html": '<ul><li>Clause…</li></ul>', "color": {"fg": COLORS["muted"], "marker": COLORS["red"]}}
