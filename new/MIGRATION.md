# Migration — make `new/` the source, retire `master/` + root `public/`

Goal: `new/` becomes the real, buildable source of the Workspace by Emlen site;
the old `master/` tree and the root `public/` output are removed. **Nothing is
deleted until a byte-identical replacement is proven green in CI and the live
deploy is repointed.**

## Why this is staged, not a delete

- The live site is **built by the engine** in `do-not-touch/engine/` reading
  `master/` (`ROOT/master` → templates, sections, content, data) and **output to
  `public/`**.
- **CI** ("Build and check public website") runs that engine against `master/`.
- The **Contabo deploy** serves root `public/`: `deploy/Dockerfile` does
  `COPY public/ …` and the root-owned `deploy/automation/we-site-release`
  rebuilds from source into `public/`.

Deleting `master/` or `public/` before the replacement exists breaks CI (nothing
to build) and the live deploy (nothing to serve/rebuild). `new/function` is design
**documentation** (dicts describing elements); it cannot emit the site on its own.

## Stages

| # | Stage | Deletes | Who | Gate to proceed |
|---|-------|---------|-----|-----------------|
| 0 | **Blueprint** — design catalogue in `new/function/`, organised mirror in `new/public/`. | — | ✅ done | — |
| 1 | **Full site in `new/public/`** — `new/public/` holds every served page, byte-identical to `public/`. | — | ✅ done | — |
| 2 | **Relocate the build source under `new/`** — move the engine + `master/` content so `new/` is a standalone buildable source. Build still outputs to root `public/` (deploy unchanged). | `master/` (root) **after** CI is green | Claude | CI builds byte-identical `public/` from `new/` |
| 3 | **Dashboard connection** — repoint Dashboard-WE (CMS) to edit `new/`'s content and build from `new/`; verify add/edit/publish still works. | — | Claude + check | CMS round-trip verified |
| 4 | **Contabo cutover** — operator repoints `deploy/Dockerfile` + `we-site-release` to the new source/output and re-installs the service. | root `public/` (git) **after** cutover | **Contabo operator** (root-owned) | Live deploy serves from new paths |

## What I can and cannot do

- **Can do (Stages 2–3):** relocate the engine + content under `new/`, make the
  build + CI build from `new/`, prove byte-identical output, wire the dashboard —
  each as its own CI-gated PR, deleting `master/` only once the build is green.
- **Cannot do (Stage 4):** repoint/re-install `we-site-release` on Contabo — it is
  root-owned on your server. You (or your operator) run the cutover; then root
  `public/` can be retired from git (the deploy rebuilds it server-side).

## Deletion gates (explicit)

- `master/` (root) → removed in **Stage 2**, only after CI builds a byte-identical
  site from `new/`.
- `public/` (root, git) → removed **after Stage 4**, once the operator has
  repointed the deploy; until then it must stay (the server serves it).

## Verification at every stage

Each stage ships as a CI-gated PR and must keep the generated site byte-identical
to today's `public/` (checked with a full-tree hash) before merge. No stage merges
red; no deletion happens before its gate is green.
