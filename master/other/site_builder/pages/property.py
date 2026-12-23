"""Property (single-location) pages, composed from already-approved shared
sections -- the same property-detail hero already used for Jayanagar and the
old property stubs, plus the real location directory, the founder-note
enquiry form and client testimonials already shipping on every solution and
category page. No new illustrations, photos or invented claims about any
one property: everything that isn't the real photo/address we already hold
is brand-level copy already approved and reused site-wide.
"""
import html
import re

from ..paths import SRC, ROOT, STATIC, DYNAMIC, PAGES, STATIC_PAGES, DB, OTHER

SITE = "https://workspacebyemlen.co.uk"


def esc(value):
    return html.escape(value, quote=True)


def _locality(name):
    # "Workspace by Emlen — Jayanagar" -> "Jayanagar"
    return name.split("\u2014")[-1].split(" - ")[-1].strip() or name.strip()


def clone_property_page(workspaces_html, data):
    """Build a single-location property page by cloning the already-built,
    approved Jayanagar property page (/workspaces/) and swapping only this
    property's identity (code, locality, address line, page title/URL) into
    the content. Jayanagar's gallery, amenities, map and brochure stay in
    place as approved placeholders until each property has its own confirmed
    content (editable later). The shared footer is protected from the swap so
    its site-wide links stay correct."""
    locality = _locality(data["name"])
    code = data["code"]                      # e.g. "WE 1002"
    code_ns = code.replace(" ", "")          # e.g. "WE1002"
    city = data.get("city") or "Bangalore"
    canonical = SITE + data["url"]
    title = locality + " Workspace | Workspace by Emlen"
    desc = (code + " \u00b7 " + locality + ", " + city + " \u2014 a Workspace by Emlen location. "
            "Enquire about private offices, coworking, meeting rooms and flexible workspace options.")

    head_part, body_part = workspaces_html.split("</head>", 1)

    # ---- head: title, canonical/og url, description ----
    head_part = re.sub(r"<title>.*?</title>", "<title>" + esc(title) + "</title>", head_part, count=1)
    head_part = head_part.replace(SITE + "/workspaces/", canonical)
    head_part = re.sub(r'(<meta name="description" content=")[^"]*(")',
                       lambda m: m.group(1) + esc(desc) + m.group(2), head_part, count=1)
    head_part = re.sub(r'(<meta property="og:title" content=")[^"]*(")',
                       lambda m: m.group(1) + esc(title) + m.group(2), head_part, count=1)
    head_part = re.sub(r'(<meta property="og:description" content=")[^"]*(")',
                       lambda m: m.group(1) + esc(desc) + m.group(2), head_part, count=1)

    # ---- body: protect the shared footer, then swap this property's identity ----
    footer = re.search(r"<footer[\s\S]*?</footer>", body_part)
    token = "\x00WE_FOOTER\x00"
    body_part = body_part[:footer.start()] + token + body_part[footer.end():]

    # property code (keep the lowercase/hyphenated brochure file names as the
    # Jayanagar placeholder -- they are not part of this swap)
    body_part = body_part.replace("WE 1001", code).replace("We 1001", code).replace("WE1001", code_ns)

    # locality, in each specific content phrase (never the bare footer link)
    for old, new in [
        ("workspace in Jayanagar,", "workspace in " + locality + ","),
        ("About our Jayanagar workspace", "About our " + locality + " workspace"),
        ("Located in Jayanagar 3rd Block, Bangalore", "Located in " + locality + ", " + city),
        ("<br>Jayanagar.", "<br>" + locality + "."),
        (", Jayanagar</li>", ", " + locality + "</li>"),
        (" \u00b7 Jayanagar</p>", " \u00b7 " + locality + "</p>"),
        (" - Jayanagar'", " - " + locality + "'"),
    ]:
        body_part = body_part.replace(old, new)

    body_part = body_part.replace(token, footer.group(0))
    return head_part + "</head>" + body_part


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


