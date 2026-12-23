"""Office consultation banner — "Talk to us before you choose"."""
from urllib.parse import quote

from site_builder.pages.city import esc


def _enquiry_href(data):
    if data["url"] == "/virtual-office/":
        solution_param = "virtual-office"
    elif data["url"].startswith("/coworking/"):
        solution_param = "coworking"
    elif data["url"].startswith("/meeting-rooms/"):
        solution_param = "meeting"
    else:
        solution_param = "managed-office"
    return "/enquiry/?" + "&amp;".join([
        "solution=" + solution_param,
        "interest=" + quote(data["query_interest"]),
    ])


def solution_consultation(data):
    href = _enquiry_href(data)
    return ('<section aria-labelledby="consultTitle" class="lm-section" id="consultation"><div class="container">'
            '<div class="lm-banner"><div class="lm-copy"><span class="lm-eyebrow">OFFICE CONSULTATION</span>'
            '<h2 id="consultTitle">Talk to us before <span class="red">you choose.</span></h2>'
            '<p class="lm-note">A short call can help you compare options, locations and available plans for ' + esc(data["headline"]) + '.</p>'
            '<ul class="lm-points" aria-label="What we can help you compare"><li>Workspace options</li><li>Locations</li><li>Available plans</li></ul>'
            '<a class="lm-cta" href="' + href + '">Talk with us</a></div>'
            '<aside class="lm-offer" aria-label="Consultation offer"><div class="lm-ticket"><div class="lm-ticket-top">'
            '<span class="lm-offer-intro">Clients who spoke with us saved up to</span>'
            '<span class="lm-offer-big"><span class="lm-num">30</span>% OFF</span></div>'
            '<div class="lm-ticket-stub"><span class="lm-offer-after">after consultation.</span></div></div></aside>'
            '</div></div></section>')
