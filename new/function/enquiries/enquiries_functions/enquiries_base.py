"""Shared design-system imports and helpers for enquiries element files."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from _design_system import COLORS, button_record  # noqa: E402


def _field(label, name, tag="input", kind="text", required=True, optional=False):
    opt = " (optional)" if optional else ""
    if tag == "input":
        html = '<input type="%s" name="%s"%s>' % (kind, name, "" if not required else " required")
    elif tag == "select":
        html = '<select name="%s"%s><option>…</option></select>' % (name, "" if not required else " required")
    else:
        html = '<textarea name="%s"></textarea>' % name
    return {"element": "Enquiry field — %s%s" % (label, opt), "selector": "#enquiry-form [name=%s]" % name,
            "html": '<label>%s%s</label>%s' % (label, opt, html),
            "color": {"fg": COLORS["ink"], "border": COLORS["line"]}, "box": {"radius": "10px"},
            "states": ["enquiry_page_form_field_09_FocusRing"]}

__all__ = [
    "COLORS",
    "button_record",
    "_field",
]
