"""Shared imports + enquiries-specific helpers for enquiries element files.

Primitives (buttons, cards, pills...) come from the shared elements/ hub, so a
primitive's design is changed once there and every page updates. Only
enquiries-specific content/overrides live in this file.
"""
import os
import sys

_FN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _FN)
sys.path.insert(0, os.path.join(_FN, "elements"))
import element_base as _eb  # noqa: E402
from element_base import *  # noqa: E402,F401,F403


def _field(label, name, tag="input", kind="text", required=True, optional=False):
    """Page-specific: an enquiry form field (not a shared primitive)."""
    opt = " (optional)" if optional else ""
    if tag == "input":
        html = '<input type="%s" name="%s"%s>' % (kind, name, "" if not required else " required")
    elif tag == "select":
        html = '<select name="%s"%s><option>…</option></select>' % (name, "" if not required else " required")
    else:
        html = '<textarea name="%s"></textarea>' % name
    return {"element": "Enquiry field — %s%s" % (label, opt),
            "selector": "#enquiry-form [name=%s]" % name,
            "html": '<label>%s%s</label>%s' % (label, opt, html),
            "color": {"fg": COLORS["ink"], "border": COLORS["line"]}, "box": {"radius": "10px"},
            "states": ["enquiry_page_form_field_focus"]}


__all__ = list(_eb.__all__) + ['_field']
