# `new/` — design blueprint (reference only)

This folder is an **inert blueprint** of the Workspace by Emlen site, kept on
GitHub only. Nothing here is imported by the build engine, served by the live
site, or shown in the dashboard — the build output in `/public` is byte-for-byte
unchanged by anything in `new/`. It exists so every element and every page type
has a single, documented design definition.

```
new/
├─ function/                      design source — one folder per page type
│   ├─ _design_system.py          shared tokens (mirrors do-not-touch/source/static/design-system)
│   ├─ nav-and-footer/            the shared nav + footer elements
│   └─ <page>/
│        ├─ <ElementName>.py      one file per element (named by function)
│        ├─ <page>_base.py        shared tokens/helpers for this page
│        └─ <page>_template.py    section-by-section composition of those elements
└─ public/                        organised output mirror
    ├─ asset/                     pictures (img + icons)
    ├─ category/                  multiplied category pages
    ├─ solution/                  multiplied solution pages
    ├─ location/                  multiplied location pages
    ├─ properties/                multiplied property pages
    └─ pages/                     single pages (home, enquiry, legal, the two landings)
```

## `function/` — element design + template

Each page type has its own folder (`home/`, `city/`, `all-locations/`, …)
containing **one file per element, named by function** (not by content or
index):

- **`<ElementName>.py`** — a single element design function named for its
  **role**, e.g. `location_page_listing_card.py`, `home_page_amenity_pill.py`,
  `enquiry_page_form_field.py`, `city_page_brochure_button.py`. Each returns a
  design record: the element, its CSS selector, markup, colour, type, box/shadow
  and its state variants.
- **Repeated content instances collapse to one file.** The four location cards
  (WE 1001–1004), the twelve clientele logos, the eight amenity pills, etc. are
  each the *same* component with different content, so each is one function file
  (`…_listing_card`, `…_clientele_logo`, `…_amenity_pill`) rather than one file
  per instance. Different content is fine — the file documents the type.
- **State variants are their own files**, tied to the function:
  `…_hover`, `…_open`, `…_focus` (e.g. `home_page_amenity_pill_hover.py`).
- **`<page>_base.py`** — the shared design-system imports (tokens, button
  helper) and any private helpers the element files reuse, re-exported so each
  element file does `from <page>_base import *`.
- **`<page>_template.py`** — the page assembled top to bottom: a `TEMPLATE`
  mapping of `section -> [element file names]` in render order, and
  `page_template()` which imports each element file and resolves its record.

Page types: `home`, `category`, `solution`, `enquiries`, `legal`,
`properties`, `all-solutions` (solutions landing), `all-locations` (locations
landing). `city`, `country` and `error` are carried over from the earlier
catalogue so no page type is lost.

### `function/nav-and-footer/` — the shared nav + footer

The top nav and footer are the same across pages, so they are catalogued once
here instead of being repeated in every page folder:

- **full nav** (`header.nav`) — logo, links, CTAs → used by `home` and
  `properties` (which renders the same elements under `header.we-nav`).
- **minimal header** (`header.legal-original`) — logo only → used by the
  content pages (category, solution, enquiries, legal, the two landings, city,
  country).
- **universal footer** — brand + Solutions / Locations / Company / Legal
  columns → every page but `404`.

Each page's `<page>_template.py` pulls the right variant from
`chrome_template.py` (`FULL_NAV`, `MINIMAL_HEADER`, `FOOTER`) and composes it
around that page's own sections, so every page covers its header and footer
without duplicating the files.

## `public/` — organised output mirror

A by-type view of the generated site: the pictures under `asset/`, the
multiplied page families under `category/ solution/ location/ properties/`,
and the single (non-multiplied) pages under `pages/`. Reference copies — the
served site is still `/public` at the repo root.
