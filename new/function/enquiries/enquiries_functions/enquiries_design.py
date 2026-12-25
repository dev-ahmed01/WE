"""Enquiry page element catalogue (public/enquiry/index.html).

The enquiry page is form-led: the dedicated enquiry form, an About block, a
clientele wall and an FAQ. Design function per element. Reference only — not
imported by the build. Nav/footer are shared; see new/functions/home/home_design.py.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from _design_system import COLORS, button_record  # noqa: E402

# ===========================================================================
# HEADINGS
# ===========================================================================

def enquiry_page_hero_heading_01_Ink():
    return {"element": "Page heading — 'Talk with us.'", "selector": ".we-enquiry-page h1",
            "html": '<h1>Talk with us.</h1>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700}}

def enquiry_page_form_heading_01_Ink():
    return {"element": "Form heading — 'Enquire about an office'", "selector": "#enquiry-form h2",
            "color": {"fg": COLORS["ink"]}}

# ===========================================================================
# ENQUIRY FORM  (#enquiry-form) — real fields
# ===========================================================================

def _field(label, name, tag="input", kind="text", required=True, optional=False):
    opt = " (optional)" if optional else ""
    if tag == "input":
        html = '<input type="%s" name="%s"%s>' % (kind, name, "" if not required else " required")
    elif tag == "select":
        html = '<select name="%s"%s><option>…</option></select>' % (name, "" if not required else " required")
    else:
        html = '<textarea name="%s"></textarea>' % name
    return {"element": "Enquiry field — %s%s" % (label, opt), "selector": "#enquiry-form [name=%s]" % name,
            "html": '<label>%s%s</label>%s' % (label, opt, html),
            "color": {"fg": COLORS["ink"], "border": COLORS["line"]}, "box": {"radius": "10px"},
            "states": ["enquiry_page_form_field_09_FocusRing"]}

def enquiry_page_form_field_01_FirstName():   return _field("First name", "dedicatedFirst")
def enquiry_page_form_field_02_LastName():     return _field("Last name", "dedicatedLast", optional=True, required=False)
def enquiry_page_form_field_03_WhatsApp():     return _field("WhatsApp number", "dedicatedWhatsApp", kind="tel")
def enquiry_page_form_field_04_Email():        return _field("Email", "dedicatedEmail", kind="email")
def enquiry_page_form_field_05_TeamSize():     return _field("Team size", "dedicatedTeam", tag="select")
def enquiry_page_form_field_06_City():         return _field("Preferred city", "dedicatedCity", tag="select")
def enquiry_page_form_field_07_Solution():     return _field("Office preference", "dedicatedSolution", tag="select")
def enquiry_page_form_field_08_Requirements(): return _field("Requirements", "dedicatedRequirements", tag="textarea", optional=True, required=False)

def enquiry_page_form_field_09_FocusRing():
    return {"element": "Form field — focus state", "state_of": "enquiry form field",
            "trigger": ":focus-visible", "color": {"border": COLORS["red"], "ring": "rgba(237,32,36,.16)"}}

def enquiry_page_form_button_01_Submit():
    r = button_record("Send enquiry", "btn-red", href="#")
    r["element"] = "Enquiry submit button (.callback-btn)"
    r["selector"] = "button.callback-btn"
    r["html"] = '<button type="submit" class="callback-btn">Send enquiry</button>'
    r["states"] = ["enquiry_page_form_button_02_HoverOnRed"]
    return r

def enquiry_page_form_button_02_HoverOnRed():
    return {"element": "Enquiry submit — hover state", "state_of": "enquiry_page_form_button_01_Submit",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]}}

def enquiry_page_form_consent_01_Checkbox():
    return {"element": "Consent checkbox", "selector": "#enquiry-form input[type=checkbox]",
            "html": '<label><input type="checkbox" required> I agree to be contacted.</label>',
            "color": {"accent": COLORS["red"]}}

# ===========================================================================
# SUPPORTING SECTIONS
# ===========================================================================

def enquiry_page_about_block_01_Default():
    return {"element": "About block — 'About Workspace by Emlen.'", "selector": "#enquiry-about",
            "color": {"fg": COLORS["ink"]}}

def enquiry_page_clientele_logo_01_Default():
    return {"element": "Clientele logo (enquiry wall)", "selector": "#enquiry-clientele img",
            "html": '<img class="client-logo" alt="Client" loading="lazy" src="…">',
            "note": "Same greyscale→colour behaviour as the home logo wall.",
            "states": ["enquiry_page_clientele_logo_02_HoverColor"]}

def enquiry_page_clientele_logo_02_HoverColor():
    return {"element": "Clientele logo — hover state", "state_of": "enquiry_page_clientele_logo_01_Default",
            "trigger": ":hover", "motion": "greyscale→full colour"}

def enquiry_page_faq_item_01_Default():
    return {"element": "FAQ accordion item (#faqs)", "selector": ".we-enquiry-faq details",
            "html": '<details class="faq-item"><summary>Question</summary><p>Answer</p></details>',
            "color": {"fg": COLORS["ink"]}, "states": ["enquiry_page_faq_item_02_Open"]}

def enquiry_page_faq_item_02_Open():
    return {"element": "FAQ item — open state", "state_of": "enquiry_page_faq_item_01_Default",
            "trigger": "[open]", "color": {"marker": COLORS["red"]}}
