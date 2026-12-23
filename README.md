# Workspace by Emlen

Static public website for `workspacebyemlen.co.uk`. Existing page designs and lead handlers are composed at build time into `public/`; shared components have one editable source.

## Project structure

Everything the site is built from lives under one `master/` tree, organised into buckets:

| Location | Responsibility |
| --- | --- |
| `master/static/` | Shared static design components (footer, navigation, cards, forms, buttons, sections, enquiry dialog) |
| `master/dynamic/` | Shared dynamic design components |
| `master/pages/<category>/` | Per-category page content and its template — `solution/`, `property/`, `city/`, `country/`, `category/` (each holds `content/` and, where applicable, a `template.json`) |
| `master/static-pages/` | Fixed pages that rarely change — `home/`, `enquiry/`, `legal/`, `error/`, `locations/` |
| `master/database/` | Data: page registry (`pages.json`), solution catalogue, navigation groups and the location roster (`locations.json`) |
| `master/other/` | The build engine and everything else — `site_builder/` (pipeline, page composers, component renderers), `runtime/` (browser config, lead delivery, base CSS), `styles/` (global typography, background, consistency, finishing), `renderer/`, `design-system/`, `contracts/` |
| `tools/` | Stable build/serve commands, audits and browser regression checks |
| `public/` | Generated deployable website; never edit directly |
| `deploy/` | Contabo, web-server and deployment configuration |

See [the editing guide](docs/project-structure.md) for component ownership and page routes.

## Build and preview

Requires Python 3.12+, Pillow and Node.js for browser tests.

```sh
python3 -m pip install -r requirements-build.txt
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

Lead delivery is configured in `master/other/runtime/config.js`. An empty `leadEndpoint` uses the existing WhatsApp fallback; it never reports a submitted lead as delivered before the user sends it. Runtime configuration in generated `public/` is overwritten on the next build.
