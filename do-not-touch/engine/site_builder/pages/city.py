"""Reusable city landing-page composition, using the published property and service inventory."""
import html
import re
from ..paths import SRC, ROOT, STATIC, DYNAMIC, PAGES, STATIC_PAGES, DB, OTHER
from urllib.parse import quote
from site_builder.components.cards import quadrant_highlights
from site_builder.pages.managed_office import ARROW as OFFICE_ARROW

def esc(value):
    return html.escape(value, quote=True)

def require(pattern, text, label):
    match = re.search(pattern, text, re.S)
    if not match:
        raise SystemExit("City page: missing " + label)
    return match

ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14m-6-6 6 6-6 6"/></svg>'
OUT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 19 19 5M6 5h13v13"/></svg>'

BANGALORE = {
    "name": "Bangalore",
    "slug": "bangalore",
    "locations": ["location-jayanagar", "location-jp-nagar", "location-bannerghatta-road", "location-arekere"],
    "headline": "Workspaces in",
    "intro": "Find flexible office space in Bangalore, from a desk for the day to a fully managed office for your team. Explore our South Bangalore locations and find a workspace that fits the way you work.",
    "highlights": [
        ("Ready to move in", "Start work in furnished spaces without managing a separate office setup.", '<path d="M3 21h18M6 21V3h12v18M14 12h1"/>'),
        ("Flexible workspace options", "Choose a desk, private office or managed space as your requirements evolve.", '<path d="M3 8h18m-4-4 4 4-4 4M21 16H3m4-4-4 4 4 4"/>'),
        ("South Bangalore locations", "Explore Jayanagar, JP Nagar, Bannerghatta Road and Arekere.", '<path d="M20 10c0 6-8 11-8 11S4 16 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.5"/>'),
        ("A team that supports you", "Speak directly with our team about your workspace and day-to-day requirements.", '<path d="M4 13v-2a8 8 0 0 1 16 0v2M4 13h3v6H4zM17 13h3v6h-3zM17 19c0 2-2 2-5 2"/>'),
    ],
    "services": [
        ("Managed Office", "Managed Offices"),
        ("Coworking", "Coworking Access Plans"),
        ("Meeting Room", "Meeting Rooms"),
        ("Virtual Office", "Virtual Office"),
    ],
    "faqs": [
        ("Where are your workspaces in Bangalore?", "Explore our featured locations in Jayanagar, JP Nagar, Bannerghatta Road and Arekere. Use the location explorer above to compare the areas and contact our team to confirm the property address and availability."),
        ("What types of workspace can I enquire about?", "You can enquire about a one-person office or a managed office for your team. Options vary by property; our team can confirm what is available."),
        ("Can I book a workspace for just one day?", "Contact our team for current availability, inclusions and pricing."),
        ("What is included in a managed office?", "Managed office options are designed to reduce the work of setting up and operating an office. Furniture, facilities and other inclusions depend on the property and agreement. Ask for a quote that explains the inclusions."),
        ("Can I visit a workspace before deciding?", "Yes. Request a callback with your preferred location and team size so our team can help arrange a visit."),
        ("How do I get a price for an office in Bangalore?", "Use the enquiry form or contact our team with your preferred location, team size and workspace type. We can discuss a suitable option and confirm the applicable price and terms."),
    ],
}

