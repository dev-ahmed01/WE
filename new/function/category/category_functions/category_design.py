"""Category page element catalogue (Coworking template, public/coworking/index.html).

Category pages (Managed Office / Coworking / Meeting Rooms / Virtual Office) share
this section set: hero, benefits (bn-section), consultation (lm-section), steps,
locations, city, testimonials (tm) and the enquiry block.
Design function per element. Reference only — not imported by the build.
Nav/footer are shared; see new/functions/home/home_design.py.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from _design_system import COLORS, button_record  # noqa: E402

# ===========================================================================
# HERO  (section.hero-section)
# ===========================================================================

def category_page_hero_heading_01_Ink():
    return {"element": "Category hero heading — e.g. 'Coworking'",
            "selector": "section.hero-section h1",
            "html": '<h1 id="heroTitle">Coworking</h1>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700}}

def category_page_hero_intro_01_Muted():
    return {"element": "Category hero intro", "selector": "section.hero-section .hero-intro",
            "color": {"fg": COLORS["muted"]}}

def category_page_hero_checklist_01_Default():
    return {"element": "Hero 3-item checklist", "selector": "section.hero-section ul.highlights > li",
            "html": '<ul class="highlights"><li>Flexible terms</li><li>Fully managed</li><li>Prime locations</li></ul>',
            "color": {"fg": COLORS["ink"], "tick": COLORS["red"]}}

def category_page_hero_button_01_Red():
    r = button_record("Enquire Now", "btn-red")
    r["states"] = ["category_page_hero_button_03_HoverOnRed"]
    return r

def category_page_hero_button_02_RedCall():
    r = button_record("Talk with us", "btn-red", href="tel:+919814953954")
    r["states"] = ["category_page_hero_button_03_HoverOnRed"]
    return r

def category_page_hero_button_03_HoverOnRed():
    return {"element": "Hero red button — hover state", "state_of": "category hero red button",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]}}

# ===========================================================================
# BENEFITS  (section.bn-section — "A workspace that works around you")
# ===========================================================================

def category_page_benefits_eyebrow_01_Default():
    return {"element": "Benefits eyebrow label", "selector": ".bn-section .eyebrow",
            "html": '<div class="eyebrow">BENEFITS</div>',
            "color": {"fg": COLORS["red"]}, "type": {"weight": 600, "tracking": "wide"}}

def category_page_benefits_row_01_Default():
    return {"element": "Benefit row — alternating text / photo",
            "selector": ".bn-section .bn-row[data-side]",
            "html": '<article class="bn-row" data-side="left"><div class="bn-row-text">'
                    '<h3 class="bn-row-heading">Heading</h3><p class="bn-row-desc">Copy</p>'
                    '<ul class="bn-row-points"><li>Point</li></ul></div>'
                    '<figure class="bn-row-photo"><img alt="" loading="lazy" src="…"></figure></article>',
            "color": {"fg": COLORS["ink"]}, "note": "Side alternates left/right per index."}

# ===========================================================================
# CONSULTATION  (section.lm-section — "Talk to us before you choose")
# ===========================================================================

def category_page_consultation_banner_01_Default():
    return {"element": "Consultation banner", "selector": ".lm-section .lm-banner",
            "color": {"bg": COLORS["surface"], "fg": COLORS["ink"]}, "box": {"radius": "20px"}}

def category_page_consultation_button_01_Red():
    r = button_record("Talk with us", "btn-red", href="/enquiry/", extra_class="lm-cta")
    r["selector"] = "a.lm-cta"
    r["states"] = ["category_page_consultation_button_02_HoverOnRed"]
    return r

def category_page_consultation_button_02_HoverOnRed():
    return {"element": "Consultation CTA — hover state", "state_of": "category_page_consultation_button_01_Red",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]}}

def category_page_consultation_offer_01_Ticket():
    return {"element": "Consultation offer ticket — '30% OFF'", "selector": ".lm-offer .lm-ticket",
            "color": {"fg": COLORS["red"]}, "note": "Perforated ticket motif."}

# ===========================================================================
# STEPS  (section.steps-section — "Your workspace, made simple")
# ===========================================================================

def category_page_steps_card_01_Default():
    return {"element": "How-it-works step card", "selector": ".steps-section .hs-card",
            "html": '<li class="hs-step" data-step="1"><article class="hs-card">'
                    '<span class="hs-step-num">01</span><h3>Heading</h3><p>Copy</p></article></li>',
            "color": {"bg": COLORS["white"], "num": COLORS["red"]}, "box": {"radius": "16px"}}

def category_page_steps_button_01_Red():
    r = button_record("Talk with us", "btn-red", href="tel:+919814953954")
    r["selector"] = ".hs-cta a.btn-red"
    return r

# ===========================================================================
# LOCATIONS + CITY + TESTIMONIALS + ENQUIRY
# ===========================================================================

def category_page_locations_card_01_Default():
    return {"element": "Locations section card", "selector": ".locations-section .office-tile",
            "color": {"bg": COLORS["white"], "border": COLORS["line"]}, "box": {"radius": "16px"},
            "states": ["category_page_locations_card_02_HoverLift"]}

def category_page_locations_card_02_HoverLift():
    return {"element": "Locations card — hover lift", "state_of": "category_page_locations_card_01_Default",
            "trigger": ":hover", "motion": "translateY(-4px); shadow deepens"}

def category_page_testimonial_card_01_Default():
    return {"element": "Testimonial card (section.tm)", "selector": "section.tm blockquote",
            "color": {"fg": COLORS["ink"]}, "box": {"radius": "16px"}}

def category_page_enquiry_value_01_Default():
    return {"element": "Enquiry value card (we-enquiry-block)", "selector": ".we-enquiry-value",
            "html": '<article class="we-enquiry-value"><svg class="we-value-plus"></svg>'
                    '<h3>Title</h3><p>Copy</p></article>',
            "color": {"fg": COLORS["ink"], "plus": COLORS["red"]}}
