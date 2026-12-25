"""Location page element catalogue (public/locations/index.html).

Design function per element. Reference only — not imported by the build.
Nav and footer are shared with the home page; see new/functions/home/home_design.py
(home_page_nav_* and home_page_footer_*).
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from _design_system import COLORS, button_record  # noqa: E402

# ===========================================================================
# HERO
# ===========================================================================

def location_page_hero_heading_01_Ink():
    return {"element": "Page heading — 'Find a workspace near you.'",
            "selector": "section .lc h1",
            "html": '<h1>Find a workspace near you.</h1>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700}}

def location_page_hero_intro_01_Muted():
    return {"element": "Page intro paragraph", "color": {"fg": COLORS["muted"]},
            "type": {"family": "Poppins", "weight": 400}}

# ===========================================================================
# LOCATION CARDS  (one per WE code — WE 1001..WE 1004)
# ===========================================================================

def _location_card(code):
    return {"element": "Location card — %s" % code,
            "selector": ".we-location-country .lc-card",
            "html": '<article class="lc-card"><h2>%s</h2>'
                    '<p class="lc-address">Address line…</p>'
                    '<a class="btn btn-line" href="/enquiry/">View location</a></article>' % code,
            "color": {"bg": COLORS["white"], "border": COLORS["line"]},
            "box": {"radius": "16px", "shadow": "resting card shadow"},
            "states": ["location_page_card_05_HoverLift"]}

def location_page_card_01_WE1001(): return _location_card("WE 1001")
def location_page_card_02_WE1002(): return _location_card("WE 1002")
def location_page_card_03_WE1003(): return _location_card("WE 1003")
def location_page_card_04_WE1004(): return _location_card("WE 1004")

def location_page_card_05_HoverLift():
    return {"element": "Location card — hover lift", "state_of": "location card",
            "trigger": ":hover", "motion": "translateY(-4px); shadow deepens; red accent"}

def location_page_country_group_01_Heading():
    return {"element": "Country group heading (groups WE codes by country)",
            "selector": ".we-location-country > h2", "color": {"fg": COLORS["ink"]}}

# ===========================================================================
# CALLBACK FORM
# ===========================================================================

def location_page_form_field_01_Name():
    return {"element": "Callback form field — Name", "selector": "form .field input[name=name]",
            "html": '<input type="text" name="name" placeholder="Your name" required>',
            "color": {"fg": COLORS["ink"], "border": COLORS["line"]}, "box": {"radius": "10px"}}

def location_page_form_field_02_Phone():
    return {"element": "Callback form field — Phone", "selector": "form .field input[name=phone]",
            "html": '<input type="tel" name="phone" placeholder="Phone number" required>',
            "box": {"radius": "10px"}}

def location_page_form_button_01_Submit():
    r = button_record("Request a callback", "btn-red", href="#")
    r["element"] = "Callback submit button (.callback-btn)"
    r["selector"] = "button.callback-btn"
    r["html"] = '<button type="submit" class="callback-btn">Request a callback</button>'
    r["states"] = ["location_page_form_button_02_HoverOnRed"]
    return r

def location_page_form_button_02_HoverOnRed():
    return {"element": "Callback submit — hover state", "state_of": "location_page_form_button_01_Submit",
            "trigger": ":hover, :focus-visible",
            "color": {"bg": COLORS["red"], "fg": COLORS["white"]},
            "motion": "glow shadow retained; 0.22s ease"}
