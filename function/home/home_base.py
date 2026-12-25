"""Shared imports + home-specific helpers for home element files.

Primitives (buttons, cards, pills...) come from the shared elements/ hub, so a
primitive's design is changed once there and every page updates. Only
home-specific content/overrides live in this file.
"""
import os
import sys

_FN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _FN)
sys.path.insert(0, os.path.join(_FN, "elements"))
import element_base as _eb  # noqa: E402
from element_base import *  # noqa: E402,F401,F403


def _amenity_pill(label):
    """Detail-pill design from the hub; home supplies the hero-amenity markup + float."""
    r = detail_pill(label, selector="button.hero-tag.hero-amenity",
                    hover_state="home_page_amenity_pill_hover")
    r["element"] = "Hero amenity pill — %r" % label
    r["html"] = ('<button type="button" aria-expanded="false" '
                 'class="hero-tag hero-amenity hero-tag--m hero-tag--a">'
                 '<span class="hero-tag-label">%s</span></button>' % label)
    r["motion"] = "gentle float driven by --y/--t/--dl inline vars"
    return r


def _clientele_logo(name):
    """Page-specific: a greyscale client logo (not a shared primitive)."""
    return {"element": "Clientele logo — %s" % name,
            "selector": ".clientele img / .we-logo-wall img",
            "html": '<img class="client-logo" alt="%s" loading="lazy" '
                    'src="/assets/img/clients/%s.png">' % (name, name.lower()),
            "note": "Greyscale by default; one of the 'Trusted by companies' wall.",
            "states": ["home_page_clientele_logo_hover"]}


__all__ = list(_eb.__all__) + ['_amenity_pill', '_clientele_logo']
