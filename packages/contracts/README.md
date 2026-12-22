# packages/contracts

Reserved for the versioned renderer/schema release contract described in
`docs/architecture/MIGRATION_MAP.md` ("Release contract to implement after
Stage 1") that Dashboard-WE will consume without maintaining an independent
editable copy of the website masters. The existing `contracts/` directory at
the repo root (added in Stage 1: `master.spec.schema.json`,
`content.schema.json`) remains the validated source of truth for now: this
package will re-export/version it once the renderer-consumption bridge
(Stage 3+) is built, not duplicate it.
