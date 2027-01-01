#!/usr/bin/env python3
"""Validate the Stage 1 registry with the Python standard library."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = json.loads((ROOT / "do-not-touch/master.spec.json").read_text(encoding="utf-8"))
schema = json.loads((ROOT / "do-not-touch/contracts/master.spec.schema.json").read_text(encoding="utf-8"))
contract = json.loads((ROOT / "do-not-touch/contracts/content.schema.json").read_text(encoding="utf-8"))
assert schema["$schema"].endswith("2020-12/schema") and "$defs" in contract
assert spec["noindex_required"] is True
assert re.fullmatch(r"[a-f0-9]{40}", spec["source_revision"])
templates = {t["id"]: t for t in spec["template_families"]}
sections = {s["id"]: s for s in spec["sections"]}
routes = {r["path"]: r for r in spec["routes"]}
assert len(templates) == len(spec["template_families"]) and len(templates) >= 11
assert len(sections) == len(spec["sections"])
assert len(routes) == len(spec["routes"])
for ident, section in sections.items():
    assert re.fullmatch(r"[A-Z]{4}", ident), ident
    assert section["styling_owner"] == "WE", ident
    assert section["template_dependencies"], ident
for ident, template in templates.items():
    assert re.fullmatch(r"MT-[A-Z]+", ident), ident
    order = template["ordered_section_ids"]
    assert len(set(order)) == len(order) and set(order) <= sections.keys(), ident
    assert set(template["required_section_ids"]) | set(template["optional_section_ids"]) == set(order), ident
    assert not set(template["required_section_ids"]) & set(template["optional_section_ids"]), ident
    assert template["approved_reference_page"] in routes, ident
    for sid in order:
        assert ident in sections[sid]["template_dependencies"], (ident, sid)
    for path in [template["canonical_template_source"], template["build_entrypoint"], template["default_content_ref"], *template["component_dependencies"], *template["asset_dependencies"], *template["behaviour_dependencies"]]:
        assert (ROOT / path).exists(), (ident, path)
for section in sections.values():
    assert (ROOT / section["source"]).exists(), section["id"]
    for path in section["behaviour_dependencies"]:
        assert (ROOT / path).exists(), path
for route in routes.values():
    assert route["family"] in templates and route["path"].startswith("/"), route
    assert (ROOT / route["source"]).exists(), route
print(f"Validated {len(templates)} templates, {len(sections)} sections, {len(routes)} routes")