# Shared landing sections used by city and country pages.
# The hero's photo side is a pill-nav-driven "spotlight": plain text labels
# in a single line, with one floating glass pill sliding behind whichever
# one is active; the spotlight auto-advances every 2 seconds in a
# continuous loop, pausing as soon as someone clicks a label. Behind it,
# four same-size photo cards sit in a loose quadrant cluster (top-left,
# top-right, bottom-left, bottom-right, each overlapping its neighbours by
# a modest band), so all four stay visible together and the hero stays
# short enough for the highlight cards below to land on the same screen.
# The spotlighted card simply comes to the front and shows that solution's
# own sub-options written directly on the photo; every card only zooms on
# hover/focus, never on its own. The four photos are the site's existing
# high-resolution generic workspace shots (the per-solution thumbnails in
# the product catalogue are too low-resolution to enlarge here without
# visibly softening).
SPOTLIGHT_SOLUTIONS = [
    ("Private Office", "/assets/img/img-2444ee6e.jpg", [
        ("One-Person Office", "/managed-office/one-person-office/"),
        ("Small Team Office", "/managed-office/small-team-office/"),
        ("Large Team Office", "/managed-office/large-team-office/"),
        ("Full Floor Office", "/managed-office/full-floor-office/"),
    ]),
    ("Coworking", "/assets/img/img-58b92861.jpg", [
        ("Dedicated Desk", "/coworking/dedicated-desk/"),
        ("Coworking Access Plans", "/coworking/access-plans/"),
        ("Day Pass", "/coworking/day-pass/"),
    ]),
    ("Meeting Room", "/assets/img/img-cd77883f.jpg", [
        ("Meeting Rooms", "/meeting-rooms/"),
        ("Training Rooms", "/meeting-rooms/training-rooms/"),
        ("Event Space", "/meeting-rooms/event-space/"),
    ]),
    ("Virtual Office", "/assets/img/img-652d6d19.jpg", [
        ("A professional business address", None),
        ("Use for company registration", None),
        ("Mail handling support", None),
        ("Flexible plans", None),
    ]),
]

def hero_spotlight(products):
    pills = []
    cards = []
    for i, (label, img, points) in enumerate(SPOTLIGHT_SOLUTIONS):
        active = i == 0
        pills.append(
            '<button type="button" class="we-collage-pill'+(' is-active' if active else '')+'" '
            'data-collage-pill="'+str(i)+'" role="tab" aria-selected="'+("true" if active else "false")+'">'
            +esc(label)+'</button>'
        )
        items = ''.join(
            '<li>'+('<a href="'+esc(href)+'">'+esc(name)+'</a>' if href else esc(name))+'</li>'
            for name, href in points
        )
        cards.append(
            '<figure class="we-hero-collage-img'+(' is-active' if active else '')+'" '
            'data-collage-card="'+str(i)+'" data-stack-pos="'+str(i)+'">'
            '<img src="'+esc(img)+'" alt="" loading="'+("eager" if active else "lazy")+'" decoding="async">'
            '<div class="we-collage-card-overlay"><p class="we-collage-card-label">'+esc(label)+'</p>'
            '<ul class="we-collage-card-points">'+items+'</ul></div></figure>'
        )
    script = (
        "<script>(function(){"
        "var root=document.querySelector('.we-hero-collage');if(!root)return;"
        "var pills=Array.from(root.querySelectorAll('.we-collage-pill'));"
        "var cards=Array.from(root.querySelectorAll('.we-hero-collage-img'));"
        "var track=root.querySelector('.we-collage-pills');"
        "var indicator=root.querySelector('.we-collage-pill-indicator');"
        "var total=cards.length,active=0,timer=null;"
        "var reduced=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;"
        "function moveIndicator(){"
        "if(!indicator||!track)return;"
        "var btn=pills[active];if(!btn)return;"
        "var cRect=track.getBoundingClientRect(),bRect=btn.getBoundingClientRect();"
        "indicator.style.width=bRect.width+'px';"
        "indicator.style.transform='translateX('+(bRect.left-cRect.left)+'px)';"
        "}"
        "function apply(){"
        "pills.forEach(function(p,i){var on=i===active;p.classList.toggle('is-active',on);p.setAttribute('aria-selected',String(on));});"
        "cards.forEach(function(c,i){var pos=(i-active+total)%total;c.dataset.stackPos=String(pos);c.classList.toggle('is-active',pos===0);});"
        "moveIndicator();"
        "}"
        "function go(i){active=((i%total)+total)%total;apply();}"
        "function stop(){if(timer){clearInterval(timer);timer=null;}}"
        "function start(){if(reduced||timer)return;timer=setInterval(function(){go(active+1);},2000);}"
        "pills.forEach(function(p,i){p.addEventListener('click',function(){stop();go(i);});});"
        "window.addEventListener('resize',moveIndicator);"
        "requestAnimationFrame(apply);"
        "start();"
        "})();</script>"
    )
    return (
        '<div class="we-hero-collage">'
        '<div class="we-collage-pills" role="tablist" aria-label="Browse workspace solutions">'
        '<span class="we-collage-pill-indicator" aria-hidden="true"></span>'+''.join(pills)+'</div>'
        '<div class="we-collage-stack">'+''.join(cards)+'</div>'
        '</div>'+script
    )

