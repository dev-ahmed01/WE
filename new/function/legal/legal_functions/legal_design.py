"""Legal page element catalogue (public/legal/<page>/index.html).

Legal pages are long-form documents: a title, an optional 'last updated' line and
a body of section headings, paragraphs and lists, inside a readable measure.
Design function per element. Reference only — not imported by the build.
Nav/footer shared; see new/functions/home/home_design.py.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from _design_system import COLORS  # noqa: E402

def legal_page_title_01_Ink():
    return {"element": "Legal document title — e.g. 'Meeting & Conference Room Policy'",
            "selector": ".legal h1",
            "html": '<h1>Meeting &amp; Conference Room Policy</h1>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700}}

def legal_page_updated_01_Muted():
    return {"element": "Last-updated line", "selector": ".legal .legal-updated",
            "html": '<p class="legal-updated">Last updated: …</p>',
            "color": {"fg": COLORS["muted"]}, "type": {"family": "Poppins", "weight": 400, "size": "13px"}}

def legal_page_section_heading_01_Ink():
    return {"element": "Legal section heading (h2)", "selector": ".legal h2",
            "html": '<h2>Section heading</h2>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 600}}

def legal_page_subheading_01_Ink():
    return {"element": "Legal subheading (h3)", "selector": ".legal h3",
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Poppins", "weight": 600}}

def legal_page_paragraph_01_Body():
    return {"element": "Legal body paragraph", "selector": ".legal p",
            "html": '<p>Body copy…</p>',
            "color": {"fg": COLORS["muted"]}, "type": {"family": "Poppins", "weight": 400, "line": "1.7"},
            "note": "Constrained to a comfortable reading measure (~70ch)."}

def legal_page_list_item_01_Default():
    return {"element": "Legal list item", "selector": ".legal li",
            "html": '<ul><li>Clause…</li></ul>', "color": {"fg": COLORS["muted"], "marker": COLORS["red"]}}

def legal_page_link_01_Red():
    return {"element": "Inline legal link", "selector": ".legal a",
            "html": '<a href="/enquiry/">contact us</a>',
            "color": {"fg": COLORS["red"]}, "states": ["legal_page_link_02_HoverUnderline"]}

def legal_page_link_02_HoverUnderline():
    return {"element": "Inline link — hover state", "state_of": "legal_page_link_01_Red",
            "trigger": ":hover", "motion": "underline grows", "color": {"fg": COLORS["red"]}}
