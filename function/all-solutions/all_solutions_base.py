"""Shared imports + all_solutions-specific helpers for all_solutions element files.

Primitives (buttons, cards, pills...) come from the shared elements/ hub, so a
primitive's design is changed once there and every page updates. Only
all_solutions-specific content/overrides live in this file.
"""
import os
import sys

_FN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _FN)
sys.path.insert(0, os.path.join(_FN, "elements"))
import element_base as _eb  # noqa: E402
from element_base import *  # noqa: E402,F401,F403


def _cat_card(idx, label, href, blurb):
    """Navigation card design from the hub; all-solutions supplies the cat-card markup."""
    r = navigation_card("Catalogue card", selector="section.catalogue-category > a.cat-card",
                        hover_state="all_solutions_page_catalogue_card_hover")
    r["element"] = "Catalogue card — %s" % label
    r["html"] = ('<a class="cat-card" href="%s"><h2>%s</h2>'
                 '<p>%s</p><span class="go">Explore</span></a>' % (href, label, blurb))
    r["type"] = {"family": "Bricolage Grotesque", "weight": 600}
    r["note"] = "Hover lifts the card and turns the Explore chevron red."
    return r


__all__ = list(_eb.__all__) + ['_cat_card']
