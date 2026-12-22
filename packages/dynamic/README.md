# packages/dynamic

Target home for extracted, independently identifiable website sections
(Home, Category, Solution, Property, City, Country, Shared), one directory
per registered section ID from `master.spec.json` (e.g.
`packages/dynamic/home/HSLM/{section.html,styles.css,behaviour.js,schema.json,defaults.json,tests/}`).

Not yet populated: per the Stage 2 plan, static component centralisation
lands first and is verified before dynamic-section extraction begins (the
brief's own ordering — "do not proceed to master template consolidation
until the reusable packages are stable"). Tracked in
`docs/architecture/MIGRATION_MAP.md`.