def landing_hero(city, products, explore_href="#city-locations"):
    """Split hero: heading, description and CTAs in the left column; an
    auto-advancing pill nav and overlapping solution-card stack on the right."""
    name = city["name"]
    return ('<section id="city-hero" class="we-landing-hero we-split-hero"><div class="we-split-hero-row">'
            '<div class="we-landing-hero-copy">'
            '<h1>'+esc(city["headline"])+' <span class="red">'+esc(name)+'.</span></h1>'
            '<p class="we-landing-intro">'+esc(city["intro"])+'</p>'
            '<div class="we-city-actions"><a class="we-city-primary" href="'+esc(explore_href)+'">Explore Workspaces '+ARROW+'</a>'
            '<a class="we-city-secondary" href="#city-enquiry">Request a Callback</a></div></div>'
            + hero_spotlight(products) + '</div>'
            + landing_highlights(city) + '</section>')

def landing_highlights(city):
    # Run the same quadrant component transformation and animation as Managed Offices.
    highlights = '<div class="we-hl" id="managedHl" data-card-variant="text-heading">'+''.join(
        '<article class="we-hl__card"><div class="we-hl__art"><h3>'+esc(title)+'</h3></div><div class="we-hl__txt"><p>'+esc(description)+'</p></div></article>'
        for title, description, _ in city["highlights"])+'</div>'
    return '<section id="city-highlights" class="we-city-section" aria-label="Workspace highlights">'+quadrant_highlights(highlights,"category")+'</section>'

def landing_clientele(home_markup, moving=False):
    clientele = require(r'<div class="cl" aria-label="Clientele">[\s\S]*?</ul></div>', home_markup, "shared clientele").group(0)
    if moving:
        grid = require(r'<ul class="cl-logo-grid">[\s\S]*?</ul>', clientele, "clientele logo grid").group(0)
        duplicate = grid.replace('<ul ', '<ul aria-hidden="true" ', 1)
        clientele = clientele.replace(grid, '<div class="we-logo-viewport" tabindex="0" aria-label="Client logos; focus to pause movement"><div class="we-logo-track">'+grid+duplicate+'</div></div>', 1)
    return '<section id="city-clientele" class="we-city-section'+(' we-moving-clientele' if moving else '')+'" aria-label="Clientele">'+clientele+'</section>'

def landing_services(city, products, links=None):
    name = city["name"]
    links = links or {}
    parts = ['<section id="city-services" class="we-city-section"><div class="we-city-section-head"><h2>Find your kind of <span class="red">workspace.</span></h2><p>Explore workspace solutions in '+esc(name)+' and choose what works for your business.</p></div><div class="office-grid">']
    for index, (label, key) in enumerate(city["services"]):
        product = products[key]
        special = key == "Enterprise & GCC"
        classes = 'office-tile'+(' tile-3' if index==2 else '')+(' office-special' if special else '')
        media = '<div class="we-landing-enterprise"><h3>Enterprise &amp; GCC Solutions</h3><ul><li>Emergency office</li><li>Specialist office</li></ul></div>' if special else '<img src="'+esc(product["img"])+'" alt="" loading="lazy" decoding="async">'
        caption = "Explore enterprise solutions" if special else label
        parts.append('<a class="'+classes+'" href="'+esc(links.get(key,product["href"]))+'">'+media+'<span class="office-glass"><span class="we-office-shine" aria-hidden="true"></span><strong>'+esc(caption)+'</strong><span class="office-arrow" aria-hidden="true">'+OFFICE_ARROW+'</span></span></a>')
    return "".join(parts)+'</div></section>'

