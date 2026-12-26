#!/usr/bin/env python3
"""Export every page module's definition to modules.manifest.json.

This manifest is the contract the admin (Dashboard-WE) reads to drive its
forms: for each module it carries the admin add/edit form (ADMIN_FORM), the
database table + columns (DATABASE_TABLE) and the front-end section composition
(template()). Regenerate after changing any module's function/template:

    python3 function/export_manifest.py

Reference artifact — not used by the site build.
"""
import importlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# folder -> function/template file stem
MODULES = {
    "all-locations": "all_locations", "all-solutions": "all_solutions",
    "category": "category", "city": "city", "country": "country",
    "enquiries": "enquiries", "error": "error", "home": "home",
    "legal": "legal", "properties": "properties", "solution": "solution",
}


def build():
    modules = []
    for folder, stem in MODULES.items():
        sys.path.insert(0, os.path.join(HERE, folder))
        fn = importlib.import_module(stem + "_function")
        modules.append({
            "name": fn.MODULE,
            "label": fn.MODULE.replace("_", " ").title(),
            "table": fn.DATABASE_TABLE["name"],
            "columns": fn.DATABASE_TABLE["columns"],
            "admin_form": fn.ADMIN_FORM,
            "sections": fn.template(),
        })
    modules.sort(key=lambda m: m["name"])
    return {"version": 1, "source": "we/function", "modules": modules}


def main():
    manifest = build()
    out = os.path.join(HERE, "modules.manifest.json")
    with open(out, "w") as f:
        json.dump(manifest, f, indent=2)
        f.write("\n")
    print("wrote %s with %d modules" % (out, len(manifest["modules"])))


if __name__ == "__main__":
    main()
