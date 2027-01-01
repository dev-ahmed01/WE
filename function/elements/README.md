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
function/<module>/<module>_template.py   the page's sections name the shared
        │                                 primitives they compose (`uses`)
        │
function/<module>/<module>_function.py   the module's form + table + template
                                         driver (the "brain")
```

Each page module is just those **two files**; there are no per-element files.
The primitives they compose all live here in `elements/`.

## Examples

Global — make every primary button bigger: edit `primary_button` /
`BUTTON_BOX` in `element_base.py`. Every module that composes it updates.

Page-specific — a module needs its own markup/content: it stays in that
module's `_function.py` / `_template.py` (its form fields and section content),
while the primitive's look still comes from the hub; only the content is
city's.

## Terminology ↔ senior's element/use matrix ↔ real class

See the docstring at the top of `element_template.py` for the full mapping
(primary = `.btn-red` / Main CTA, secondary = `.btn-line` / Second CTA,
highlight card = `.we-hl__card`, navigation card = `.office-tile`,
cta pill = `.cat-pill`, detail pill = `.hero-tag`, …).

Reference-only design docs — not used by the site build.
