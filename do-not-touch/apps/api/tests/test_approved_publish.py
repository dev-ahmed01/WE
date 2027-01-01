"""Approved WE publisher regressions. No network or production database."""
from pathlib import Path
import pytest

from app import approved_publish as pub


APPROVED_HTML = """<!doctype html><html><head><title>Original</title>
<link rel="canonical" href="https://workspacebyemlen.co.uk/managed-office/one-person-office/">
<link rel="stylesheet" href="/assets/css/site.css">
<meta name="robots" content="noindex,nofollow"></head>
<body><main><section class="hero-section"><h1 id="heroTitle"><span class="red">One</span> Person Office</h1>
<a class="btn" href="/enquiry/">Request callback <svg><path d="M5 5"></path></svg></a></section>
<section id="faqs"><div class="faq-list"><article class="faq-item">
<button aria-expanded="false"><span>Question?</span><span class="faq-sign">+</span></button>
<div class="faq-answer">Original answer</div></article></div></section></main>
<footer id="footer-design">Do not alter footer design</footer>
<script src="/assets/js/site.js"></script></body></html>"""


@pytest.fixture
def approved(tmp_path, monkeypatch):
    root = tmp_path / "approved"
    live = tmp_path / "live"
    path = root / "managed-office/one-person-office/index.html"
    path.parent.mkdir(parents=True)
    path.write_text(APPROVED_HTML, encoding="utf-8")
    monkeypatch.setattr(pub, "ROOT", root)
    monkeypatch.setattr(pub, "LIVE", live)
    return root, live


SPEC = {"name": "solution", "public_template": "/managed-office/one-person-office/",
        "admin_form": [{"name": "hero_heading", "type": "text"},
                       {"name": "faqs", "type": "repeater"}],
        "public_bindings": {
            "hero_heading": {"selector": "#heroTitle"},
            "faqs": {"selector": "#faqs .faq-item"}}}


def test_existing_page_untouched_without_edits(approved):
    result = pub.render_approved(SPEC, "/managed-office/one-person-office/", {}, "One Person Office")
    assert "class=\"red\"" in result
    assert "site.js" in result and "/assets/css/site.css" in result
    assert "noindex" in result and "footer-design" in result


def test_approved_publish_preserves_design_and_applies_safe_text(approved):
    value = "<script>alert(1)</script> Great office"
    result = pub.render_approved(SPEC, "/managed-office/new-office/",
                                 {"hero_heading": value}, "New Office")
    assert "&lt;script&gt;" in result and "<script>alert(1)</script>" not in result
    assert "site.js" in result and "footer-design" in result
    assert "https://workspacebyemlen.co.uk/managed-office/new-office/" in result
    pub.publish_file("/managed-office/new-office/", result)
    assert (approved[1] / "managed-office/new-office/index.html").read_text() == result


def test_repeaters_stay_in_original_card_structure(approved):
    result = pub.render_approved(SPEC, "/managed-office/one-person-office/",
        {"faqs": [{"title":"Q1","description":"A1"},
                  {"title":"Q2","description":"A2"}]}, "Office")
    assert result.count('class="faq-item"') == 2
    assert "A2" in result and "Q2" in result and "footer-design" in result


def test_unsafe_url_and_unmapped_field_fail_closed(approved):
    with pytest.raises(pub.PublicationError):
        pub.public_route("solution", "x", "/../wrong/")
    with pytest.raises(pub.PublicationError):
        pub.render_approved(SPEC, "/managed-office/new-office/", {"unknown": "bad"}, "Office")
    with pytest.raises(pub.PublicationError):
        pub.render_approved(SPEC, "/managed-office/new-office/",
                            {"faqs":[{"title":"X","href":"javascript:alert(1)"}]}, "Office")


def test_extracted_defaults_roundtrip_without_visual_redesign(approved):
    values = pub.extract_defaults(SPEC, "/managed-office/one-person-office/")
    assert "One Person Office" in values["hero_heading"]
    result = pub.render_approved(SPEC, "/managed-office/one-person-office/", values, "Office")
    assert 'class="red"' in result
    assert "Original answer" in result


def test_atomic_publication_and_removal(approved):
    pub.publish_file("/", "<html>one</html>")
    pub.publish_file("/", "<html>two</html>")
    target = approved[1] / "index.html"
    assert target.read_text() == "<html>two</html>"
    pub.unpublish_file("/")
    assert not target.exists()
