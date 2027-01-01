"""Cross-container black-box test: clean DB -> admin -> live site -> rollback.

Uses only localhost ports and test credentials. No production domain involved.
"""
import json
import re
import os
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ADMIN = os.environ.get("ADMIN_BASE", "http://127.0.0.1:8081")
PUBLIC = os.environ.get("PUBLIC_BASE", "http://127.0.0.1:8080")
TOKEN = ""


def call(base, path, method="GET", data=None, auth=False, text=False):
    payload = json.dumps(data).encode() if data is not None else None
    headers = {"Content-Type": "application/json"} if data is not None else {}
    if auth:
        headers["Authorization"] = "Bearer " + TOKEN
    request = Request(base + path, data=payload, headers=headers, method=method)
    try:
        with urlopen(request, timeout=12) as response:
            body = response.read().decode("utf-8")
            return body if text else json.loads(body)
    except HTTPError as exc:
        raise AssertionError("%s %s failed (%s): %s" % (
            method, path, exc.code, exc.read().decode("utf-8", "replace")[:1000])) from exc


def wait_ready():
    for _ in range(50):
        try:
            ready = call(ADMIN, "/api/health/ready")
            homepage = call(PUBLIC, "/", text=True)
            if ready.get("status") == "ready" and "<html" in homepage.lower():
                return
        except (URLError, AssertionError, ValueError):
            time.sleep(3)
    raise AssertionError("KVM stack did not become ready")


def check_admin_assets():
    """Make sure the admin page loads executable JS/CSS, not public HTML."""
    html = call(ADMIN, '/', text=True)
    assert 'Workspace by Emlen' in html and 'id="root"' in html
    paths = re.findall(r'(?:src|href)="(/admin-assets/[^"]+)"', html)
    scripts = [p for p in paths if p.endswith('.js')]
    styles = [p for p in paths if p.endswith('.css')]
    assert scripts and styles, 'Missing local admin JS/CSS assets'
    for path in paths:
        with urlopen(ADMIN + path, timeout=12) as response:
            payload = response.read()
            content_type = response.headers.get('Content-Type', '').lower()
        assert payload and not payload.lstrip().lower().startswith(b'<!doctype html'), (
            'SPA HTML returned instead of admin bundle: ' + path)
        expected_type = 'javascript' if path.endswith('.js') else 'css'
        assert expected_type in content_type, (path, content_type)
    print('PASS: admin login HTML and Vite JS/CSS bundles are reachable')

def main():
    global TOKEN
    wait_ready()
    check_admin_assets()
    login = call(ADMIN, "/api/auth/login", "POST", {
        "identifier": os.environ["ADMIN_EMAIL"],
        "password": os.environ["ADMIN_PASSWORD"],
    })
    TOKEN = login["access_token"]
    modules = call(ADMIN, "/api/modules", auth=True)
    assert {"home", "enquiry", "solution", "properties", "city", "country"} <= {
        m["name"] for m in modules}
    home = call(ADMIN, "/api/modules/home/pages", auth=True)
    assert len(home) == 1, home
    page = home[0]
    assert page["public_path"] == "/" and page["active_publication_id"], page
    original = call(PUBLIC, "/", text=True)
    assert "home-solutions-title" in original and "/assets/" in original
    old_values = dict(page["values"])
    old_heading = old_values.get("hero_heading", "")
    assert old_heading, "Home hero must be initially populated from approved HTML"
    changed_heading = "Workspace by Emlen CI Publish Test"
    new_values = dict(old_values, hero_heading=changed_heading)
    call(ADMIN, "/api/modules/home/pages/%s" % page["id"], "PATCH", {
        "title": page["title"], "public_path": "/", "values": new_values,
    }, auth=True)
    assert changed_heading not in call(PUBLIC, "/", text=True), "Draft leaked into live site"
    draft = call(ADMIN, "/api/modules/home/pages/%s/preview" % page["id"],
                 auth=True, text=True)
    assert changed_heading in draft and "home-solutions-title" in draft, "Approved template preview missing"
    pub = call(ADMIN, "/api/modules/home/pages/%s/publish" % page["id"],
               "POST", auth=True)
    assert pub["publication"]["version"] == 2, pub
    live = call(PUBLIC, "/", text=True)
    assert changed_heading in live and "/assets/" in live and "home-solutions-title" in live, "Published page lost its approved WE design"
    rollback = call(ADMIN, "/api/modules/home/pages/%s/rollback/1" % page["id"],
                    "POST", auth=True)
    assert rollback["publication"]["version"] == 1
    restored = call(PUBLIC, "/", text=True)
    assert restored == original, "Rollback did not restore the exact original published HTML"

    # New dynamic page: use a compiled, approved solution master at a new URL.
    new = call(ADMIN, "/api/modules/solution/pages", "POST", {
        "title": "CI New Office", "public_path": "/managed-office/ci-new-office/",
        "values": {"hero_heading": "CI New Office Published"},
    }, auth=True)
    assert new["status"] == "draft"
    call(ADMIN, "/api/modules/solution/pages/%s/publish" % new["id"],
         "POST", auth=True)
    new_html = call(PUBLIC, "/managed-office/ci-new-office/", text=True)
    assert "CI New Office Published" in new_html and "heroTitle" in new_html

    lead = call(PUBLIC, "/api/leads", "POST", {
        "name": "CI Test", "email": "test@example.test", "phone": "9999999999",
        "form_key": "ci-smoke", "source_path": "/enquiry/",
        "message": "Automated test only",
    })
    assert lead is not None
    records = call(ADMIN, "/api/leads", auth=True)
    assert records.get("total", 0) >= 1
    print("PASS: WE clean DB, compiled site, admin login, draft isolation, preview,",
          "approved publish, rollback, new route and PostgreSQL lead delivery")


if __name__ == "__main__":
    main()
