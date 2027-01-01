"""Shared elements — the one vocabulary of primitives every page composes.

Instead of each page shipping its own button / card / pill, pages reference these
canonical elements so the site stays uniform. Each primitive lives in its own
file (named by function); element_base.py holds the shared tokens + record
builders. GROUPS lists the element files per family; catalogue() resolves each
into its design record.

Terminology  ->  senior's element/use matrix  ->  real site class
--------------------------------------------------------------------------
BUTTONS
  element_button_primary     Main CTA (highlight)        .btn-red
  element_button_secondary   Second CTA (navigation)     .btn-line
  element_button_tertiary    general detail              .btn-ink
  element_button_anchor      Anchor text (inline CTA)    a.sol-link / a.lk-c
CARDS
  element_card_highlight     Card 1 (highlight)          .we-hl__card
  element_card_navigation    Card 2 (navigation)         .office-tile / .we-lc__card
PILLS
  element_pill_cta           Pill 1 (CTA)                .cat-pill
  element_pill_detail        Pill 2 (general detail)     .hero-tag / .we-pill
BACKGROUNDS
  element_background_page     Page background (highlight) --we-surface
  element_background_hero     Hero section bg (nav)       --we-section-hero
MISC
  element_bullet_point        Bullet point                .check / .checklist li
  element_section_rhythm      Section padding/margin/design  .section --we-section-*

Reference only — not imported by the build.
"""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

BUTTONS = [
    "element_button_primary",      # + element_button_primary_hover
    "element_button_secondary",    # + element_button_secondary_hover
    "element_button_tertiary",     # + element_button_tertiary_hover
    "element_button_anchor",       # + element_button_anchor_hover
]

CARDS = [
    "element_card_highlight",      # + element_card_highlight_hover
    "element_card_navigation",     # + element_card_navigation_hover
]

PILLS = [
    "element_pill_cta",            # + element_pill_cta_hover
    "element_pill_detail",         # + element_pill_detail_hover
]

BACKGROUNDS = [
    "element_background_page",
    "element_background_hero",
]

MISC = [
    "element_bullet_point",
    "element_section_rhythm",
]

GROUPS = {
    "buttons": BUTTONS,
    "cards": CARDS,
    "pills": PILLS,
    "backgrounds": BACKGROUNDS,
    "misc": MISC,
}


def resolve(names):
    """Resolve element file names into their design records."""
    return [getattr(importlib.import_module(n), n)() for n in names]


def catalogue():
    """[(family, [design_record, ...]), ...] for the whole shared library."""
    return [(family, resolve(names)) for family, names in GROUPS.items()]


if __name__ == "__main__":
    total = 0
    for family, records in catalogue():
        print(f"{family:12} {len(records)} element(s)")
        total += len(records)
    print(f"{'TOTAL':12} {total} base element(s) (+ hover state files)")
