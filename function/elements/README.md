# elements/ — the shared primitive library

One place that owns the design of every reusable primitive on the site
(buttons, cards, pills, backgrounds, bullets), so the whole site stays uniform.

## The rule

- **Change the design everywhere →** edit it here, in `elements/`.
- **Change one page / property only →** edit that page's folder
  (`function/<page>/`), overriding just the fields that differ.

## How it fits together

```
_design_system.py      raw tokens (colours, type, spacing)
        │
elements/element_base.py   the primitives, built from tokens:
        │                  primary_button / secondary_button / tertiary_button /
        │                  accent_button, highlight_card / navigation_card,
        │                  cta_pill / detail_pill, bullet, backgrounds, section rhythm
        │
function/<page>/<page>_base.py   imports the hub, delegates its helpers to it
        │
function/<page>/<page>_page_*.py   page elements call the shared primitive and
                                   override only page-specific content
```

## Examples

Global — make every primary button bigger: edit `primary_button` /
`BUTTON_BOX` in `element_base.py`. Every page's primary button updates.

Page-specific — the city "category" tile needs its own markup: `city_base.py`
calls `navigation_card(...)` (shared design) then overrides `html` locally. The
card's surface, shadow and padding still come from the hub; only the markup is
city's.

## Terminology ↔ senior's element/use matrix ↔ real class

See the docstring at the top of `element_template.py` for the full mapping
(primary = `.btn-red` / Main CTA, secondary = `.btn-line` / Second CTA,
highlight card = `.we-hl__card`, navigation card = `.office-tile`,
cta pill = `.cat-pill`, detail pill = `.hero-tag`, …).

Reference-only design docs — not used by the site build.
