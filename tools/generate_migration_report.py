#!/usr/bin/env python3
"""Generate docs/architecture/MIGRATION_REPORT.md: every page, its master
template, section dependencies, and real (not aspirational) migration
status. Driven by master.spec.json + do-not-touch/source/database/pages.json so it can't
silently drift from the registry it reports on. Re-run after any change
to either file.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Honest status per template family, reflecting what Stage 3 actually
# did -- not what the brief asked for. See docs/architecture/MIGRATION_MAP.md
# for the full rationale behind each status.
FAMILY_STATUS = {
    "MT-H": "Not migrated this stage (home page; single instance, not a Stage 3 target family)",
    "MT-S": "Duplicate source files removed. The 5 page instances (one-person, private-office, "
            "small-team-office, large-team-office, full-floor-office) no longer keep 5 separately-maintained "
            "master.html files: one-person/master.html remains the single canonical template, and the other "
            "4 are reconstituted at build time from that template plus a small per-page patch "
            "(do-not-touch/source/pages/solution/overrides/*.json, do-not-touch/source/other/site_builder/mt_s_pages.py). Verified byte-identical: "
            "the 4 patches were computed directly from the original duplicate files via difflib (never "
            "hand-transcribed), and a full site rebuild diffed byte-identical against the pre-change baseline "
            "before the duplicate files were deleted -- see docs/architecture/DUPLICATE_SECTIONS.md and "
            "MIGRATION_MAP.md for the verification trail. This removes the physical duplication; it is still "
            "not the Stage-3 content.json/generic-renderer model -- the patches are HTML fragments, not a "
            "content schema, and no content.json instance exists for this family yet.",
    "MT-C": "Registry + do-not-touch/source/category/ manifest only. Single page instance (south-bangalore); content-separation "
            "data model defined (contracts/content.schema.json) but no content.json instance extracted yet.",
    "MT-P": "Registry + do-not-touch/source/property/ manifest only. Single page instance (Jayanagar); same status as MT-C.",
    "MT-CT": "Not migrated this stage (city pages; not a Stage 3 target family)",
    "MT-CN": "Not migrated this stage (country pages; not a Stage 3 target family)",
    "MT-E": "Not migrated this stage (enquiry pages; not a Stage 3 target family)",
    "MT-L": "Not migrated this stage",
    "MT-DL": "Not migrated this stage",
    "MT-DS": "Not migrated this stage",
    "MT-DR": "Not migrated this stage",
}


def main():
    spec = json.loads((ROOT / "master.spec.json").read_text(encoding="utf-8"))
    pages = json.loads((ROOT / "do-not-touch/source/database/pages.json").read_text(encoding="utf-8"))
    sections = {s["id"]: s for s in spec["sections"]}
    fams = {f["id"]: f for f in spec["template_families"]}
    routes_by_path = {r["path"]: r for r in spec["routes"]}

    lines = [
        "# Migration report",
        "",
        f"Generated from `master.spec.json` (spec {spec['spec_version']}, "
        f"revision `{spec['source_revision'][:10]}`) and `do-not-touch/source/database/pages.json` "
        f"by `tools/generate_migration_report.py`. Re-run after any change to either "
        f"file -- do not hand-edit this report.",
        "",
        "## Every page, its master template, and section dependencies",
        "",
        "| Page key | Route | Master template | Sections (ordered) | Status |",
        "| --- | --- | --- | --- | --- |",
    ]
    for p in pages:
        route = routes_by_path.get(p["url"])
        fam_id = route["family"] if route else "(no route entry)"
        fam = fams.get(fam_id)
        sec_list = ", ".join(fam["ordered_section_ids"]) if fam else "—"
        status = FAMILY_STATUS.get(fam_id, "unknown")
        lines.append(f"| `{p['key']}` | `{p['url']}` | {fam_id} | {sec_list} | {status} |")

    lines += [
        "",
        "## Template family status (Stage 3)",
        "",
        "| Family | Name | Approved reference page | Status |",
        "| --- | --- | --- | --- |",
    ]
    for fid, fam in fams.items():
        lines.append(f"| {fid} | {fam['name']} | `{fam.get('approved_reference_page', '—')}` | {FAMILY_STATUS.get(fid, 'unknown')} |")

    lines += [
        "",
        "## What \"migrated\" means here",
        "",
        "A family is only marked as having a working renderer and content "
        "separation when both exist and were verified by a byte-identical "
        "rebuild. A `do-not-touch/source/<property|solution|category>/template.json` manifest existing is not "
        "migration -- it is a registry mirror (see `do-not-touch/source/templates-manifests.md`). "
        "No family in this report claims full migration; see "
        "`docs/architecture/MIGRATION_MAP.md` for exactly what was verified "
        "and what remains.",
    ]
    out = ROOT / "docs/architecture/MIGRATION_REPORT.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
