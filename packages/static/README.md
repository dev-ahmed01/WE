# packages/static

Centralised, shared, non-page-specific UI building blocks (buttons, inputs,
forms, cards, icons, navigation, footer, dialogs, badges, tabs, accordions,
loading/error states). Each component keeps its existing CSS/JS content
byte-for-byte on migration — only its location and the paths that reference
it change. See `docs/architecture/MIGRATION_MAP.md` for migration status per
component; only components explicitly listed as migrated here are consumed
from this directory. Everything else is still read from its original
`source/components/` location until migrated individually, per the Stage 2
safe-migration strategy (one component at a time, rebuild + diff against
baseline after every step).

## Migrated so far

| Component | Source | Consumed by |
| --- | --- | --- |
| Buttons | `packages/static/buttons/buttons.css` | `packages/site_builder/pipeline.py` (`asset("css", ...)` call sites) |
