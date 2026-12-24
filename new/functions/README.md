# `new/functions` — element design catalogue

A standalone, documentation-only catalogue of **every UI element** used across the
Workspace by Emlen site, one *design function* per element. It mirrors how the site
is built, but it is a reference only — nothing here is imported by the build engine,
so it never reflects on the live site or the dashboard. It just lives in the repo.

## Why `new`
Everything in this folder is prefixed `new` on purpose, to keep it clearly separate
from the live engine. The prefix appears **only here**; it is not wired into
`master/`, `do-not-touch/engine/`, `public/` or any build step.

## Layout
One folder per page, one design file per page:

```
new/functions/
  _design_system.py     shared tokens — colours, type, spacing, button variants
  home/home_design.py           every element on the home page
  location/location_design.py   the Locations page
  category/category_design.py   a category page (Coworking template)
  solution/solution_design.py   a solution page (One-Person Office template)
  enquiry/enquiry_design.py     the Enquiry page
  city/city_design.py           a city page (split hero + category grid)
  country/country_design.py     a country page
  property/property_design.py   a property / WE-code page (e.g. WE 1001)
  legal/legal_design.py         a legal / policy document page
  error/error_design.py         the 404 page
```

All ten page templates on the site are covered (163 catalogued elements).

## A design function
Each function describes one element (or one state of one element) and returns a
design record: the element's real markup, its selector, colours, type, box metrics,
shadow and which state-functions belong to it. For example:

```python
home_page_nav_button_01_Red()          # the default red "Enquire now" CTA
home_page_nav_button_02_HoverOnRed()   # its hover / focus state
```

## Naming
`<page>_page_<section>_<element>_<NN>_<Variant>`

- `<page>` — home, location, category, solution, enquiry
- `<section>` — nav, hero, amenities, clientele, footer, benefits, form, …
- `<element>` — button, link, card, pill, logo, heading, image, field, …
- `<NN>` — a two-digit index within that element group (01, 02, …)
- `<Variant>` — the visual variant or state (Red, Line, Yellow, HoverOnRed,
  FocusOnRed, Default, …)

All values are taken from the real design tokens in
`master/static/design-system/tokens.css` and the component CSS.
