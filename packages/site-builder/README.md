# packages/site-builder

Target home for the refactored build pipeline, splitting
`packages/site_builder/pipeline.py` into modules for template composition,
section rendering, asset processing, CSS generation, JS generation, global
layout, SEO generation, navigation generation and static page generation.
Not yet populated: `packages/site_builder/` (existing, underscore-named)
remains the live implementation and `tools/build.py` entry point until this
split is executed and verified module-by-module. See
`docs/architecture/MIGRATION_MAP.md`.
