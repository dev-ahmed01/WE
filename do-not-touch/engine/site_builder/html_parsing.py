"""HTML parsing: splitting head/body, collecting <meta>, and extracting
inline <style>/<script> blocks into fingerprinted asset files.

Extracted from do-not-touch/source/site_builder/pipeline.py (Stage 2 pipeline refactor).
Logic is unchanged byte-for-byte; only location moved.
"""
import html, re

from .assets import asset

STYLE_RE = re.compile(r"<style([^>]*)>(.*?)</style>", re.S)
SCRIPT_RE = re.compile(r"<script([^>]*)>(.*?)</script>", re.S)
FONT_RE = re.compile(r"https://fonts\.googleapis\.com/css2\?[^\"')\s]+")


def split_head_body(text):
    m = re.search(r"<body[^>]*>", text)
    return text[:m.start()], m.group(0), text[m.end():].replace("</body>", "").replace("</html>", "").rstrip() + "\n"


def collect_meta(head):
    metas = {}
    for m in re.finditer(r"<meta\b([^>]*?)/?>", head):
        attrs = dict(re.findall(r'([\w:-]+)="([^"]*)"', m.group(1)))
        key = attrs.get("name") or attrs.get("property")
        if key and "content" in attrs:
            metas[key] = html.unescape(attrs["content"])
    return metas


def build_css(head, key):
    parts, font_url = [], None
    for m in STYLE_RE.finditer(head):
        css = m.group(2)
        sid = re.search(r'id="([^"]+)"', m.group(1))
        imp = re.search(r"@import\s+url\((['\"]?)(https://fonts\.googleapis\.com[^)'\"]+)\1\)\s*;?", css)
        if imp:
            font_url = html.unescape(imp.group(2))
            css = css.replace(imp.group(0), "")
        parts.append(f"/* ---- {sid.group(1) if sid else 'base'} ---- */\n{css.strip()}\n")
    css = "\n".join(parts)
    return css, font_url


def extract_scripts(body, key):
    """Replace every <script> in the body with deferred external references; returns new body."""
    pos, out, n = 0, [], 0
    pending = []        # consecutive inline scripts get merged into one file

    def flush():
        nonlocal n
        if pending:
            n += 1
            out.append(f'<script src="{asset("js", f"{key}-{n}", chr(10).join(pending))}" defer></script>')
            pending.clear()

    for m in SCRIPT_RE.finditer(body):
        between = body[pos:m.start()]
        attrs, code = m.group(1), m.group(2)
        if between.strip():
            flush()
        out.append(between if between.strip() else "")
        pos = m.end()
        if "src=" in attrs:
            raise SystemExit("unexpected external script in source")
        if "ld+json" in attrs:
            flush(); out.append(m.group(0)); continue
        vendor = re.match(r"\s*/\*!\s*\n\s*\*\s*(GSAP|ScrollTrigger)\s+([\d.]+)", code)
        if vendor:
            flush()
            out.append(f'<script src="{asset("js", f"vendor/{vendor.group(1).lower()}-{vendor.group(2)}", code)}" defer></script>')
            continue
        # The lead dialog must initialise even if an unrelated legacy
        # animation script throws. Give it an independent deferred asset.
        if any(marker in code for marker in ("/* we-independent-consultation */",
                                             "/* we-independent-property-drawer */",
                                             "/* we-independent-location-directory */")):
            flush()
            suffix = ("property-drawer" if "/* we-independent-property-drawer */" in code else
                      "location-directory" if "/* we-independent-location-directory */" in code else
                      "consultation")
            out.append(f'<script src="{asset("js", f"{key}-{suffix}", code.strip())}" defer></script>')
            continue
        pending.append(code.strip() + ";")
    flush()
    out.append(body[pos:])
    return "".join(out)
