"""Home page element catalogue (public/index.html).

A design function per element. Returns a design record (markup + design spec).
Reference only — not imported by the build.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from _design_system import COLORS, TYPE, button_record  # noqa: E402

# ===========================================================================
# NAV  (header.nav)
# ===========================================================================

def home_page_nav_logo_01_Default():
    return {
        "element": "Brand logo — Workspace by Emlen",
        "selector": "a.brand > img",
        "html": '<a class="brand" href="/" aria-label="Workspace by Emlen home">'
                '<img src="/assets/img/workspace-by-emlen-d50fe795.png" alt="Workspace by Emlen"></a>',
        "image": "/assets/img/workspace-by-emlen-d50fe795.png",
        "note": "Wordmark lockup; links to /. Left-aligned in the sticky nav.",
    }

def home_page_nav_link_01_Solutions():
    return {"element": "Nav link — Solutions", "selector": "nav.nav-links > a",
            "html": '<a href="/workspaces/">Solutions</a>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Poppins", "weight": 500},
            "states": ["home_page_nav_link_05_HoverOnLink"]}

def home_page_nav_link_02_Locations():
    return {"element": "Nav link — Locations", "selector": "nav.nav-links > a",
            "html": '<a href="#locations">Locations</a>', "color": {"fg": COLORS["ink"]},
            "states": ["home_page_nav_link_05_HoverOnLink"]}

def home_page_nav_link_03_Resources():
    return {"element": "Nav link — Resources", "selector": "nav.nav-links > a",
            "html": '<a href="/workspaces/#faqs">Resources</a>', "color": {"fg": COLORS["ink"]},
            "states": ["home_page_nav_link_05_HoverOnLink"]}

def home_page_nav_link_04_AboutUs():
    return {"element": "Nav link — About Us", "selector": "nav.nav-links > a",
            "html": '<a href="#why">About Us</a>', "color": {"fg": COLORS["ink"]},
            "states": ["home_page_nav_link_05_HoverOnLink"]}

def home_page_nav_link_05_HoverOnLink():
    return {"element": "Nav link — hover / focus state", "state_of": "nav link",
            "trigger": ":hover, :focus-visible",
            "color": {"fg": COLORS["red"]}, "note": "Text shifts to brand red; underline grows."}

def home_page_nav_button_01_Line():
    r = button_record("Talk to our team", "btn-line")
    r["states"] = ["home_page_nav_button_02_HoverOnLine"]
    return r

def home_page_nav_button_02_HoverOnLine():
    return {"element": "Secondary nav button — hover state", "state_of": "home_page_nav_button_01_Line",
            "trigger": ":hover, :focus-visible",
            "color": {"bg": COLORS["surface"], "fg": COLORS["ink"]},
            "border": "1px solid " + COLORS["line"]}

def home_page_nav_button_03_Red():
    r = button_record("Enquire now", "btn-red")
    r["states"] = ["home_page_nav_button_04_HoverOnRed"]
    return r

def home_page_nav_button_04_HoverOnRed():
    return {"element": "Primary nav button — hover state", "state_of": "home_page_nav_button_03_Red",
            "trigger": ":hover, :focus-visible",
            "color": {"bg": COLORS["red"], "fg": COLORS["white"]},
            "motion": "transform:none; shadow 0 8px 18px rgba(237,32,36,.16); 0.22s ease"}

# ===========================================================================
# HERO  (section.hero > .main)
# ===========================================================================

def home_page_hero_heading_01_Ink():
    return {"element": "Hero heading, line 1 — 'Office spaces,'",
            "selector": "section.hero h1",
            "html": '<span class="wmask"><i style="--d:0.15s">Office spaces,</i></span>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700},
            "states": ["home_page_hero_wordmask_03_RevealAnimation"]}

def home_page_hero_heading_02_RedAccent():
    return {"element": "Hero heading, line 2 — 'built for business.' (red accent)",
            "selector": "section.hero h1 .hero-accent",
            "html": '<span class="hero-accent"><span class="wmask"><i style="--d:0.26s">built</i></span> '
                    '<span class="wmask"><i style="--d:0.33s">for</i></span> '
                    '<span class="wmask"><i style="--d:0.40s">business.</i></span></span>',
            "color": {"fg": COLORS["red"]}, "type": {"family": "Bricolage Grotesque", "weight": 700},
            "states": ["home_page_hero_wordmask_03_RevealAnimation"]}

def home_page_hero_subtitle_01_Muted():
    return {"element": "Hero subtitle",
            "html": '<p class="lead">Coworking, private offices and meeting rooms, ready wherever your business takes you.</p>',
            "color": {"fg": COLORS["muted"]}, "type": {"family": "Poppins", "weight": 400}}

def home_page_hero_wordmask_03_RevealAnimation():
    return {"element": "Hero word-mask reveal (shared animation)",
            "state_of": "hero headings",
            "mechanism": ".wmask clips each word; <i style='--d'> staggers the rise-in per word.",
            "motion": "translateY reveal, staggered by --d (0.15s..0.40s)."}

# ===========================================================================
# AMENITIES  (div.hero-tags.home-amenities — floating feature pills)
# ===========================================================================

_AMENITIES = [
    ("Wifi", "High-speed Wi-Fi"), ("Power", "Power backup"),
    ("AirCon", "Air conditioning & heating"), ("Reception", "Reception & waiting area"),
    ("TeaCoffee", "Unlimited tea & coffee"), ("Parking", "Parking facilities"),
    ("Printer", "Printer & scanner"), ("Meeting", "Meeting & conference rooms"),
]

def _amenity_pill(label):
    return {
        "element": "Hero amenity pill — %r" % label,
        "selector": "button.hero-tag.hero-amenity",
        "html": '<button type="button" aria-expanded="false" class="hero-tag hero-amenity hero-tag--m hero-tag--a">'
                '<span class="hero-tag-label">%s</span></button>' % label,
        "color": {"bg": COLORS["white"], "fg": COLORS["ink"], "icon": COLORS["red"]},
        "box": {"radius": "999px", "shadow": "soft card shadow"},
        "motion": "gentle float driven by --y/--t/--dl inline vars",
        "states": ["home_page_amenity_pill_09_HoverOnPill"],
    }

def home_page_amenity_pill_01_Wifi():       return _amenity_pill("High-speed Wi-Fi")
def home_page_amenity_pill_02_Power():       return _amenity_pill("Power backup")
def home_page_amenity_pill_03_AirCon():      return _amenity_pill("Air conditioning & heating")
def home_page_amenity_pill_04_Reception():   return _amenity_pill("Reception & waiting area")
def home_page_amenity_pill_05_TeaCoffee():   return _amenity_pill("Unlimited tea & coffee")
def home_page_amenity_pill_06_Parking():     return _amenity_pill("Parking facilities")
def home_page_amenity_pill_07_Printer():     return _amenity_pill("Printer & scanner")
def home_page_amenity_pill_08_Meeting():     return _amenity_pill("Meeting & conference rooms")

def home_page_amenity_pill_09_HoverOnPill():
    return {"element": "Hero amenity pill — hover state", "state_of": "amenity pill",
            "trigger": ":hover, :focus-visible", "motion": "lifts; expands to show description",
            "color": {"bg": COLORS["white"], "border": COLORS["line"]}}

# ===========================================================================
# SECTIONS  (#why, #find-fit, #stories, .home-solution-group)
# ===========================================================================

def home_page_section_heading_01_Why():
    return {"element": "Section heading — Why (About Us)", "selector": "#why h2",
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700}}

def home_page_findfit_card_01_Default():
    return {"element": "Find-your-fit card (hover card) — default",
            "selector": "#find-fit .card",
            "note": "Workspace-type choice card; one per solution category.",
            "color": {"bg": COLORS["white"], "border": COLORS["line"]},
            "box": {"radius": "16px", "shadow": "resting card shadow"},
            "states": ["home_page_findfit_card_02_HoverLift"]}

def home_page_findfit_card_02_HoverLift():
    return {"element": "Find-your-fit card — hover lift", "state_of": "home_page_findfit_card_01_Default",
            "trigger": ":hover", "motion": "translateY(-4px); shadow deepens; red accent reveal"}

def home_page_stories_quote_01_Default():
    return {"element": "Testimonial / story quote card", "selector": "#stories blockquote",
            "color": {"fg": COLORS["ink"]}, "box": {"radius": "16px"}}

# ===========================================================================
# CLIENTELE  (Trusted by companies — logo wall)
# ===========================================================================

_CLIENTS = ["Asego", "Docpulse", "SemanticWebTech", "Skaas", "GPSTEK", "UpMdn",
            "Ambition", "AirborneVisa", "UltraBiochem", "Usha", "Diamond", "OrnateSolar"]

def _clientele_logo(name):
    return {"element": "Clientele logo — %s" % name, "selector": ".clientele img / .we-logo-wall img",
            "html": '<img class="client-logo" alt="%s" loading="lazy" src="/assets/img/clients/%s.png">' % (name, name.lower()),
            "note": "Greyscale by default; one of the 'Trusted by companies' wall.",
            "states": ["home_page_clientele_logo_13_HoverColor"]}

def home_page_clientele_logo_01_Asego():          return _clientele_logo("Asego")
def home_page_clientele_logo_02_Docpulse():        return _clientele_logo("Docpulse")
def home_page_clientele_logo_03_SemanticWebTech(): return _clientele_logo("Semantic Web Tech")
def home_page_clientele_logo_04_Skaas():           return _clientele_logo("Skaas")
def home_page_clientele_logo_05_GPSTEK():          return _clientele_logo("GPSTEK")
def home_page_clientele_logo_06_UpMdn():           return _clientele_logo("Up Mdn")
def home_page_clientele_logo_07_Ambition():        return _clientele_logo("Ambition")
def home_page_clientele_logo_08_AirborneVisa():    return _clientele_logo("Airborne Visa")
def home_page_clientele_logo_09_UltraBiochem():    return _clientele_logo("BJ Ultra Biochem")
def home_page_clientele_logo_10_Usha():            return _clientele_logo("Usha")
def home_page_clientele_logo_11_Diamond():         return _clientele_logo("Diamond")
def home_page_clientele_logo_12_OrnateSolar():     return _clientele_logo("Ornate Solar")

def home_page_clientele_logo_13_HoverColor():
    return {"element": "Clientele logo — hover state", "state_of": "clientele logo",
            "trigger": ":hover", "motion": "greyscale→full colour; subtle scale"}

# ===========================================================================
# FOOTER  (footer.we-universal-footer, 5 panels)
# ===========================================================================

def home_page_footer_panel_01_Brand():
    return {"element": "Footer panel 0 — brand + blurb", "selector": "#we-footer-panel-0",
            "color": {"bg": COLORS["ink"], "fg": COLORS["white"]}}

def home_page_footer_panel_02_Solutions():
    return {"element": "Footer panel 1 — Solutions links", "selector": "#we-footer-panel-1",
            "color": {"fg": COLORS["white"]}}

def home_page_footer_panel_03_Locations():
    return {"element": "Footer panel 2 — Locations links", "selector": "#we-footer-panel-2"}

def home_page_footer_panel_04_Company():
    return {"element": "Footer panel 3 — Company links", "selector": "#we-footer-panel-3"}

def home_page_footer_panel_05_Legal():
    return {"element": "Footer panel 4 — Legal / contact", "selector": "#we-footer-panel-4"}

def home_page_footer_link_01_HoverOnLink():
    return {"element": "Footer link — hover state", "state_of": "footer link",
            "trigger": ":hover", "color": {"fg": COLORS["yellow"]}}
