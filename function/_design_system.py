"""Shared design tokens for the element catalogue.

Mirrors do-not-touch/source/static/design-system/tokens.css and the component CSS so every
design function can reference the same source-of-truth values. Reference only —
not used by the build.
"""

# --- Colour tokens (tokens.css :root) -------------------------------------
COLORS = {
    "red": "#ED2024",       # --red  : primary brand / CTA
    "yellow": "#FFB900",    # --yellow: secondary accent
    "ink": "#161616",       # --ink  : headings / primary text
    "muted": "#67636A",     # --muted: secondary text
    "surface": "#FFFAF7",   # --surface: page background
    "line": "#EFE6E3",      # --line : hairline borders
    "white": "#FFFFFF",
}

# --- Typography -----------------------------------------------------------
TYPE = {
    "head": "'Bricolage Grotesque', Arial, sans-serif",   # --head: display / headings
    "body": "'Poppins', 'Segoe UI', Arial, sans-serif",   # --body: body / UI
}

# --- Spacing scale (8px base) --------------------------------------------
SPACING = {"sp1": "8px", "sp2": "16px", "sp3": "24px", "sp4": "32px",
           "sp6": "48px", "sp8": "64px", "sp12": "96px"}

# --- Button variants (buttons.css) ---------------------------------------
# All buttons: height 50px, radius 13px, Poppins 600 13px, padding 12px 22px.
BUTTONS = {
    "btn-red":    {"bg": "#ED2024", "fg": "#FFFFFF", "hover_bg": "#ED2024",
                   "shadow": "0 8px 18px rgba(237,32,36,.16)", "role": "primary"},
    "btn-yellow": {"bg": "#FFB900", "fg": "#161616", "hover_bg": "#E5A600",
                   "shadow": "0 8px 18px rgba(255,185,0,.18)", "role": "primary"},
    "btn-ink":    {"bg": "#161616", "fg": "#FFFFFF", "hover_bg": "#303030",
                   "shadow": "0 6px 16px rgba(22,22,22,.07)", "role": "primary"},
    "btn-line":   {"bg": "transparent", "fg": "#161616", "border": "1px solid #EFE6E3",
                   "hover_bg": "#FFFAF7", "role": "secondary"},
}
BUTTON_BOX = {"height": "50px", "radius": "13px", "pad": "12px 22px",
              "type": {"family": "Poppins", "weight": 600, "size": "13px"}}


def button_record(label, variant, href="/enquiry/", extra_class="", state=None):
    """Helper: build a consistent design record for a button element."""
    spec = BUTTONS[variant]
    cls = ("btn " + variant + (" " + extra_class if extra_class else "")).strip()
    return {
        "element": "Button — %r" % label,
        "selector": "a." + ".".join(cls.split()),
        "variant": variant,
        "state_of": state,
        "html": '<a class="%s" href="%s">%s</a>' % (cls, href, label),
        "color": {"bg": spec["bg"], "fg": spec["fg"]},
        "hover": {"bg": spec.get("hover_bg")},
        "border": spec.get("border"),
        "type": BUTTON_BOX["type"],
        "box": {"height": BUTTON_BOX["height"], "radius": BUTTON_BOX["radius"],
                "pad": BUTTON_BOX["pad"]},
        "shadow": spec.get("shadow"),
    }
