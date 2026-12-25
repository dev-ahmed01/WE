# do-not-touch/source/design-system

Central design tokens (colour, typography, spacing, component sizes,
radius) extracted from the values measured in
`docs/architecture/DESIGN_SYSTEM.md` (Stage 1).

## `tokens.css`

Moved from `source/pages/solution/design-tokens.css` (same content, byte
for byte — verified by rebuild diff). Defines the actual CSS custom
properties already consumed by the solution-family pages' `rich-hero.css`
and `rich-sections.css`: `--red`, `--yellow`, `--ink`, `--muted`,
`--surface`, `--line`, `--head`, `--body`, and the `--sp-*` spacing scale.
This is a real, already-in-use token set, not a new invention.

## What this stage deliberately did not do

The brief's design-token-extraction step also says "replace redundant
values with the appropriate design tokens where doing so preserves the
approved appearance" and explicitly "do not globally change colours,
typography or spacing during extraction." Those two instructions are in
tension at scale: swapping a literal value for a `var(--token)` reference
in a CSS file that previously had no dependency on `tokens.css` changes
that file's *coupling*, and the only way to be sure it doesn't change
*appearance* is a computed-style/visual diff per changed selector, not
just a build-output byte-diff (byte-diffing only proves nothing changed
when the token's value is moved, not when a new file starts consuming
it). Rather than do that rewiring without that stronger verification
(which needs a visual regression tool not available in this environment,
see `docs/architecture/DESIGN_SYSTEM.md`'s own caution about this), this
pass only **relocated the existing, already-consumed token file**.
Widening which files actually use these tokens (e.g. having `cards.css`,
`buttons.css` etc. reference `--red`/`--sp-*` instead of their own
literal values) is tracked as a follow-up that needs per-selector visual
verification, not bundled into this migration.
