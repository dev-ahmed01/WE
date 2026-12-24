"""List every catalogued element across all pages.

Run:  python3 new/functions/catalogue.py
Reference only — imports nothing from the build engine and is not imported by it.
"""
import importlib, inspect, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PAGES = ["home", "location", "category", "solution", "enquiry",
         "city", "country", "property", "legal", "error"]


def iter_elements():
    for page in PAGES:
        mod = importlib.import_module("%s.%s_design" % (page, page))
        for name, fn in sorted(inspect.getmembers(mod, inspect.isfunction)):
            if name.startswith(page + "_page_"):
                yield page, name, fn


if __name__ == "__main__":
    total = 0
    current = None
    for page, name, fn in iter_elements():
        if page != current:
            current = page
            print("\n== %s ==" % page)
        rec = fn()
        print("  %-48s %s" % (name, rec.get("element", "")))
        total += 1
    print("\n%d catalogued elements across %d pages." % (total, len(PAGES)))