# Location-specific lead-magnet copy for the shared brochure banner, keyed by
# the city/country "name" value. Targets the location's own search terms
# (city/area names, "coworking", "managed office rent") instead of the
# generic homepage copy, and leads with the benefit of downloading.
GUIDE_COPY = {
    "Bangalore": {
        "heading": "Everything to check before you rent office space in <em>Bangalore.</em>",
        "bullets": [
            "Compare coworking and managed office rent across Bangalore",
            "Avoid hidden deposits and fit-out costs before you sign",
            "See what's included at Jayanagar, JP Nagar and Bannerghatta Road",
            "Get move-in timelines for South Bangalore workspaces",
        ],
    },
    "India": {
        "heading": "Everything to check before you rent office space in <em>India.</em>",
        "bullets": [
            "Compare coworking and managed office rent across India",
            "Avoid hidden deposits and fit-out costs before you sign",
            "See what's included at our Bangalore workspace locations",
            "Get move-in timelines for workspaces across India",
        ],
    },
    "the United Kingdom": {
        "heading": "Everything to check before you rent office space in <em>the United Kingdom.</em>",
        "bullets": [
            "Compare coworking and managed office rent in the UK",
            "Avoid hidden deposits and fit-out costs before you sign",
            "See what's included at our Birmingham workspace location",
            "Get move-in timelines for UK workspaces",
        ],
    },
}
GUIDE_DEFAULT_BULLETS = [
    "Avoid unexpected deposits and setup costs",
    "Plan your move-in and save setup time",
    "Understand what your monthly rent includes",
    "Choose flexible terms that suit your team",
]

def landing_guide(home_markup, city=None):
    brochure = require(r'<section\b(?=[^>]*\bid="find-fit")[^>]*>[\s\S]*?</section>', home_markup, "homepage brochure").group(0)
    if city is not None:
        copy = GUIDE_COPY.get(city["name"])
        if copy is None:
            raise SystemExit("City guide: no lead-magnet copy configured for "+city["name"])
        brochure, n = re.subn(r'Before signing up for an office, <em>check these first\.</em>', copy["heading"], brochure, count=1)
        if n != 1:
            raise AssertionError("City guide: expected exactly one headline to localise, found "+str(n))
        for before, after in zip(GUIDE_DEFAULT_BULLETS, copy["bullets"]):
            brochure, n = re.subn(r'<li>'+re.escape(before)+r'</li>', '<li>'+esc(after)+'</li>', brochure, count=1)
            if n != 1:
                raise AssertionError("City guide: expected exactly one bullet to localise for "+repr(before))
    return '<div id="city-guide" class="we-city-section">'+brochure+'</div>'

