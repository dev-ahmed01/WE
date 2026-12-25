"""Solution page element catalogue (One-Person Office template,
public/managed-office/one-person-office/index.html).

Solution pages add a values grid, a room/plan options section and an FAQ on top of
the category section set. Design function per element. Reference only — not
imported by the build. Nav/footer are shared; see new/functions/home/home_design.py.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from _design_system import COLORS, button_record  # noqa: E402

# ===========================================================================
# HERO  (section.hero-section) + header CTAs
# ===========================================================================

def solution_page_hero_heading_01_Ink():
    return {"element": "Solution hero heading — e.g. 'One Person Office'",
            "selector": "section.hero-section h1#heroTitle",
            "html": '<h1 id="heroTitle">One Person Office</h1>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700}}

def solution_page_hero_offer_01_Ticket():
    return {"element": "Hero '1 month rent free' offer ticket", "selector": ".hero-ticket",
            "html": '<div class="hero-ticket"><div class="ticket-title">Get <strong>1 month rent free</strong></div>'
                    '<button class="ticket-unlock" id="unlock-offer" type="button">Unlock offer</button></div>',
            "color": {"accent": COLORS["red"]},
            "states": ["solution_page_hero_button_03_HoverOnYellow"]}

def solution_page_hero_button_01_RedCall():
    r = button_record("Talk with us", "btn-red", href="tel:+919814953954")
    r["states"] = ["solution_page_hero_button_04_HoverOnRed"]
    return r

def solution_page_hero_button_02_Yellow():
    r = button_record("Enquire now", "btn-yellow", href="/enquiry/?solution=managed-office",
                      extra_class="", )
    r["selector"] = "a.btn-yellow#header-enquire"
    r["html"] = '<a class="btn btn-yellow" href="/enquiry/?solution=managed-office" id="header-enquire">Enquire now</a>'
    r["states"] = ["solution_page_hero_button_03_HoverOnYellow"]
    return r

def solution_page_hero_button_03_HoverOnYellow():
    return {"element": "Yellow CTA — hover state", "state_of": "solution_page_hero_button_02_Yellow",
            "trigger": ":hover, :focus-visible",
            "color": {"bg": "#E5A600", "fg": COLORS["ink"]}, "motion": "0.22s ease"}

def solution_page_hero_button_04_HoverOnRed():
    return {"element": "Red CTA — hover state", "state_of": "solution_page_hero_button_01_RedCall",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]}}

# ===========================================================================
# VALUES  (section.values-section — "Why choose …")
# ===========================================================================

def solution_page_values_heading_01_RedAccent():
    return {"element": "Values heading — 'Why choose <name>.'", "selector": "#solution-values h2",
            "html": '<h2 id="solution-values-title">Why choose <span class="red">One Person Office.</span></h2>',
            "color": {"fg": COLORS["ink"], "accent": COLORS["red"]}}

def solution_page_values_card_01_Default():
    return {"element": "Value card (plus-marked)", "selector": ".we-enquiry-value",
            "html": '<article class="we-enquiry-value"><svg class="we-value-plus"></svg>'
                    '<h3>Title</h3><p>Copy</p></article>',
            "color": {"fg": COLORS["ink"], "plus": COLORS["red"]}, "box": {"radius": "14px"}}

# ===========================================================================
# BENEFITS / OPTIONS / STEPS / FAQ
# ===========================================================================

def solution_page_benefits_row_01_Default():
    return {"element": "Benefit row (bn-section)", "selector": ".bn-section .bn-row",
            "color": {"fg": COLORS["ink"]}, "note": "Shared benefits design; alternating sides."}

def solution_page_options_card_01_Default():
    return {"element": "Plan / room option card (options-section)",
            "selector": ".options-section .option-card",
            "color": {"bg": COLORS["white"], "border": COLORS["line"]}, "box": {"radius": "16px"},
            "states": ["solution_page_options_card_02_HoverLift"]}

def solution_page_options_card_02_HoverLift():
    return {"element": "Option card — hover lift", "state_of": "solution_page_options_card_01_Default",
            "trigger": ":hover", "motion": "translateY(-4px); red border accent"}

def solution_page_steps_card_01_Default():
    return {"element": "How-it-works step card (steps-section)", "selector": ".steps-section .hs-card",
            "color": {"bg": COLORS["white"], "num": COLORS["red"]}, "box": {"radius": "16px"}}

def solution_page_faq_item_01_Default():
    return {"element": "FAQ accordion item (faq-section)", "selector": ".faq-section details",
            "html": '<details class="faq-item"><summary>Question</summary><p>Answer</p></details>',
            "color": {"fg": COLORS["ink"]}, "states": ["solution_page_faq_item_02_Open"]}

def solution_page_faq_item_02_Open():
    return {"element": "FAQ item — open state", "state_of": "solution_page_faq_item_01_Default",
            "trigger": "[open]", "motion": "chevron rotates; answer expands", "color": {"marker": COLORS["red"]}}
