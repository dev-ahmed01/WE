# Workspace by Emlen

Static public website for `workspacebyemlen.co.uk`. Existing page designs and lead handlers are composed at build time into `public/`; shared components have one editable source.

## Project structure

Design lives under `new/source/`; everything else lives under `do-not-touch/`. The top level is deliberately minimal.

| Location | Responsibility |
| --- | --- |
| `new/source/static/` | Design system and shared static components — `design-system/` (colour and spacing tokens), `buttons/`, `cards/` (incl. highlight cards), `forms/`, `navigation/`, `sections/`, `footer/`, `dialogs/`, plus the shared `runtime/` (browser config, lead delivery, base CSS) and global `styles/` |
| `new/source/dynamic/` | Per-section design modules — the content-driven design of each page section |
| `new/source/pages/static/` | Fixed pages that rarely change — `home/`, `enquiry/`, `legal/`, `error/`, `locations/` |
| `new/source/pages/dynamic/<category>/` | Per-category page content and its template — `solution/`, `property/`, `city/`, `country/`, `category/`. Each holds the master template plus the pages created from it (the ones that multiply, named in the admin) |
| `new/source/database/` | Data: page registry (`pages.json`), solution catalogue, navigation groups and the location roster (`locations.json`) |
| `do-not-touch/` | Everything the site needs but nobody edits by hand — `engine/` (the build pipeline, page composers, component renderers), `contracts/` (content and spec schemas), `master.spec.json`, `docs/`, build requirements |
| `tools/` | Stable build/serve commands, audits and browser regression checks |
| `public/` | Generated deployable website; never edit directly |
| `deploy/` | Contabo, web-server and deployment configuration |

The build engine lives in `do-not-touch/engine/` rather than inside `new/source/`, so the `new/source/` tree stays design-only. See [the editing guide](do-not-touch/docs/project-docs/project-structure.md) for component ownership and page routes.

## Build and preview

Requires Python 3.12+, Pillow and Node.js for browser tests.

```sh
python3 -m pip install -r do-not-touch/requirements-build.txt
npm install
EMLEN_SITE_URL=https://workspacebyemlen.co.uk python3 tools/build.py
npm run serve
```

The build replaces `public/`. For isolated output, set `EMLEN_OUT=/tmp/we-site-generated`. `EMLEN_SRC` can point to another source tree with the same directory structure. Asset paths require hosting at the domain root.

## Validate

```sh
npm run check
npx playwright install chromium
npm run test:browser
```

Start the preview server before browser tests. If Chromium is already installed, set `EMLEN_CHROMIUM_PATH` to its executable. CI builds in an isolated directory and tests desktop and mobile behaviour before deployment.

## Deploy

A successful push validation on `main` triggers the existing Contabo release workflow. Its build entry point remains `python3 tools/build.py`; the release rebuilds the site from source. Apache/nginx/Docker hosting configurations remain in `deploy/`.

The `.co.uk` site deliberately retains **noindex/nofollow**, a crawl disallow and an empty sitemap until launch is authorised.

Lead delivery is configured in `new/source/static/runtime/config.js`. An empty `leadEndpoint` uses the existing WhatsApp fallback; it never reports a submitted lead as delivered before the user sends it. Runtime configuration in generated `public/` is overwritten on the next build.