# Generic, property-agnostic copy only -- no specific amenity, timeline or
# service claims for properties without a confirmed catalogue (see the FAQ
# content above and pipeline.py's "Never invent badges for a property we
# have no confirmed catalogue for"). These rows describe the enquiry
# process and the shared network, which hold true at every location.
PROPERTY_DETAIL_BENEFITS = [
    ("Confirm what's available, before you commit.", "Tell us what you need and our team will confirm current workspace options and availability at this location.",
     ["No commitment to send an enquiry", "A real person confirms availability", "Options matched to your requirements", "A suitable visit arranged if you'd like one"]),
    ("Part of the same trusted network.", "Every Workspace by Emlen location is run as part of the same network, with the same standards and support.",
     ["One network across every location", "Consistent standards wherever you work from", "Move across locations as your business needs change", "The same team behind every workspace"]),
    ("A straightforward, guided process.", "Our team guides you from enquiry to move-in, so you always know what happens next.",
     ["A clear enquiry-to-move-in process", "A direct point of contact throughout", "No pressure to decide before you're ready", "Questions answered as they come up"]),
    ("Flexible as your needs change.", "Workspace options and plans can be adjusted as your team or business changes.",
     ["Options to suit different team sizes", "Room to change plans as you grow", "Upgrade or move locations when needed", "Terms discussed directly with our team"]),
]
PROPERTY_STEPS = [
    ("Tell us your requirement", "Share your workspace needs and preferred timeline for this location."),
    ("We get you the best offer", "Our team confirms availability and recommends the right option for you."),
    ("Move into your workspace", "Finalise the details and settle into your workspace at this location."),
]


def property_hero(data):
    """Hero matching One-Person Office's approved format: full-bleed photo
    (or an honest placeholder where we don't have one yet), headline, the
    property code and address as the intro line, and a generic 3-item
    checklist -- no invented amenities for properties without a confirmed
    catalogue. No rent-free offer ticket: we don't hold a confirmed plan
    catalogue for these properties, so we don't promise an offer against it."""
    name = esc(data["name"])
    if data.get("image"):
        media = ('<img alt="' + name + ' workspace" decoding="async" fetchpriority="high" loading="eager" src="'
                  + esc(data["image"]) + '"/>')
    else:
        media = ('<div aria-label="' + name + ' workspace photo coming soon" class="we-property-photo-placeholder" role="img">'
                  '<span>Workspace by Emlen</span><strong>' + name + '</strong><small>Photos coming soon</small></div>')
    checklist = ["Part of our managed network", "Flexible plans available", "Talk to our team to confirm options"]
    return ('<section aria-labelledby="heroTitle" class="hero-section" id="home"><div class="hero">'
            '<div class="hero-photo">' + media + '</div>'
            '<div class="hero-panel"><h1 id="heroTitle">' + name + '</h1>'
            '<p class="hero-intro">' + esc(data["code"]) + ' &middot; ' + esc(data["address"]) + '</p>'
            '<ul class="highlights">' + ''.join('<li>' + esc(item) + '</li>' for item in checklist) + '</ul></div>'
            '</div></section>')


def compose_property(data, location_cards, home_markup, enquiry_markup=None, values="", metrics="", founder=""):
    """Mirrors One-Person Office's section order as closely as the existing
    "never invent a property-specific claim" policy allows: rich hero ->
    consultation -> benefits rows (scroll-reveal, generic/process-level
    copy only) -> how-it-works steps -> other locations -> enquiry ->
    testimonials -> FAQ."""
    from .solution import solution_consultation, solution_benefits_detail, solution_steps, solution_locations, solution_enquiry, solution_faq
    from .city import landing_stories
    page = {"key": "property-" + data["location_id"], "headline": data["name"], "url": data["url"],
            "query_interest": data["name"], "detail_benefits": PROPERTY_DETAIL_BENEFITS, "steps": PROPERTY_STEPS}
    other_locations = {key: card for key, card in location_cards.items() if key != data["location_id"]}
    parts = [
        property_hero(data),
        solution_consultation(page),
        solution_benefits_detail(page),
        solution_steps(page),
    ]
    if other_locations:
        parts.append(solution_locations(other_locations))
    if enquiry_markup:
        parts.append(solution_enquiry({"headline": data["name"]}, enquiry_markup, values, metrics, founder))
    parts.append(landing_stories(home_markup))
    parts.append(solution_faq({"headline": data["name"], "faqs": PROPERTY_FAQS}))
    parts.append('<script>' + (PAGES / "solution/content/benefits-reveal.js").read_text(encoding="utf-8") + '</script>')
    return "".join(parts)
