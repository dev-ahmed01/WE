#!/usr/bin/env python3
"""Validate generated navigation assets without requiring them on legacy pages."""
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

required_routes = (
    "index.html",
    "workspaces/index.html",
    "managed-office/south-bangalore/index.html",
    "managed-office/one-person-office/index.html",
)
checked = 0
for html_file in root.rglob("index.html"):
    html = html_file.read_text(encoding="utf-8")
    found = {kind: pattern.search(html) for kind, pattern in patterns.items()}
    relative = html_file.relative_to(root).as_posix()
    # Legacy static documents (for example emlen-legal) have their own chrome.
    if not any(found.values()) and relative not in required_routes:
        continue
    for kind, match in found.items():
        if not match:
            raise SystemExit(f"Missing navigation {kind} reference in {html_file}")
        target = root / match.group(0).lstrip("/")
        if not target.is_file() or target.stat().st_size == 0:
            raise SystemExit(f"Broken navigation {kind} reference: {html_file} -> {target}")
    checked += 1

if checked < len(required_routes):
    raise SystemExit("Expected WE navigation routes are missing")
print(f"Navigation asset references verified across {checked} pages")
