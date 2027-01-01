#!/usr/bin/env python3
"""Fail the public build if generated HTML references missing navigation assets."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "/out")
patterns = {
    "js": re.compile(r'/assets/js/site-navigation\.[0-9a-f]{10}\.js'),
    "css": re.compile(r'/assets/css/site-navigation\.[0-9a-f]{10}\.css'),
}
for kind in patterns:
    current = root / "assets" / kind / "current" / f"site-navigation.{kind}"
    if not current.is_file() or current.stat().st_size == 0:
        raise SystemExit(f"Missing current navigation alias: {current}")
pages = 0
for html_file in root.rglob("index.html"):
    html = html_file.read_text(encoding="utf-8")
    for kind, pattern in patterns.items():
        match = pattern.search(html)
        if not match:
            raise SystemExit(f"Missing navigation {kind} reference in {html_file}")
        target = root / match.group(0).lstrip("/")
        if not target.is_file() or target.stat().st_size == 0:
            raise SystemExit(f"Broken navigation {kind} reference: {html_file} -> {target}")
    pages += 1
if not pages:
    raise SystemExit("No generated HTML pages found")
print(f"Navigation asset references verified across {pages} generated pages")
