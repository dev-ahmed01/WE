"""enquiry_page_form_submit — enquiries page design element. Reference only; not used by the build."""
from enquiries_base import *  # noqa: F401,F403


def enquiry_page_form_submit():
    r = primary_button("Send enquiry", href="#")
    r["element"] = "Enquiry submit button (.callback-btn)"
    r["selector"] = "button.callback-btn"
    r["html"] = '<button type="submit" class="callback-btn">Send enquiry</button>'
    r["states"] = ["enquiry_page_form_submit_hover"]
    return r