def landing_enquiry(name, city_name, source, enquiry_markup, home_markup, values, metrics, founder):
    # Reuse the exact shared form and existing EmlenLead submission handler.
    form = require(r'<form id="weDedicatedEnquiry"[^>]*>[\s\S]*?</form>', enquiry_markup, "shared enquiry form").group(0)
    # Match the compact commercial-page form; retain city and requirements payload.
    form, n = re.subn(r'<div class="we-field"><label for="dedicatedCity"[^>]*>[\s\S]*?</select></div>', '<input type="hidden" name="location" value="'+esc(city_name)+'">', form, count=1)
    if n != 1:
        raise AssertionError("city enquiry form: expected exactly one dedicatedCity select field to replace, found "+str(n))
    # This compact commercial-page form overrides the field's label text, so
    # strip its data-we-shared tag too - otherwise the live shared-modules
    # feed would patch it straight back to the generic "Office preference".
    form, n = re.subn(
        r'class="we-field field full"><label for="dedicatedSolution"(?:\s+data-we-shared="[^"]*")?>Office preference</label><select id="dedicatedSolution" name="workspaceType" required><option value=""></option>',
        'class="we-field field"><label for="dedicatedSolution">Workspace type</label><select id="dedicatedSolution" name="workspaceType"><option value=""></option>',
        form, count=1)
    if n != 1:
        raise AssertionError("city enquiry form: expected exactly one dedicatedSolution field to relabel, found "+str(n))
    form = form.replace('<option>Managed office</option>', '<option>Managed office</option><option>Private office</option>')
    from site_builder.components.forms import TEAM_OPTIONS, WORKSPACE_OPTIONS
    for field_id, choices in (("dedicatedTeam", TEAM_OPTIONS), ("dedicatedSolution", WORKSPACE_OPTIONS)):
        form = re.sub(r'(<select id="'+field_id+r'"[^>]*>)[\s\S]*?</select>', lambda m: m[1].replace(' required','')+'<option value=""></option>'+''.join('<option>'+esc(choice)+'</option>' for choice in choices)+'</select>', form, count=1)
    form = form.replace("Enquire about an office", "Enquire about a workspace").replace("Requirements (optional)", "Any specific requirements? (optional)")
    script = require(r'<script>\(function\(\)\{var f=document\.getElementById\(\x27weDedicatedEnquiry\x27\)[\s\S]*?</script>', enquiry_markup, "shared enquiry handler").group(0)
    script = script.replace("source:'dedicated-enquiry'", "source:'"+source+"'").replace("if(['Bangalore','Birmingham'].includes(query.get('city')))f.elements.location.value=query.get('city');", "")
    return '<section id="city-enquiry" class="we-city-section we-city-enquiry"><div class="we-city-trust"><h2>A workspace partner for <span class="red">your business growth.</span></h2><p class="we-shared-enquiry-intro">Move in to a fully managed office, scale at your pace and stay focused on your business.</p>'+values+metrics+founder+'</div>'+form+'</section>'+script

def landing_stories(home_markup):
    stories = require(r'<section\b(?=[^>]*\bid="stories")[^>]*>[\s\S]*?</section>', home_markup, "homepage testimonials").group(0)
    stories = stories.replace('class="tm-hd rv"', 'class="tm-hd"').replace('class="tq rv"', 'class="tq"')
    stories = stories.replace('<div class="tm-tr">', '<div class="tm-tr" tabindex="0" aria-label="Customer testimonials; focus to pause movement">', 1)
    return stories

def landing_faq(city):
    name = city["name"]
    return '<section id="city-faq" class="we-city-section we-city-faq"><div class="we-city-section-head"><h2>Before you <span class="red">decide.</span></h2><p>Frequently asked questions about workspaces in '+esc(name)+'.</p></div><div class="faq-list">'+''.join('<details class="faq-item"><summary>'+esc(q)+'<span aria-hidden="true" class="faq-toggle">+</span></summary><div class="faq-answer">'+esc(a)+'</div></details>' for q,a in city["faqs"])+'</div></section>'


