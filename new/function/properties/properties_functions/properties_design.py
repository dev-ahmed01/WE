"""Property page element catalogue (public/workspaces/<property>/index.html, e.g. WE 1001).

Property (location) pages carry the property hero, an "About" block, a "Why teams
choose Workspace by Emlen" highlight grid, an amenities grid and the room/plan
cards. Design function per element. Reference only — not imported by the build.
Nav/footer shared; see new/functions/home/home_design.py.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from _design_system import COLORS, button_record  # noqa: E402

# ===========================================================================
# HERO  (section.we-hero)
# ===========================================================================

def property_page_hero_heading_01_Code():
    return {"element": "Property hero heading — WE code (e.g. 'WE 1001')",
            "selector": "section.we-hero h1",
            "html": '<h1>WE 1001</h1>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700}}

def property_page_hero_address_01_Muted():
    return {"element": "Property address line", "selector": "section.we-hero .we-hero-address",
            "color": {"fg": COLORS["muted"]}, "type": {"family": "Poppins", "weight": 400}}

def property_page_hero_button_01_Red():
    r = button_record("Enquire now", "btn-red")
    r["states"] = ["property_page_hero_button_02_HoverOnRed"]
    return r

def property_page_hero_button_02_HoverOnRed():
    return {"element": "Property hero CTA — hover state", "state_of": "property_page_hero_button_01_Red",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]}}

# ===========================================================================
# ABOUT  ("About WE1001")
# ===========================================================================

def property_page_about_heading_01_Ink():
    return {"element": "About heading — 'About WE1001'", "selector": "#property-about h2",
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700}}

def property_page_about_body_01_Muted():
    return {"element": "About body copy", "selector": "#property-about p",
            "color": {"fg": COLORS["muted"]}, "type": {"family": "Poppins", "weight": 400}}

# ===========================================================================
# WHY TEAMS CHOOSE  (highlight grid)
# ===========================================================================

def _highlight_card(label):
    return {"element": "Highlight card — %r" % label,
            "selector": ".we-quadrant-highlights .highlight-card",
            "html": '<article class="highlight-card"><h3>%s</h3><p>Copy</p></article>' % label,
            "color": {"bg": COLORS["white"], "border": COLORS["line"], "accent": COLORS["red"]},
            "box": {"radius": "16px", "shadow": "resting card shadow"},
            "states": ["property_page_highlight_card_05_HoverLift"]}

def property_page_highlight_card_01_SolutionRange(): return _highlight_card("Widest solution range")
def property_page_highlight_card_02_SupportTeam():    return _highlight_card("Support team")
def property_page_highlight_card_03_Community():      return _highlight_card("Community network")
def property_page_highlight_card_04_EmlenApp():       return _highlight_card("The Emlen app")

def property_page_highlight_card_05_HoverLift():
    return {"element": "Highlight card — hover lift", "state_of": "property highlight card",
            "trigger": ":hover", "motion": "translateY(-4px); shadow deepens; red accent reveal"}

# ===========================================================================
# AMENITIES  ("Everything you need at your workspace")
# ===========================================================================

def property_page_amenity_item_01_Default():
    return {"element": "Amenity item (e.g. 'High-speed WiFi')", "selector": ".we-amenities .amenity",
            "html": '<li class="amenity"><span class="amenity-icon"></span>High-speed WiFi</li>',
            "color": {"fg": COLORS["ink"], "icon": COLORS["red"]},
            "note": "Icon + label grid; icon tinted brand red."}

# ===========================================================================
# ROOMS / PLANS
# ===========================================================================

def property_page_room_card_01_Default():
    return {"element": "Room / plan card", "selector": ".we-rooms .room-card",
            "html": '<article class="room-card"><h3>Private office</h3><p class="room-price">From £X / mo</p>'
                    '<a class="btn btn-red" href="/enquiry/">Enquire</a></article>',
            "color": {"bg": COLORS["white"], "border": COLORS["line"], "price": COLORS["red"]},
            "box": {"radius": "16px"}, "states": ["property_page_room_card_02_HoverLift"]}

def property_page_room_card_02_HoverLift():
    return {"element": "Room card — hover lift", "state_of": "property_page_room_card_01_Default",
            "trigger": ":hover", "motion": "translateY(-4px); shadow deepens"}

def property_page_map_01_Embed():
    return {"element": "Location map embed", "selector": ".we-map iframe",
            "note": "Google Maps embed of the property location; lazy-loaded."}
