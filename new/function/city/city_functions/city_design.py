"""City page element catalogue (public/locations/<city>/index.html, e.g. Bangalore).

City pages lead with the split landing hero (left 60% text, right three overlapping
workspace photos) and a "Find your kind of workspace" category grid, then the city
section, a brochure block and testimonials. Design function per element.
Reference only — not imported by the build. Nav/footer shared; see home_design.py.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from _design_system import COLORS  # noqa: E402

# ===========================================================================
# SPLIT LANDING HERO  (section.we-landing-hero)
# ===========================================================================

def city_page_hero_heading_01_Ink():
    return {"element": "City hero heading — 'Workspaces in Bangalore.'",
            "selector": ".we-landing-hero h1",
            "html": '<h1>Workspaces in Bangalore.</h1>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700},
            "note": "Left column ~60% width."}

def city_page_hero_intro_01_Muted():
    return {"element": "City hero intro paragraph", "selector": ".we-landing-hero .section-intro",
            "color": {"fg": COLORS["muted"]}, "type": {"family": "Poppins", "weight": 400}}

def city_page_hero_cta_01_Red():
    return {"element": "City hero CTA — explore locations", "selector": ".we-landing-hero a.btn-red",
            "html": '<a class="btn btn-red" href="#city-locations">Explore locations</a>',
            "color": {"bg": COLORS["red"], "fg": COLORS["white"]}, "box": {"height": "50px", "radius": "13px"},
            "states": ["city_page_hero_cta_02_HoverOnRed"]}

def city_page_hero_cta_02_HoverOnRed():
    return {"element": "City hero CTA — hover state", "state_of": "city_page_hero_cta_01_Red",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]}}

def city_page_hero_collage_01_ImageTop():
    return {"element": "Hero collage photo 1 (top-right, overlapping)",
            "selector": ".we-hero-collage .we-hero-collage-img:nth-child(1) img",
            "html": '<figure class="we-hero-collage-img"><img alt="" decoding="async" loading="lazy" '
                    'src="/assets/img/welcome-area-712a74c1.webp"></figure>',
            "box": {"radius": "16px", "shadow": "layered card shadow"},
            "note": "Three generic workspace photos, absolutely positioned, overlapping; no labels."}

def city_page_hero_collage_02_ImageMid():
    return {"element": "Hero collage photo 2 (mid, overlapping)",
            "selector": ".we-hero-collage .we-hero-collage-img:nth-child(2) img",
            "html": '<figure class="we-hero-collage-img"><img alt="" loading="lazy" '
                    'src="/assets/img/workstations-2d09a12b.jpg"></figure>', "box": {"radius": "16px"}}

def city_page_hero_collage_03_ImageBottom():
    return {"element": "Hero collage photo 3 (bottom, overlapping)",
            "selector": ".we-hero-collage .we-hero-collage-img:nth-child(3) img",
            "html": '<figure class="we-hero-collage-img"><img alt="" loading="lazy" '
                    'src="/assets/img/private-meeting-room-ca25c712.webp"></figure>', "box": {"radius": "16px"}}

# ===========================================================================
# CATEGORY GRID  ("Find your kind of workspace" — 4 office-tiles)
# ===========================================================================

def _office_tile(label):
    return {"element": "Workspace category card — %r" % label,
            "selector": ".office-tile",
            "html": '<a class="office-tile" href="/%s/"><h3>%s</h3><p>Explore</p></a>'
                    % (label.lower().replace(" ", "-"), label),
            "color": {"bg": COLORS["white"], "border": COLORS["line"]}, "box": {"radius": "16px"},
            "states": ["city_page_category_card_05_HoverLift"]}

def city_page_category_card_01_ManagedOffice(): return _office_tile("Managed Office")
def city_page_category_card_02_Coworking():      return _office_tile("Coworking")
def city_page_category_card_03_MeetingRoom():    return _office_tile("Meeting Room")
def city_page_category_card_04_VirtualOffice():  return _office_tile("Virtual Office")

def city_page_category_card_05_HoverLift():
    return {"element": "Category card — hover lift", "state_of": "city category card",
            "trigger": ":hover", "motion": "translateY(-4px); shadow deepens; red accent"}

# ===========================================================================
# CITY SECTION / BROCHURE / TESTIMONIALS
# ===========================================================================

def city_page_location_card_01_Default():
    return {"element": "City location card (e.g. Jayanagar)", "selector": ".we-city-section .lc-card",
            "color": {"bg": COLORS["white"], "border": COLORS["line"]}, "box": {"radius": "16px"},
            "states": ["city_page_location_card_02_HoverLift"]}

def city_page_location_card_02_HoverLift():
    return {"element": "City location card — hover lift", "state_of": "city_page_location_card_01_Default",
            "trigger": ":hover", "motion": "translateY(-4px); shadow deepens"}

def city_page_brochure_button_01_Red():
    return {"element": "Brochure download button (we-brochure-section)",
            "selector": ".we-brochure-section a.btn-red",
            "html": '<a class="btn btn-red" href="#">Download brochure</a>',
            "color": {"bg": COLORS["red"], "fg": COLORS["white"]}, "box": {"height": "50px", "radius": "13px"},
            "states": ["city_page_brochure_button_02_HoverOnRed"]}

def city_page_brochure_button_02_HoverOnRed():
    return {"element": "Brochure button — hover state", "state_of": "city_page_brochure_button_01_Red",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]}}

def city_page_testimonial_card_01_Default():
    return {"element": "Testimonial card (section.tm)", "selector": "section.tm blockquote",
            "color": {"fg": COLORS["ink"]}, "box": {"radius": "16px"}}
