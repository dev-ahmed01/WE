#!/usr/bin/env python3
"""Dependency tracking / impact report for the WE template registry.

Usage:
  python3 tools/template_impact.py                 -> full dependency graph + migration report
  python3 tools/template_impact.py --section SSHR   -> what breaks if this section changes
  python3 tools/template_impact.py --family MT-S    -> everything one template family depends on

Walks the static -> dynamic -> template -> page dependency chain using
master.spec.json as the single source of truth (per CONTRIBUTING.md: WE owns
the renderer, masters, section markup and versioned contracts). Does not
duplicate master.spec.json's data -- reads it directly, so this report
can never drift from the registry it reports on.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_spec():
    return json.loads((ROOT / "master.spec.json").read_text(encoding="utf-8"))


def section_consumers(spec, section_id):
    """Which template families use this section, and in what role."""
    consumers = []
    for fam in spec["template_families"]:
        role = None
        if section_id in fam.get("required_section_ids", []):
            role = "required"
        elif section_id in fam.get("optional_section_ids", []):
            role = "optional"
        if role:
            consumers.append({"family": fam["id"], "name": fam["name"], "role": role})
    return consumers


def family_dependencies(spec, family_id):
    fam = next((f for f in spec["template_families"] if f["id"] == family_id), None)
    if not fam:
        raise SystemExit(f"Unknown template family: {family_id}")
    sections = {s["id"]: s for s in spec["sections"]}
    return {
        "family": fam["id"],
        "name": fam["name"],
        "canonical_template_source": fam["canonical_template_source"],
        "approved_reference_page": fam.get("approved_reference_page"),
        "sections": [
            {
                "id": sid,
                "name": sections[sid]["name"] if sid in sections else "(unregistered)",
                "required": sid in fam.get("required_section_ids", []),
                "static_component_dependencies": fam.get("component_dependencies", []),
            }
            for sid in fam.get("ordered_section_ids", [])
        ],
        "component_dependencies": fam.get("component_dependencies", []),
        "asset_dependencies": fam.get("asset_dependencies", []),
        "behaviour_dependencies": fam.get("behaviour_dependencies", []),
        "routes_affected": [r["path"] for r in spec["routes"] if r.get("family") == family_id],
    }


def full_report(spec):
    families = [family_dependencies(spec, f["id"]) for f in spec["template_families"]]
    shared_sections = {}
    for s in spec["sections"]:
        consumers = section_consumers(spec, s["id"])
        if len(consumers) > 1:
            shared_sections[s["id"]] = {"name": s["name"], "used_by": consumers}
    return {
        "spec_version": spec["spec_version"],
        "source_revision": spec["source_revision"],
        "template_family_count": len(spec["template_families"]),
        "section_count": len(spec["sections"]),
        "route_count": len(spec["routes"]),
        "families": families,
        "shared_sections_across_families": shared_sections,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--section", help="Report which template families depend on this section ID")
    ap.add_argument("--family", help="Report full dependency chain for one template family")
    ap.add_argument("--json", action="store_true", help="Emit raw JSON instead of a human-readable summary")
    args = ap.parse_args()
    spec = load_spec()

    if args.section:
        consumers = section_consumers(spec, args.section)
        result = {"section": args.section, "used_by": consumers}
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            if not consumers:
                print(f"{args.section}: not referenced by any template family (check the ID)")
            else:
                print(f"{args.section} is used by {len(consumers)} template family(ies):")
                for c in consumers:
                    print(f"  - {c['family']} ({c['name']}), {c['role']}")
        return

    if args.family:
        result = family_dependencies(spec, args.family)
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print(f"{result['family']} ({result['name']})")
            print(f"  canonical source: {result['canonical_template_source']}")
            print(f"  approved reference page: {result['approved_reference_page']}")
            print(f"  sections ({len(result['sections'])}):")
            for s in result["sections"]:
                req = "required" if s["required"] else "optional"
                print(f"    - {s['id']} ({s['name']}) [{req}]")
            print(f"  component deps: {len(result['component_dependencies'])}")
            print(f"  asset deps: {len(result['asset_dependencies'])}")
            print(f"  routes affected: {len(result['routes_affected'])}")
        return

    result = full_report(spec)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"WE template registry impact report (spec {result['spec_version']}, {result['source_revision'][:10]})")
        print(f"  {result['template_family_count']} families, {result['section_count']} sections, {result['route_count']} routes")
        print(f"  shared sections used by more than one family: {len(result['shared_sections_across_families'])}")
        for sid, info in result["shared_sections_across_families"].items():
            families = ", ".join(c["family"] for c in info["used_by"])
            print(f"    - {sid} ({info['name']}): {families}")


if __name__ == "__main__":
    main()
