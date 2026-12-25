# `new/` — design blueprint (reference only)

This folder is an **inert blueprint** of the Workspace by Emlen site, kept on
GitHub only. Nothing here is imported by the build engine, served by the live
site, or shown in the dashboard — the build output in `/public` is byte-for-byte
unchanged by anything in `new/`. It exists so every element and every page type
has a single, documented design definition.

```
new/
├─ function/                      design source — one folder per page type
│   ├─ _design_system.py          shared tokens (mirrors master/static/design-system)
│   └─ <page>/<page>_functions/
│        ├─ <page>_design.py      every element, one design function each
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

Each page type has a `<page>_functions/` folder containing **one file per
element**:

- **`<ElementName>.py`** — a single element design function, named
  `<page>_page_<section>_<element>_NN_Variant`
  (e.g. `home_page_nav_button_03_Red.py`, `home_page_nav_button_04_HoverOnRed.py`).
  Each returns a design record: the element, its CSS selector, markup, colour,
  type, box/shadow and any hover/focus state variants. State variants are their
  own files too.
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

### `function/_shared/chrome_functions/` — the nav + footer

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
