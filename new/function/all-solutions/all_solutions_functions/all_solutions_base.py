"""Shared design-system imports and helpers for all_solutions element files."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from _design_system import COLORS, TYPE, button_record  # noqa: E402


def _cat_card(idx, label, href, blurb):
    return {"element": f"Catalogue card — {label}",
            "selector": "section.catalogue-category > a.cat-card",
            "html": f'<a class="cat-card" href="{href}"><h2>{label}</h2>'
                    f'<p>{blurb}</p><span class="go">Explore</span></a>',
            "color": {"fg": COLORS["ink"], "accent": COLORS["red"]},
            "type": {"family": "Bricolage Grotesque", "weight": 600},
            "note": "Hover lifts the card and turns the Explore chevron red.",
            "states": ["all_solutions_page_catalogue_card_hover"]}

__all__ = [
    "COLORS",
    "TYPE",
    "button_record",
    "_cat_card",
]
