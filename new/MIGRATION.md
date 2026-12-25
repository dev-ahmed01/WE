# Migration — make `new/` the source, retire the old `master/` + root `public/`

Goal: `new/` is the real, buildable source of the Workspace by Emlen site; the old
root `master/` tree and the root `public/` output are removed. **Nothing is deleted
until a byte-identical replacement is proven green in CI.**

## What builds and serves the site

- The engine in `do-not-touch/engine/` reads the source tree and **outputs to
  `public/`**. Both **CI** and the **Contabo deploy** build by running
  `python tools/build.py` (the deploy regenerates into `generated`, then serves it).
- Because both just run `tools/build.py`, repointing the source in the engine
  (`paths.py`) moves the whole pipeline — **no server change needed** to relocate
  the source. `new/function` stays as design *documentation* (dicts describing
  elements); it does not build the site.

## Stages

| # | Stage | Deletes | Who | Gate |
|---|-------|---------|-----|------|
| 0 | **Blueprint** — design catalogue in `new/function/`. | — | done | — |
| 1 | **Full site in `new/public/`** — every served page, byte-identical to `public/`. | — | done | — |
| 2 | **Source relocated to `new/source/`** — the former root `master/` tree now lives at `new/source/`; `paths.py` + every reference repointed; build is byte-identical. | root `master/` | Claude | byte-identical build + all checks green |
| 3 | **Dashboard connection** — point Dashboard-WE (CMS) at `new/source/` content so add/edit/publish still works. | — | Claude + check | CMS round-trip verified |
| 4 | **Retire root `public/` from git** — the deploy regenerates `public/` on every release (`tools/build.py` -> `generated` -> served), so the committed copy is not required by the server. Stop committing it once a release dry-run confirms regeneration. | root `public/` (git) | Claude + deploy dry-run | release regenerates `public/` from `new/source/` |

## Done so far

- **Stages 0, 1, 2 complete.** `master/` -> `new/source/`. The engine (`paths.py`:
  `MASTER = ROOT/"new"/"source"`), the spec (`do-not-touch/master.spec.json`), the
  nav/test tooling and the docs all point at `new/source/`. A full build from
  `new/source/` is **byte-identical** to the previous output (only the two
  timestamped PDFs differ, which are non-deterministic across any two builds), and
  `validate_master_spec`, `check_links`, `check_noindex` and the JS checks all pass.

## Current source layout

```
new/
├─ source/          the buildable site source (was root master/)
│   ├─ static/      design system + shared components
│   ├─ dynamic/     per-section design modules
│   ├─ pages/       static + per-category page content & templates
│   └─ database/    pages.json, navigation, solutions, locations
├─ function/        design documentation (element catalogue, reference only)
└─ public/          full built-site mirror
```

## What's left

- **Stage 3 (dashboard):** Dashboard-WE edits the content tree and triggers builds;
  it must be pointed at `new/source/`. Needs a CMS round-trip test (add/edit a page,
  publish, confirm it builds).
- **Stage 4 (root `public/`):** the deploy regenerates `public/` itself, so the
  committed copy can be dropped once a release dry-run confirms regeneration. This is
  the only step that benefits from checking against the live deploy on Contabo.
