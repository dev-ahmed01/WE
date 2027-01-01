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
    # Home and Enquiry are static public pages, not CMS modules anymore.
    assert {"category", "solution", "properties", "city", "country", "legal"} <= {
        m["name"] for m in modules}
    homepage = call(PUBLIC, "/", text=True)
    assert "home-solutions-title" in homepage and "/assets/" in homepage

    # Exercise a real dynamic solution through preview, versioned publication
    # and rollback while leaving the static homepage untouched.
    route = "/solutions/managed-office/ci-new-office/"
    new = call(ADMIN, "/api/modules/solution/pages", "POST", {
        "title": "CI New Office", "public_path": route,
        "values": {"hero_heading": "CI New Office Published"},
    }, auth=True)
    assert new["status"] == "draft"
    page_id = new["id"]
    preview = call(ADMIN, "/api/modules/solution/pages/%s/preview" % page_id,
                   auth=True, text=True)
    assert "CI New Office Published" in preview and "heroTitle" in preview
    first = call(ADMIN, "/api/modules/solution/pages/%s/publish" % page_id,
                 "POST", auth=True)
    assert first["publication"]["version"] == 1
    first_html = call(PUBLIC, route, text=True)
    assert "CI New Office Published" in first_html and "heroTitle" in first_html

    call(ADMIN, "/api/modules/solution/pages/%s" % page_id, "PATCH", {
        "title": "CI New Office", "public_path": route,
        "values": {"hero_heading": "CI New Office Updated"},
    }, auth=True)
    assert "CI New Office Updated" not in call(PUBLIC, route, text=True), "Draft leaked"
    second = call(ADMIN, "/api/modules/solution/pages/%s/publish" % page_id,
                  "POST", auth=True)
    assert second["publication"]["version"] == 2
    assert "CI New Office Updated" in call(PUBLIC, route, text=True)
    rollback = call(ADMIN, "/api/modules/solution/pages/%s/rollback/1" % page_id,
                    "POST", auth=True)
    assert rollback["publication"]["version"] == 1
    assert call(PUBLIC, route, text=True) == first_html, "Rollback changed published HTML"
    assert call(PUBLIC, "/", text=True) == homepage, "CMS publication changed static homepage"

    lead = call(PUBLIC, "/api/leads", "POST", {
        "name": "CI Test", "email": "test@example.test", "phone": "9999999999",
        "form_key": "ci-smoke", "source_path": "/enquiry/",
        "message": "Automated test only",
    })
    assert lead is not None
    records = call(ADMIN, "/api/leads", auth=True)
    assert records.get("total", 0) >= 1
    print("PASS: WE clean DB, static homepage, admin login, draft isolation, preview,",
          "approved publish, rollback, new route and PostgreSQL lead delivery")


if __name__ == "__main__":
    main()
