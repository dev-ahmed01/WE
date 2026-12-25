"""Shared design-system imports and record builders for the elements/ library.

elements/ is the single source of truth for the site's reusable primitives —
buttons, cards, pills, backgrounds, bullets — named with ONE consistent
terminology so every page composes the same vocabulary instead of redefining
its own copy. The names follow the existing format (primary / secondary /
_hover, button_record) and map onto the senior's element/use matrix:

    Buttons   primary (Main CTA) · secondary (Second CTA) · tertiary (general
              detail) · anchor (Anchor text)
    Cards     highlight · navigation
    Pills     cta · detail
    Backgrounds  page · hero
    plus      bullet_point, section_rhythm (padding / margin / design)

Selectors below are the real site classes (static/buttons/buttons.css,
static/cards/cards.css, static/sections/sections.css). Reference only — not
used by the build.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from _design_system import (  # noqa: E402
    COLORS, TYPE, SPACING, BUTTONS, BUTTON_BOX, button_record,
)


def hover_record(state_of, trigger=":hover, :focus-visible", **kw):
    """A consistent hover/focus state record that points back at its base element."""
    rec = {"element": "%s — hover state" % state_of, "state_of": state_of, "trigger": trigger}
    rec.update(kw)
    return rec


def card_record(name, use, selector, radius="24px", surface=None, border=None,
                hover_state=None, note=None):
    """A reusable card primitive. `use` is the role (highlight / navigation)."""
    rec = {
        "element": "Card — %s" % name,
        "use": use,
        "selector": selector,
        "color": {"bg": surface or COLORS["white"], "border": border or COLORS["line"]},
        "box": {"radius": radius, "pad": "24px",
                "shadow": "0 10px 28px rgba(22,22,22,.065), 0 2px 6px rgba(22,22,22,.025)"},
    }
    if note:
        rec["note"] = note
    if hover_state:
        rec["states"] = [hover_state]
    return rec


def pill_record(label, use, selector, interactive=True, hover_state=None):
    """A reusable pill primitive. cta = actionable (filter / toggle); detail = label."""
    cls = selector.split(",")[0].strip().lstrip(".")
    if interactive:
        html = '<button type="button" class="%s"><span>%s</span></button>' % (cls, label)
    else:
        html = '<span class="%s"><span>%s</span></span>' % (cls, label)
    rec = {
        "element": "Pill — %s (%r)" % (use, label),
        "use": use,
        "selector": selector,
        "html": html,
        "color": {"bg": COLORS["white"], "fg": COLORS["ink"], "accent": COLORS["red"]},
        "box": {"height": "44px", "radius": "999px"},
    }
    if hover_state:
        rec["states"] = [hover_state]
    return rec


def background_record(name, use, selector, bg, note=None):
    """A reusable background / surface primitive."""
    rec = {"element": "Background — %s" % name, "use": use, "selector": selector,
           "color": {"bg": bg}}
    if note:
        rec["note"] = note
    return rec


def bullet_record(label="Fully furnished & move-in ready"):
    """The shared checklist bullet used across benefit / highlight lists."""
    return {"element": "Bullet point — checklist item", "use": "general detail",
            "selector": ".check, .checklist li",
            "html": '<li class="check"><svg class="check-ic" aria-hidden="true"></svg>'
                    '<span>%s</span></li>' % label,
            "color": {"icon": COLORS["red"], "fg": COLORS["ink"]},
            "type": {"family": "Poppins", "size": "14px", "weight": 400}}


def anchor_record(label, href="/enquiry/", hover_state=None):
    """Inline text link ('Anchor text' in the matrix) — a CTA without a button box."""
    rec = {"element": "Anchor text link — %r" % label, "use": "inline CTA / anchor text",
           "selector": "a.sol-link, a.lk-c",
           "html": '<a class="sol-link" href="%s">%s</a>' % (href, label),
           "color": {"fg": COLORS["red"]},
           "type": {"family": "Poppins", "weight": 600, "size": "13px"},
           "box": {"underline": "animated on hover"}}
    if hover_state:
        rec["states"] = [hover_state]
    return rec


def section_rhythm_record():
    """Section padding / margin / design — the shared vertical rhythm every section inherits."""
    return {"element": "Section rhythm — padding / margin / design",
            "use": "layout",
            "selector": ".section, .section--panel",
            "padding": {"block": "clamp(56px, 8vh, 96px)", "inline": "clamp(16px, 4vw, 48px)"},
            "margin": {"between_sections": SPACING["sp12"]},
            "design": {"surface": COLORS["surface"], "panel_radius": "30px",
                       "panel_shadow": "0 18px 42px rgba(22,22,22,.075)"},
            "note": "Mirrors sections.css --we-section-* tokens; keeps spacing uniform site-wide."}


# --- Named primitive wrappers --------------------------------------------
# Pages call these so a primitive's design is owned here (change once -> every
# page updates). A page passes only its own content (label / href / selector)
# and overrides page-specific fields on the returned record locally.

def primary_button(label, href="/enquiry/", extra_class=""):
    """Red / Main-CTA button."""
    r = button_record(label, "btn-red", href=href, extra_class=extra_class)
    r["use"] = "highlight / primary CTA"
    return r


def secondary_button(label, href="/enquiry/", extra_class=""):
    """Outline / Second-CTA button."""
    r = button_record(label, "btn-line", href=href, extra_class=extra_class)
    r["use"] = "navigation / secondary CTA"
    return r


def tertiary_button(label, href="/enquiry/", extra_class=""):
    """Neutral-dark / general-detail button."""
    r = button_record(label, "btn-ink", href=href, extra_class=extra_class)
    r["use"] = "general detail"
    return r


def accent_button(label, href="/enquiry/", extra_class=""):
    """Yellow accent button."""
    r = button_record(label, "btn-yellow", href=href, extra_class=extra_class)
    r["use"] = "accent CTA"
    return r


def highlight_card(name, selector=".we-hl__card", radius="30px",
                   hover_state=None, note=None):
    """Highlight / illustration card (benefits, highlights)."""
    return card_record(name, "highlight", selector, radius=radius,
                       hover_state=hover_state, note=note)


def navigation_card(name, selector=".office-tile", radius="16px",
                    hover_state=None, note=None):
    """A card whose whole surface links elsewhere (category / location / solution)."""
    return card_record(name, "navigation", selector, radius=radius,
                       hover_state=hover_state, note=note)


def cta_pill(label, selector=".cat-pill", hover_state=None):
    """Actionable pill (filter / toggle)."""
    return pill_record(label, "CTA", selector, interactive=True, hover_state=hover_state)


def detail_pill(label, selector=".hero-tag", hover_state=None):
    """Label / info pill."""
    return pill_record(label, "general detail", selector, interactive=False,
                       hover_state=hover_state)


__all__ = [
    "COLORS", "TYPE", "SPACING", "BUTTONS", "BUTTON_BOX", "button_record",
    "hover_record", "card_record", "pill_record", "background_record",
    "bullet_record", "anchor_record", "section_rhythm_record",
    # named primitive wrappers pages compose:
    "primary_button", "secondary_button", "tertiary_button", "accent_button",
    "highlight_card", "navigation_card", "cta_pill", "detail_pill",
]
