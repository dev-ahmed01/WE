"""all_solutions_page_card_99_HoverOnCard — all_solutions page design element. Reference only; not used by the build."""
from all_solutions_base import *  # noqa: F401,F403


def all_solutions_page_card_99_HoverOnCard():
    return {"element": "Catalogue card — hover state", "state_of": "catalogue card",
            "trigger": ":hover, :focus-within",
            "box": {"transform": "translateY(-4px)", "shadow": "0 18px 40px rgba(22,22,22,.10)"},
            "color": {"accent": COLORS["red"]}}
