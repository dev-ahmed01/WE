"""All-solutions (solutions landing) element catalogue (public/solutions/index.html).

The solutions landing lists every workspace category as a catalogue card. A
design function per element; each returns a design record (markup + spec).
Reference only — not imported by the build.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from _design_system import COLORS, TYPE, button_record  # noqa: E402

# ===========================================================================
# NAV  (header.nav) — shared lockup
# ===========================================================================

def all_solutions_page_nav_logo_01_Default():
    return {
        "element": "Brand logo — Workspace by Emlen",
        "selector": "a.brand > img",
        "html": '<a class="brand" href="/" aria-label="Workspace by Emlen home">'
                '<img src="/assets/img/workspace-by-emlen-d50fe795.png" alt="Workspace by Emlen"></a>',
        "image": "/assets/img/workspace-by-emlen-d50fe795.png",
        "note": "Same wordmark as every page; links home.",
    }

def all_solutions_page_nav_button_01_Red():
    r = button_record("Talk to our team", "btn-red")
    r["states"] = ["all_solutions_page_nav_button_02_HoverOnRed"]
    return r

def all_solutions_page_nav_button_02_HoverOnRed():
    return {"element": "Nav CTA — hover state", "state_of": "nav button",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]},
            "note": "Lifts with the red CTA shadow."}

# ===========================================================================
# HERO  (section.solutions-hero)
# ===========================================================================

def all_solutions_page_hero_heading_01_Ink():
    return {"element": "Hero heading — \"Workspace solutions.\"",
            "selector": "section.solutions-hero h1",
            "html": "<h1>Workspace solutions.</h1>",
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700}}

def all_solutions_page_hero_subcopy_01_Muted():
    return {"element": "Hero sub-copy", "selector": "section.solutions-hero p.lede",
            "html": "<p class=\"lede\">Every way to work with Workspace by Emlen — "
                    "pick the space that fits your team.</p>",
            "color": {"fg": COLORS["muted"]}, "type": {"family": "Poppins", "weight": 400}}

# ===========================================================================
# CATALOGUE  (section.catalogue-category — one card per category)
# ===========================================================================

def _cat_card(idx, label, href, blurb):
    return {"element": f"Catalogue card — {label}",
            "selector": "section.catalogue-category > a.cat-card",
            "html": f'<a class="cat-card" href="{href}"><h2>{label}</h2>'
                    f'<p>{blurb}</p><span class="go">Explore</span></a>',
            "color": {"fg": COLORS["ink"], "accent": COLORS["red"]},
            "type": {"family": "Bricolage Grotesque", "weight": 600},
            "note": "Hover lifts the card and turns the Explore chevron red.",
            "states": ["all_solutions_page_card_99_HoverOnCard"]}

def all_solutions_page_card_01_OfficeSpaces():
    return _cat_card(1, "Office spaces", "/workspaces/", "Private, lockable offices for teams of any size.")

def all_solutions_page_card_02_Coworking():
    return _cat_card(2, "Coworking", "/coworking/", "Hot desks, dedicated desks and day passes.")

def all_solutions_page_card_03_FlexibleOffices():
    return _cat_card(3, "Flexible offices", "/workspaces/", "Short, scalable terms that flex with headcount.")

def all_solutions_page_card_04_VirtualOffices():
    return _cat_card(4, "Virtual offices", "/virtual-office/", "A prestige business address without the desk.")

def all_solutions_page_card_05_MeetingRooms():
    return _cat_card(5, "Meeting rooms & events", "/meeting-rooms/", "By-the-hour rooms and event space.")

def all_solutions_page_card_06_Managed():
    return _cat_card(6, "Managed & enterprise offices", "/managed-office/", "Fully managed floors and GCC setups.")

def all_solutions_page_card_99_HoverOnCard():
    return {"element": "Catalogue card — hover state", "state_of": "catalogue card",
            "trigger": ":hover, :focus-within",
            "box": {"transform": "translateY(-4px)", "shadow": "0 18px 40px rgba(22,22,22,.10)"},
            "color": {"accent": COLORS["red"]}}

# ===========================================================================
# CTA PANEL  (section.needs-cta — "Tell us what your team needs")
# ===========================================================================

def all_solutions_page_cta_heading_01_Ink():
    return {"element": "CTA heading", "selector": "section.needs-cta h2",
            "html": "<h2>Tell us what your team needs</h2>", "color": {"fg": COLORS["ink"]}}

def all_solutions_page_cta_button_01_Red():
    r = button_record("Start an enquiry", "btn-red")
    r["selector"] = "section.needs-cta a.btn-red"
    r["states"] = ["all_solutions_page_cta_button_02_HoverOnRed"]
    return r

def all_solutions_page_cta_button_02_HoverOnRed():
    return {"element": "CTA button — hover state", "state_of": "CTA button",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]}}

# ===========================================================================
# FOOTER  (section.we-footer-panel) — shared
# ===========================================================================

def all_solutions_page_footer_panel_01_Ink():
    return {"element": "Footer panel", "selector": "section.we-footer-panel",
            "html": '<section class="we-footer-panel">… shared footer (see home_design) …</section>',
            "color": {"bg": COLORS["ink"], "fg": COLORS["white"]},
            "note": "Identical footer panel to every page; defined in full on the home catalogue."}
