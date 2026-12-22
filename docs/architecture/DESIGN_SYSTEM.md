# Design system baseline

Live desktop reference inspection on 22 Dec 2026 confirmed H1 48px, body Poppins/Arial and primary red `#ED2024` on the three approved pages. This overrides older mentions of `#DF2024`; `pipeline.py` normalises both aliases to `#ED2024`. No token refactor is applied in Stage 1.

Existing style ownership: `source/pages/solution/design-tokens.css`, `source/styles/typography.css`, `consistency.css`, `site-polish.css`, `source/runtime/site.css`, page master embedded styles and component CSS. Existing reference audit `docs/design-system-audit.md` predates many current pages and must not be treated as a live token inventory. Starting editorial targets H1 48px, H2 36px, cards 21px, body 14px, buttons 13px require per-breakpoint computed-style verification before consolidation.

Known current values: red #ED2024, dark #161616; primary CTA uses pill radius 999px in legacy audit, but variants remain. Runtime mobile touch minimum 2.75rem; breakpoints seen in `source/runtime/site.css`: 77.5em, 73.75em, 56.25em, 53.75em, 47.5em, 37.5em and 22.5em; footer max width 73.75rem. Exact card radius, container width per family, section gaps, border opacity, hover and animation timing are scattered among page CSS and inline masters. Their authoritative baseline is the screenshots and current source, pending computed-style extraction across all sizes. Do not flatten intentional variants.

Visual baseline: `docs/architecture/visual-baseline/` has full-page desktop 1440×900, tablet 768×1024 and mobile 390×844 browser viewport captures for MT-S, MT-C and MT-P. Captures may exclude content loaded only after scroll; use browser interaction tests as a separate gate. Compare against a fixed renderer build, font environment and content snapshot to avoid false positives.
