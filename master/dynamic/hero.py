"""Solution hero section.

Full-bleed photo, headline, intro, a 3-item checklist drawn from the page's own
highlights, and -- for solutions billed as monthly rent -- the company-wide
"1 month rent free" offer ticket.
"""
from site_builder.pages.city import esc

# Day/short-term and virtual products are not billed as monthly rent, so the
# "1 month rent free" ticket would misdescribe them: these keep the rest of the
# approved hero but omit the offer ticket.
NO_RENT_OFFER = {"day-office", "day-pass", "meeting-rooms", "training-rooms", "event-space", "virtual-office", "coworking"}


def solution_hero(data, product):
    """Hero matching One-Person Office's approved format: full-bleed photo,
    headline, intro, a 3-item checklist drawn from this page's own already-
    approved highlights, and -- for solutions actually billed as monthly
    rent -- the same company-wide "1 month rent free" offer ticket used on
    One-Person Office."""
    img = product["img"]
    name = data["headline"]
    checklist = [item[0] for item in data["highlights"][:3]]
    offer = ''
    if data.get("key") not in NO_RENT_OFFER:
        offer = ('<div aria-label="Special offer: get one month rent free on selected plans" class="hero-ticket" role="group">'
                '<span aria-hidden="true" class="ticket-shade"></span><div class="ticket-body">'
                '<div class="ticket-offer-copy"><div class="ticket-meta"><span class="ticket-kicker">Special offer</span>'
                '<span class="ticket-small">Selected plans, T&amp;Cs apply</span></div>'
                '<div class="ticket-title">Get <strong>1 month rent free</strong></div></div>'
                '<span aria-hidden="true" class="ticket-perf"></span>'
                '<div class="ticket-stub"><button aria-haspopup="dialog" class="ticket-unlock" id="unlock-offer" type="button">Unlock offer</button></div>'
                '<span aria-hidden="true" class="ticket-sheen"></span></div></div>')
    return ('<section aria-labelledby="heroTitle" class="hero-section" id="home"><div class="hero">'
            '<div class="hero-photo"><img alt="' + esc(name) + ' workspace" decoding="async" fetchpriority="high" loading="eager" src="' + esc(img) + '"/></div>'
            '<div class="hero-panel"><h1 id="heroTitle">' + esc(name) + '</h1>'
            '<p class="hero-intro">' + esc(data["intro"]) + '</p>'
            '<ul class="highlights">' + ''.join('<li>' + esc(item) + '</li>' for item in checklist) + '</ul></div>'
            + offer + '</div></section>')
