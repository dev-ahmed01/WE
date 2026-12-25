# Shared renderer integration (WE ↔ Dashboard-WE)

Stage 3 requires: "a shared deterministic rendering engine ... usable by
both the WE build process and Dashboard-WE publishing through an
approved versioned package" and "do not maintain two independent
implementations of the same template renderer."

## What exists today

`do-not-touch/source/renderer/` in this repo (WE) re-exports `make_head` and
`json_ld` from `do-not-touch/source/site_builder/seo.py` — the exact functions
WE's own build already calls. This is real: nothing was duplicated or
rewritten to make this export possible, and WE's build continues to
call the same functions directly (see `do-not-touch/source/site_builder/pipeline.py`).
Scope is SEO/head generation only — see `do-not-touch/source/renderer/__init__.py`'s
own docstring for why section-body rendering isn't included (no generic
section renderer exists anywhere in this codebase yet; it's bespoke
per-page composition, which is a larger piece of follow-on work, not
something to fake here).

## Why Dashboard-WE can't just `pip install` this

Neither repo publishes to a private package index, and this engagement's
non-negotiable rules don't authorize standing up new infrastructure
(a registry, CI publishing credentials) unilaterally. Two real options,
neither executed here without the infra decision being made explicitly:

1. **Vendor + drift-check (interim, no new infra).** Dashboard-WE keeps
   a copy of `do-not-touch/source/renderer/` (and its one dependency,
   `do-not-touch/source/site_builder/seo.py` + the three modules it imports:
   `config.py`, `assets.py`, `navigation.py`) under its own tree, with a
   provenance header naming the exact WE commit it was copied from.
   A CI check in Dashboard-WE diffs its vendored copy against WE's `main`
   at a pinned commit and fails if they've drifted — catching exactly the
   "two independent implementations silently diverge" failure mode the
   brief warns against, without requiring a registry.
2. **Real package registry (the eventual fix).** WE's CI publishes
   `do-not-touch/source/renderer` (plus its dependencies) to a private index on
   tag/release; Dashboard-WE depends on it as a normal pinned
   dependency. This needs someone to choose and provision a registry
   (GitHub Packages, a private PyPI, etc.) and wire WE's publish step —
   a deployment/ops decision, not a code change, and out of scope for an
   developer to decide unilaterally.

**This stage did not implement either integration inside Dashboard-WE.**
Doing so means editing a second repository's dependency management and
CI without the ability to run Dashboard-WE's own test suite against the
change in a combined way that proves nothing broke across the repo
boundary — exactly the kind of cross-repo risk the brief's rules (one
dedicated branch per stage, test before completing) are meant to
prevent. What *is* done: the WE-side half (`do-not-touch/source/renderer/`) is real
and importable today, so whichever option gets chosen, there is one
canonical implementation on the WE side to point at — the renderer
itself does not need to be built twice.

## Next step, if this proceeds

Pick option 1 or 2 above (a product/infra decision), then:
- Option 1: add the vendored copy + drift-check script to Dashboard-WE
  in its own branch, verified by running Dashboard-WE's existing test
  suite (confirmed passing at 118/1 skipped as of this engagement — see
  `docs/architecture/MIGRATION_MAP.md`) before and after.
- Option 2: provision the registry, add a publish step to WE's CI, add
  the dependency to Dashboard-WE's `requirements.txt`/`pyproject.toml`.
