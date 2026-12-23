# Design system baseline

Live desktop reference inspection on 22 Dec 2026 confirmed H1 48px, body Poppins/Arial and primary red `#ED2024` on the three approved pages. This overrides older mentions of `#DF2024`; `pipeline.py` normalises both aliases to `#ED2024`. No token refactor is applied in Stage 1.

Computed values from live references (Chrome, 1440px desktop and 390px mobile; sampled the first matching H1/H2/H3/button/card, so page-specific variants can differ):

| Master | View | H1 | H2 | Card heading | Body | Sample card radius | Sample button size/radius | Sample hover transition |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MT-S | Desktop | 48px | 36px | 21px | 14px | 24px | 13px / 13px | 0.18s |
| MT-S | Mobile | 34.32px | 28.08px | 21px | 14px | 22px | 13px / 13px | 0.18s |
| MT-C | Desktop | 48px | 36px | 21px | 14px | 24px | 13px / 13px | 0.22s |
| MT-C | Mobile | 34.32px | 28.08px | 21px | 14px | 22px | 13px / 13px | 0.22s |
| MT-P | Desktop | 48px | 36px | 21px | 14px | 24px | 13px / 999px | variable, 0.22–0.6s |
| MT-P | Mobile | 34.32px | 28.08px | 21px | 14px | 22px | 13px / 999px | variable, 0.22–0.6s |

Heading family is Bricolage Grotesque, body/buttons Poppins. Dark text is rgb(22,22,22). MT-P's first paragraph is 16px and bold despite the 14px body root. These are observed selector values, not a mandate to unify intentional variants.

Existing style ownership: `source/pages/solution/design-tokens.css`, `source/styles/typography.css`, `consistency.css`, `site-polish.css`, `source/runtime/site.css`, page master embedded styles and component CSS. Existing reference audit `docs/design-system-audit.md` predates many current pages and must not be treated as a live token inventory. Starting editorial targets H1 48px, H2 36px, cards 21px, body 14px, buttons 13px require per-breakpoint computed-style verification before consolidation.

Known current values: red #ED2024, dark #161616; primary CTA uses pill radius 999px in legacy audit, but variants remain. Runtime mobile touch minimum 2.75rem; breakpoints seen in `source/runtime/site.css`: 77.5em, 73.75em, 56.25em, 53.75em, 47.5em, 37.5em and 22.5em; footer max width 73.75rem. Exact card radius, container width per family, section gaps, border opacity, hover and animation timing are scattered among page CSS and inline masters. Their authoritative baseline is the screenshots and current source, pending computed-style extraction across all sizes. Do not flatten intentional variants.

Visual baseline: `docs/architecture/visual-baseline/` has full-page desktop 1440×900, tablet 768×1024 and mobile 390×844 browser viewport captures for MT-S, MT-C and MT-P. Captures may exclude content loaded only after scroll; use browser interaction tests as a separate gate. Compare against a fixed renderer build, font environment and content snapshot to avoid false positives.
