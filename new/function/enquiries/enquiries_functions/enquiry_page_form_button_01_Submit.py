"""enquiry_page_form_button_01_Submit — enquiries page design element. Reference only; not used by the build."""
from enquiries_base import *  # noqa: F401,F403


def enquiry_page_form_button_01_Submit():
    r = button_record("Send enquiry", "btn-red", href="#")
    r["element"] = "Enquiry submit button (.callback-btn)"
    r["selector"] = "button.callback-btn"
    r["html"] = '<button type="submit" class="callback-btn">Send enquiry</button>'
    r["states"] = ["enquiry_page_form_button_02_HoverOnRed"]
    return r
