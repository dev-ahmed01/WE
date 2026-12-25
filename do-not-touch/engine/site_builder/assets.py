"""Asset processing: fingerprinted CSS/JS files and data-URI extraction to /assets.

Extracted from do-not-touch/source/site_builder/pipeline.py (Stage 2 pipeline refactor).
Logic is unchanged byte-for-byte; only location moved. `OUT` is still resolved
once at import time from EMLEN_OUT, exactly as before.
"""
import base64, hashlib, html, os, re
from pathlib import Path

from .paths import ROOT, SRC
from .config import BRAND_RED

OUT = Path(os.environ.get("EMLEN_OUT", ROOT / "_build"))


def rep(text, old, new, count=1, label=""):
    n = text.count(old)
    if n != count:
        raise SystemExit(f"PATCH FAILED ({label or old[:60]!r}): expected {count} match(es), found {n}")
    return text.replace(old, new)


def sha(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()[:10]


def slug(s):
    s = re.sub(r"[^a-z0-9]+", "-", html.unescape(s).lower()).strip("-")
    return s[:48] or "image"


def write(path, data):
    path = OUT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, str):
        data = data.encode("utf-8")
    path.write_bytes(data)


# ----------------------------------------------------------------------------------------------- assets
IMG_NAMES = {}   # hash -> public path
EXT = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp", "image/gif": "gif",
       "image/svg+xml": "svg", "application/pdf": "pdf"}
DATA_RE = re.compile(r"data:([a-z]+/[a-z0-9.+-]+);base64,([A-Za-z0-9+/=]{300,})")


def label_for(text, m):
    """Best human label for a data URI from its surrounding markup (alt text / JS tuple label)."""
    before = text[max(0, m.start() - 400):m.start()]
    after = text[m.end():m.end() + 400]
    tag = re.search(r"<img[^>]*$", before)
    if tag:
        a = re.search(r'alt="([^"]+)"', before[tag.start():] + after.split(">")[0])
        if a:
            return a.group(1)
    j = re.match(r"['\"],\s*['\"]([^'\"]{3,40})['\"]", after)
    if j:
        return j.group(1)
    n = re.search(r"name:\s*'([^']+)',\s*img:\s*['\"]$", before)
    if n:
        return n.group(1)
    if "application/pdf" in m.group(1):
        return "office-decision-checklist"
    return ""


def extract_data_uris(text):
    def sub(m):
        mime, b64 = m.group(1), m.group(2)
        raw = base64.b64decode(b64)
        h = sha(raw)
        if h not in IMG_NAMES:
            ext = EXT.get(mime, "bin")
            folder = "files" if ext == "pdf" else "img"
            name = f"{slug(label_for(text, m)) if label_for(text, m) else 'img'}-{h[:8]}.{ext}"
            IMG_NAMES[h] = f"/assets/{folder}/{name}"
            write(IMG_NAMES[h].lstrip("/"), raw)
        return IMG_NAMES[h]
    return DATA_RE.sub(sub, text)


def normalize_brand_red(text):
    """Normalize legacy brand aliases, retaining original alpha values."""
    text = re.sub(r'(#|%23)(?:df2024|ed2024)\b', lambda m: m.group(1) + BRAND_RED[1:], text, flags=re.I)
    return re.sub(r'\b223\s*,\s*32\s*,\s*36\b', '237,32,36', text)


def asset(kind, stem, content):
    """Write a fingerprinted css/js asset, return its public path."""
    content = normalize_brand_red(content)
    name = f"{stem}.{sha(content)}.{kind}"
    folder = "css" if kind == "css" else "js"
    path = f"/assets/{folder}/{name}"
    write(path.lstrip("/"), content)
    if kind in ("js", "css"):
        # CMS-rendered master pages need stable names across future WE builds.
        # Never use immutable caching for these aliases (see nginx.conf).
        write(f"assets/{folder}/current/{stem}.{kind}", content)
    return path
