"""Shared design-system imports and helpers for home element files."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from _design_system import COLORS, TYPE, button_record  # noqa: E402


def _amenity_pill(label):
    return {
        "element": "Hero amenity pill — %r" % label,
        "selector": "button.hero-tag.hero-amenity",
        "html": '<button type="button" aria-expanded="false" class="hero-tag hero-amenity hero-tag--m hero-tag--a">'
                '<span class="hero-tag-label">%s</span></button>' % label,
        "color": {"bg": COLORS["white"], "fg": COLORS["ink"], "icon": COLORS["red"]},
        "box": {"radius": "999px", "shadow": "soft card shadow"},
        "motion": "gentle float driven by --y/--t/--dl inline vars",
        "states": ["home_page_amenity_pill_09_HoverOnPill"],
    }

def _clientele_logo(name):
    return {"element": "Clientele logo — %s" % name, "selector": ".clientele img / .we-logo-wall img",
            "html": '<img class="client-logo" alt="%s" loading="lazy" src="/assets/img/clients/%s.png">' % (name, name.lower()),
            "note": "Greyscale by default; one of the 'Trusted by companies' wall.",
            "states": ["home_page_clientele_logo_13_HoverColor"]}

__all__ = [
    "COLORS",
    "TYPE",
    "button_record",
    "_amenity_pill",
    "_clientele_logo",
]
