"""Reconstitutes the four duplicated One-Person-Office-family pages from
the canonical MT-S template plus a small per-page patch, instead of each
page keeping its own ~2,600-line copy of master.html in source control.

Why this exists
----------------
master.spec.json's MT-S family (SSHR/SSVL/SSOP/SSCN/SSBN/SSST/SSLO/GSEQ/
SSTE/GSFQ) names a single canonical_template_source,
`source/pages/one-person/master.html`. In reality, before this change,
four more page routes (private-office, small-team-office,
large-team-office, full-floor-office) each kept a *second, separately
maintained* ~2,600-line copy of that file, diverging only in a handful of
lines (title/meta/OG tags, the hero copy block, a couple of section
paragraphs, and a few FAQ entries) -- see
docs/architecture/DUPLICATE_SECTIONS.md for the verified-by-diff findings
that motivated this.

What this module does
----------------------
Each of the four `do-not-touch/source/solution/overrides/<key>.json` files is a
difflib.SequenceMatcher opcode list computed directly from the *original*
duplicate file against the canonical one-person/master.html -- not
hand-transcribed. `materialize(key)` replays those opcodes against the
live canonical file to reconstitute the exact same HTML that used to live
in the duplicate file, byte for byte. This was verified before the
duplicate files were removed: rendering every one of the four keys this
way reproduced the original duplicate file's bytes exactly, and a full
site rebuild diffed byte-identical against the pre-change baseline.

one-person/master.html itself is untouched and remains the canonical
template referenced throughout master.spec.json; nothing here changes
how it, or any other page, is read or rendered.

What this does NOT do
----------------------
It does not make MT-S template-driven in the Stage-3 "renderer consumes
structured content.json" sense -- there is still no generic section-body
renderer (see do-not-touch/source/renderer/README and
docs/architecture/RENDERER_INTEGRATION.md for why that's a separate,
larger piece of work). This only removes the *duplicate source files*;
the patches below are themselves still presentation-coupled HTML
fragments, not a content schema. Treat this as the safe, verified-first
step, not the finished content-separation model.
"""
from __future__ import annotations

import json
from pathlib import Path

from .paths import ROOT, PAGES, STATIC_PAGES, DB, OTHER

CANONICAL_PATH = PAGES / "category/content/one-person/master.html"
OVERRIDES_DIR = PAGES / "solution/overrides"

# The four page keys (from source/data/pages.json) that used to carry
# their own full copy of master.html and are now reconstituted from the
# canonical template + a patch file instead.
DUPLICATE_KEYS = (
    "private-office",
    "small-team-office",
    "large-team-office",
    "full-floor-office",
)


def _canonical_lines() -> list[str]:
    return CANONICAL_PATH.read_text(encoding="utf-8").splitlines(keepends=True)


def materialize(key: str) -> str:
    """Return the full master.html text for one of DUPLICATE_KEYS, exactly
    as it read before the duplicate file was removed."""
    if key not in DUPLICATE_KEYS:
        raise KeyError(f"mt_s_pages.materialize: {key!r} is not a known MT-S override key")
    canonical_lines = _canonical_lines()
    ops = json.loads((OVERRIDES_DIR / f"{key}.json").read_text(encoding="utf-8"))
    out: list[str] = []
    for op in ops:
        if op["op"] == "equal":
            out.extend(canonical_lines[op["i1"]:op["i2"]])
        else:
            out.extend(op["replacement"])
    return "".join(out)
