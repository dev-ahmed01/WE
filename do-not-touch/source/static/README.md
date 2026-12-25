# do-not-touch/source/static

Centralised, shared, non-page-specific UI building blocks. Each component
keeps its existing CSS/JS/HTML content byte-for-byte on migration — only
its location and the paths that reference it change. See
`docs/architecture/MIGRATION_MAP.md` for the full migration log (what
broke, what was fixed, how each migration was verified).

## Migrated

| Component | Location | Consumed by |
| --- | --- | --- |
| Buttons | `buttons/buttons.css` | `do-not-touch/source/site_builder/pipeline.py` |
| Forms | `forms/{forms.css,enquiry.html}` | `do-not-touch/source/site_builder/pipeline.py`; registered as the `GSEQ` global section in `master.spec.json` |
| Cards | `cards/{cards.css,matched-card-corners.css,quadrant-highlights.{css,js}}` | `do-not-touch/source/site_builder/pipeline.py`, `do-not-touch/source/site_builder/components/cards.py` |
| Dialogs | `dialogs/brochure-dialog.css` | `do-not-touch/source/site_builder/pipeline.py` |
| Sections (global layout primitives) | `sections/sections.css` | `do-not-touch/source/site_builder/pipeline.py` |
| Navigation | `navigation/{navigation.css,navigation.js}` | `do-not-touch/source/site_builder/pipeline.py`; referenced by all 11 template families in `master.spec.json` |
| Footer | `footer/{footer.css,icons.css,icons.json,directory.js,directory.json,template.html}` | `do-not-touch/source/site_builder/components/footer.py`; `template.html` referenced by all 11 template families in `master.spec.json` |

Every migrated component's source directory under the old
`source/components/` is now empty (kept as empty directories only
because nothing in this pass was asked to delete them; safe to remove in
a later housekeeping pass once confirmed nothing external references the
old paths).

## Explicitly not centralised here, and why

The brief's full wishlist also named Inputs, Icons (as their own system),
Badges, Tabs, Accordions, and loading/error states. Inspection (rule 1 —
verify before assuming) found **no distinct shared implementation of any
of these** in the current codebase:

- **Inputs** exist only as rules inside `forms/forms.css` — there is no
  separate input component to extract without splitting that file by
  selector, which is a markup/CSS-authoring decision, not a file move,
  and carries real regression risk if a selector boundary is misjudged.
  Left as part of Forms until a page actually needs an input used outside
  a form context.
- **Icons**: the only centralised icon system found is footer-specific
  (`footer/icons.css`/`icons.json`); other icons are inline SVG embedded
  per-page. No separate shared icon component exists to move.
- **Badges, Tabs, Accordions, loading/error states**: a repo-wide search
  for these class-name patterns found no dedicated shared implementation
  — these UI patterns are either not used on this site today, or are
  implemented ad hoc inline where they appear.

Fabricating empty package directories for components that don't exist
yet would misrepresent the codebase to future developers reading this file.
If one of these patterns is introduced later, it should get its own
`do-not-touch/source/static/<name>/` at that point, following the same pattern as
the components above.