def compose_city(city, products, location_cards, raw_property, home_markup, enquiry_markup, values, metrics, founder):
    name = city["name"]
    # Reuse the existing property page's approved landmarks and map queries;
    # no invented street addresses, distances or coordinates.
    loc_source = require(r"const locations=\[([\s\S]*?)\];", raw_property, "property location data").group(1)
    source_rows = re.findall(r"\{name:'([^']+)',img:'[^']*',address:'([^']+)',landmarks:\[([^\]]*)\],map:'([^']+)',exact:(true|false)\}", loc_source)
    data = {n: (address, re.findall(r"'([^']+)'", landmarks), query, exact == "true")
            for n, address, landmarks, query, exact in source_rows}
    parts = [landing_hero(city, products), landing_clientele(home_markup), landing_services(city, products)]
    parts.append('<section id="city-locations" class="we-city-section"><div class="we-city-section-head"><h2>Find us across <span class="red">South '+esc(name)+'.</span></h2><p>Choose a location to explore the workspace, nearby landmarks and map.</p></div><div class="we-city-location-tabs" role="group" aria-label="Choose a location">')
    rows = []
    for index, key in enumerate(city["locations"]):
        card = location_cards[key]
        code = html.unescape(require(r'<h3(?:\s[^>]*)?>(.*?)</h3>', card, key+" name").group(1))
        title = next((n for n in data if "location-"+n.lower().replace(" ", "-") == key), None)
        if title is None:
            raise SystemExit("City page: no matching location data for "+key)
        address = html.unescape(require(r'<p class="lk-a">(.*?)</p>', card, key+" address").group(1))
        img = require(r'<img\b[^>]*\bsrc="([^"]+)"', card, key+" photo").group(1)
        href = require(r'<a class="lk-c" href="([^"]+)"', card, key+" link").group(1)
        _, landmarks, query, exact = data[title]
        maps = "https://www.google.com/maps/search/?api=1&query="+quote(query)
        embed = "https://maps.google.com/maps?q="+quote(query)+"&z=14&output=embed"
        rows.append((title, address, img, href, landmarks, maps, embed, exact, code))
        parts.append('<button type="button" data-city-location="'+str(index)+'" aria-pressed="'+str(index==0).lower()+'" aria-controls="city-property-'+str(index)+'">'+esc(title)+'</button>')
    parts.append('</div><div class="we-city-location-layout"><div class="we-city-location-cards">')
    for i,(title,address,img,href,landmarks,maps,embed,exact,code) in enumerate(rows):
        parts.append('<article id="city-property-'+str(i)+'" class="we-city-property" data-map="'+esc(embed)+'" data-external="'+esc(maps)+'" data-name="'+esc(title)+'"'+(' hidden' if i else '')+'><img src="'+esc(img)+'" alt="'+esc(title)+' workspace" loading="lazy"><div class="we-city-property-copy"><span class="we-city-property-code">'+esc(code)+'</span><h3>'+esc(title)+'</h3><p>'+esc(address)+'</p><h4>Nearby landmarks</h4><ul>'+''.join('<li>'+esc(x)+'</li>' for x in landmarks)+'</ul>'+'<a class="we-city-primary" href="'+esc(href)+'">Explore workspace '+ARROW+'</a></div></article>')
    parts.append('</div><div class="we-city-map we-lc__mapcard"><iframe id="city-map-frame" title="Map showing '+esc(rows[0][0])+', '+esc(name)+'" src="'+esc(rows[0][6])+'" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe><div class="we-city-map-caption"><strong id="city-map-label">'+esc(rows[0][0])+'</strong><a id="city-map-external" href="'+esc(rows[0][5])+'" target="_blank" rel="noopener noreferrer">Open in Maps '+OUT+'</a></div></div></div></section>')
    parts.extend([landing_guide(home_markup, city), landing_enquiry(name,name,"city-"+city["slug"],enquiry_markup,home_markup,values,metrics,founder), landing_stories(home_markup), landing_faq(city)])
    parts.append("""<script>(function(){var root=document.getElementById('city-locations'),buttons=Array.from(root.querySelectorAll('[data-city-location]')),cards=Array.from(root.querySelectorAll('.we-city-property')),frame=document.getElementById('city-map-frame'),label=document.getElementById('city-map-label'),external=document.getElementById('city-map-external');function choose(i){buttons.forEach(function(b,j){b.setAttribute('aria-pressed',String(j===i));});cards.forEach(function(c,j){c.hidden=j!==i;});var c=cards[i];if(frame.getAttribute('src')!==c.dataset.map)frame.src=c.dataset.map;frame.title='Map showing '+c.dataset.name+', Bangalore';label.textContent=c.dataset.name;external.href=c.dataset.external;}buttons.forEach(function(b,i){b.addEventListener('click',function(){choose(i);});});})();</script>""")
    return "".join(parts)
