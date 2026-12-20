"""Property (single-location) pages, composed from already-approved shared
sections -- the same property-detail hero already used for Jayanagar and the
old property stubs, plus the real location directory, the founder-note
enquiry form and client testimonials already shipping on every solution and
category page. No new illustrations, photos or invented claims about any
one property: everything that isn't the real photo/address we already hold
is brand-level copy already approved and reused site-wide.
"""
import html


def esc(value):
    return html.escape(value, quote=True)


# Generic, honest FAQ content: process-level answers that hold true for any
# location, since we don't have a confirmed amenities/services list for the
# individual non-Jayanagar properties (see pipeline.py's "Never invent
# badges for a property we have no confirmed catalogue for").
PROPERTY_FAQS = [
    ("What's included at this workspace?",
     "Our team will confirm the exact workspace options, amenities and availability at this location once you get in touch."),
    ("Can I visit before deciding?",
     "Yes -- send an enquiry below and our team will arrange a suitable time to show you around."),
    ("Is this location part of the same network as your other workspaces?",
     "Yes, every Workspace by Emlen location is run as part of the same network, so you can move across locations as your business needs change."),
    ("How do I get started?",
     "Fill in the enquiry form below with your requirements, and our team will get back to you with options and availability."),
]


def property_hero(data):
    """The approved property-detail split: a real photo (or an honest
    placeholder where we don't have one yet), the property code and
    address, and a direct link into this page's own enquiry form."""
    name = esc(data["name"])
    if data.get("image"):
        media = ('<img src="' + esc(data["image"]) + '" alt="' + name
                 + ' workspace" loading="lazy" decoding="async">')
    else:
        media = ('<div class="we-property-photo-placeholder" role="img" '
                  'aria-label="' + name + ' workspace photo coming soon">'
                  '<span>Workspace by Emlen</span><strong>' + name + '</strong>'
                  '<small>Photos coming soon</small></div>')
    return ('<div class="legal-intro"><a class="legal-back" href="/locations/">All properties</a>'
            '<h1>' + name + ' <span class="red">workspace.</span></h1>'
            '<p>' + esc(data["code"]) + ' &middot; ' + esc(data["address"]) + '</p></div>'
            '<section class="we-enquiry-page we-property-detail">'
            '<div>' + media + '<h2>Explore this workspace</h2>'
            '<p>Discuss your business requirements with our team to confirm workspace options, availability and a suitable visit.</p></div>'
            '<aside><h2>Talk with us</h2><p>Tell us your requirements for ' + name + '.</p>'
            '<a class="we-property-download-link" href="#solution-enquiry">Enquire about this property</a></aside></section>')


def compose_property(data, location_cards, home_markup, enquiry_markup=None, values="", metrics="", founder=""):
    from .solution import solution_locations, solution_enquiry, solution_faq
    from .city import landing_stories
    other_locations = {key: card for key, card in location_cards.items() if key != data["location_id"]}
    parts = [property_hero(data)]
    if other_locations:
        parts.append(solution_locations(other_locations))
    if enquiry_markup:
        parts.append(solution_enquiry({"headline": data["name"]}, enquiry_markup, values, metrics, founder))
    parts.append(landing_stories(home_markup))
    parts.append(solution_faq({"headline": data["name"], "faqs": PROPERTY_FAQS}))
    return "".join(parts)
