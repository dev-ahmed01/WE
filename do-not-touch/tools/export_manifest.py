#!/usr/bin/env python3
"""Export every page module's definition to modules.manifest.json.

This manifest is the contract the admin (Dashboard-WE) reads to drive its
forms: for each module it carries the admin add/edit form (ADMIN_FORM), the
database table + columns (DATABASE_TABLE) and the front-end section composition
(template()). Regenerate after changing any module's function/template:

    python3 do-not-touch/tools/export_manifest.py

Authoritative CMS contract; the Hostinger image generates it at build time.
"""
import glob
import importlib
import json
import os
import sys

# Find function/ relative to this script. In the repo it lives at
# do-not-touch/tools/export_manifest.py (two dirs up → repo root).
# In Docker it may be copied to /app/export_manifest.py alongside function/.
HERE = os.path.dirname(os.path.abspath(__file__))
_candidates = [
    os.path.join(os.path.dirname(os.path.dirname(HERE)), "function"),  # repo layout
    os.path.join(HERE, "function"),                                     # flat Docker layout
]
ROOT = next(p for p in _candidates if os.path.isdir(p))

# Support folders hold no page modules.
SKIP_DIRS = {"elements", "__pycache__"}


def _module_files():
    """Every <stem>_function.py anywhere under function/ (a folder may hold more
    than one module, e.g. properties/ holds property + property_archive)."""
    for path in sorted(glob.glob(os.path.join(ROOT, "**", "*_function.py"), recursive=True)):
        rel = os.path.relpath(path, ROOT)
        if any(part in SKIP_DIRS for part in rel.split(os.sep)):
            continue
        yield os.path.dirname(path), os.path.basename(path)[:-3]  # (dir, stem)


def build():
    modules = []
    for folder, stem in _module_files():
        sys.path.insert(0, folder)
        fn = importlib.import_module(stem)
        modules.append({
            "name": fn.MODULE,
            "label": fn.MODULE.replace("_", " ").title(),
            # Singleton = one page only (home, enquiries, archives); otherwise the
            # module has many pages. Drives the admin's Modules vs Other grouping.
            "singleton": bool(getattr(fn, "SINGLETON", False)),
            "table": fn.DATABASE_TABLE["name"],
            "columns": fn.DATABASE_TABLE["columns"],
            "admin_form": fn.ADMIN_FORM,
            "defaults": getattr(fn, "DEFAULTS", {}),
            "sections": fn.template(),
            "public_template": getattr(fn, "PUBLIC_TEMPLATE", None),
            "public_bindings": getattr(fn, "PUBLIC_BINDINGS", {}),
            "chrome_bindings": getattr(fn, "CHROME_BINDINGS", {}),
        })
    modules.sort(key=lambda m: m["name"])
    return {"version": 1, "source": "we/function", "modules": modules}


def main():
    manifest = build()
    out = os.path.join(ROOT, "modules.manifest.json")
    with open(out, "w") as f:
        json.dump(manifest, f, indent=2)
        f.write("\n")
    print("wrote %s with %d modules" % (out, len(manifest["modules"])))


if __name__ == "__main__":
    main()
