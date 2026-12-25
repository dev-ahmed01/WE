"""Country page element catalogue (public/locations/<country>/index.html, e.g. India).

Country pages reuse the city split hero + category grid and add a benefits section.
The split hero, collage photos and category cards are identical in design to the
city page (see new/functions/city/city_design.py); this file catalogues the
country-specific heading and the extra benefits section.
Reference only — not imported by the build. Nav/footer shared; see home_design.py.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from _design_system import COLORS  # noqa: E402

# ===========================================================================
# SPLIT LANDING HERO  (country wording)
# ===========================================================================

def country_page_hero_heading_01_Ink():
    return {"element": "Country hero heading — 'Flexible workspaces in India.'",
            "selector": ".we-landing-hero h1",
            "html": '<h1>Flexible workspaces in India.</h1>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700},
            "note": "Same split hero design as the city page (left 60% text, right collage)."}

def country_page_hero_cta_01_Red():
    return {"element": "Country hero CTA", "selector": ".we-landing-hero a.btn-red",
            "html": '<a class="btn btn-red" href="#cities">Explore cities</a>',
            "color": {"bg": COLORS["red"], "fg": COLORS["white"]}, "box": {"height": "50px", "radius": "13px"},
            "states": ["country_page_hero_cta_02_HoverOnRed"]}

def country_page_hero_cta_02_HoverOnRed():
    return {"element": "Country hero CTA — hover state", "state_of": "country_page_hero_cta_01_Red",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]}}

# Category cards + collage are shared with the city page design:
#   city_page_category_card_01_ManagedOffice .. _04_VirtualOffice
#   city_page_hero_collage_01_ImageTop .. _03_ImageBottom

# ===========================================================================
# BENEFITS SECTION  (section.benefits-section — country-only)
# ===========================================================================

def country_page_benefits_heading_01_Ink():
    return {"element": "Benefits section heading", "selector": ".benefits-section h2",
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700}}

def country_page_benefits_card_01_Default():
    return {"element": "Country benefit card", "selector": ".benefits-section .benefit-card",
            "html": '<article class="benefit-card"><h3>Heading</h3><p>Copy</p></article>',
            "color": {"bg": COLORS["white"], "border": COLORS["line"], "accent": COLORS["red"]},
            "box": {"radius": "16px"}, "states": ["country_page_benefits_card_02_HoverLift"]}

def country_page_benefits_card_02_HoverLift():
    return {"element": "Country benefit card — hover lift", "state_of": "country_page_benefits_card_01_Default",
            "trigger": ":hover", "motion": "translateY(-4px); shadow deepens"}

# ===========================================================================
# CITY SECTION / BROCHURE / TESTIMONIALS
# ===========================================================================

def country_page_city_card_01_Default():
    return {"element": "City card within country page (links to a city)",
            "selector": ".we-city-section .lc-card",
            "color": {"bg": COLORS["white"], "border": COLORS["line"]}, "box": {"radius": "16px"},
            "states": ["country_page_city_card_02_HoverLift"]}

def country_page_city_card_02_HoverLift():
    return {"element": "City card — hover lift", "state_of": "country_page_city_card_01_Default",
            "trigger": ":hover", "motion": "translateY(-4px); shadow deepens"}

def country_page_brochure_button_01_Red():
    return {"element": "Brochure download button", "selector": ".we-brochure-section a.btn-red",
            "html": '<a class="btn btn-red" href="#">Download brochure</a>',
            "color": {"bg": COLORS["red"], "fg": COLORS["white"]}, "box": {"height": "50px", "radius": "13px"},
            "states": ["country_page_brochure_button_02_HoverOnRed"]}

def country_page_brochure_button_02_HoverOnRed():
    return {"element": "Brochure button — hover state", "state_of": "country_page_brochure_button_01_Red",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]}}
