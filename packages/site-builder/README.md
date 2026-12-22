# packages/site-builder

This hyphenated directory cannot be the actual Python package for the
build pipeline split: Python import paths can't contain a hyphen
(`import site-builder` is a syntax error), and `tools/build.py` imports
the pipeline as `from site_builder.pipeline import main` after adding
`packages/` to `sys.path`. Renaming the live package to match this
directory's name would mean either breaking that import or adding a
second resolution mechanism for no real benefit — not worth the risk to
a production entry point for a cosmetic directory name.

**The module split itself is done** — it lives in the existing
underscore-named `packages/site_builder/` package, alongside the
pre-existing `pages/` and `components/` submodules (which already
provided per-family template composition and shared-section rendering
before this stage). `pipeline.py` shrank from 1,794 to 1,475 lines by
extracting into:

| Module | Responsibility |
| --- | --- |
| `packages/site_builder/config.py` | Site-wide constants (brand, contact, robots policy) |
| `packages/site_builder/assets.py` | Asset processing — fingerprinted CSS/JS writes, data-URI extraction/dedup |
| `packages/site_builder/html_parsing.py` | Head/body splitting, `<meta>` collection, CSS generation, JS generation (inline-script extraction) |
| `packages/site_builder/navigation.py` | Navigation generation — mega-menu data, `navigation.js`/`navigation.css` assembly |
| `packages/site_builder/media.py` | Icon/favicon/Open Graph image generation |
| `packages/site_builder/seo.py` | SEO generation — `<head>` composition, JSON-LD |
| `packages/site_builder/pages/*.py` (pre-existing) | Template composition, one file per page family |
| `packages/site_builder/components/*.py` (pre-existing) | Section rendering for shared components (cards, footer, forms) |

`pipeline.py` itself is now specifically the **static page generation**
orchestrator (`main()`): it owns the per-page build loop and imports
everything else. `tools/build.py` is unchanged and still works.

Verified by full rebuild: output is byte-identical to the pre-split
build (apart from the two PDFs' embedded timestamps, a known, documented
non-determinism — see `docs/architecture/MIGRATION_MAP.md`), and the
full check suite (`check_links.py`, `check_noindex.py`,
`check_navigation.js`, `validate_master_spec.py`) passes.
