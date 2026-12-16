"""Reusable city landing-page composition, using the published property and service inventory."""
import html
import re
from pathlib import Path
from urllib.parse import quote
from shared_cards import quadrant_highlights
from managed_review import ARROW as OFFICE_ARROW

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
        ("Managed Office", "Managed Offices"), ("Private Office", "Private Offices"),
        ("Coworking Solutions", "Dedicated Desk"), ("Meeting Rooms", "Meeting Rooms"),
        ("Virtual Office", "Virtual Office"), ("Day Pass", "Day Pass"),
        ("Enterprise Solutions", "Enterprise & GCC"),
    ],
    "faqs": [
        ("Where are your workspaces in Bangalore?", "Explore our featured locations in Jayanagar, JP Nagar, Bannerghatta Road and Arekere. Use the location explorer above to compare the areas and contact our team to confirm the property address and availability."),
        ("What types of workspace can I enquire about?", "You can enquire about managed offices, private offices, coworking, meeting rooms, virtual offices, day passes and enterprise solutions. Options vary by property; our team can confirm what is available."),
        ("Can I book a workspace for just one day?", "Day passes and day office options are part of our workspace offering. Contact our team for current availability, inclusions and pricing."),
        ("What is included in a managed office?", "Managed office options are designed to reduce the work of setting up and operating an office. Furniture, facilities and other inclusions depend on the property and agreement. Ask for a quote that explains the inclusions."),
        ("Can I visit a workspace before deciding?", "Yes. Request a callback with your preferred location and team size so our team can help arrange a visit."),
        ("How do I get a price for an office in Bangalore?", "Use the enquiry form or contact our team with your preferred location, team size and workspace type. We can discuss a suitable option and confirm the applicable price and terms."),
    ],
}

# Shared landing sections used by city and country pages.
def landing_hero(city, image=None, photo_label=None, explore_href="#city-locations"):
    # Section 1B is inside the same illustrated hero, like Managed Offices.
    name = city["name"]
    artwork = (Path(__file__).resolve().parents[1] / "source" / "managed-office-split-illustration.html").read_text(encoding="utf-8")
    return '<section id="city-hero" class="we-landing-hero"><div class="we-landing-hero-copy"><p class="we-landing-eyebrow">Workspace by Emlen</p><h1>'+esc(city["headline"])+' <span class="red">'+esc(name)+'.</span></h1><p class="we-landing-intro">'+esc(city["intro"])+'</p><div class="we-city-actions"><a class="we-city-primary" href="'+esc(explore_href)+'">Explore Workspaces '+ARROW+'</a><a class="we-city-secondary" href="#city-enquiry">Request a Callback</a></div></div>'+artwork+landing_highlights(city)+'</section>'

def city_editorial_hero(city, location_cards):
    """Photo-led city masthead. Country pages retain the illustrated hero."""
    name = city["name"]
    photos = []
    for key in city["locations"][:2]:
        image = require(r'<img\b[^>]*\bsrc="([^"]+)"', location_cards[key], key+" hero photo").group(1)
        label = key.removeprefix("location-").replace("-", " ").title().replace("Jp ", "JP ")
        photos.append((image, label))
    locality_links = "".join('<a href="#city-locations" data-city-jump="'+str(i)+'">'+esc(key.removeprefix("location-").replace("-", " ").title().replace("Jp ", "JP "))+'</a>' for i,key in enumerate(city["locations"]))
    return (
        '<section id="city-hero" class="we-city-editorial" aria-label="Workspaces in '+esc(name)+'">'
        '<div class="we-city-editorial-grid"><div class="we-city-editorial-copy">'
        '<p class="we-city-editorial-kicker"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="M20 10c0 6-8 11-8 11S4 16 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.5"/></svg>South '+esc(name)+', India</p>'
        '<h1>'+esc(city["headline"])+' <span class="red">'+esc(name)+'.</span></h1>'
        '<p class="we-city-editorial-intro">'+esc(city["intro"])+'</p>'
        '<div class="we-city-actions"><a class="we-city-primary" href="#city-locations">Explore Workspaces '+ARROW+'</a><a class="we-city-secondary" href="#city-enquiry">Request a Callback</a></div>'
        '<div class="we-city-editorial-areas"><span>Explore our neighbourhoods</span><div>'+locality_links+'</div></div></div>'
        '<div class="we-city-editorial-photos"><figure class="we-city-editorial-photo is-main"><img src="'+esc(photos[0][0])+'" alt="'+esc(photos[0][1])+' workspace interior" fetchpriority="high" decoding="async"><figcaption><span>'+esc(photos[0][1])+'</span><a href="#city-locations" data-city-jump="0" aria-label="Explore '+esc(photos[0][1])+'">'+OUT+'</a></figcaption></figure>'
        '<figure class="we-city-editorial-photo is-side"><img src="'+esc(photos[1][0])+'" alt="'+esc(photos[1][1])+' workspace interior" decoding="async"><figcaption><span>'+esc(photos[1][1])+'</span></figcaption></figure>'
        '<div class="we-city-editorial-count"><strong>'+str(len(city["locations"]))+'</strong><span>Locations across<br>South '+esc(name)+'</span><a href="#city-locations" aria-label="Explore all '+esc(name)+' locations">'+ARROW+'</a></div>'
        '</div></div>'+landing_highlights(city)+'</section>'
    )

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

def landing_guide(home_markup):
    brochure = require(r'<section\b(?=[^>]*\bid="find-fit")[^>]*>[\s\S]*?</section>', home_markup, "homepage brochure").group(0)
    return '<div id="city-guide" class="we-city-section">'+brochure+'</div>'

def landing_enquiry(name, city_name, source, enquiry_markup, home_markup, values, metrics, founder):
    # Reuse the exact shared form and existing EmlenLead submission handler.
    form = require(r'<form id="weDedicatedEnquiry"[^>]*>[\s\S]*?</form>', enquiry_markup, "shared enquiry form").group(0)
    form = form.replace('Enquire about an office', 'Enquire about an office in '+name)
    # Match the compact commercial-page form; retain city and requirements payload.
    form = re.sub(r'<div class="we-field"><label for="dedicatedCity">[\s\S]*?</select></div>', '<input type="hidden" name="location" value="'+esc(city_name)+'">', form, count=1)
    form = re.sub(r'<div class="we-field field full"><label for="dedicatedRequirements">[\s\S]*?</textarea></div>', '<input type="hidden" name="requirements" value="">', form, count=1)
    form = form.replace('class="we-field field full"><label for="dedicatedSolution">Office preference</label><select id="dedicatedSolution" name="workspaceType" required><option value=""></option>', 'class="we-field field"><label for="dedicatedSolution">Office preference (optional)</label><select id="dedicatedSolution" name="workspaceType"><option value="Help me choose">Help me choose</option>')
    form = form.replace('<option>Managed office</option>', '<option>Managed office</option><option>Private office</option>')
    script = require(r'<script>\(function\(\)\{var f=document\.getElementById\(\x27weDedicatedEnquiry\x27\)[\s\S]*?</script>', enquiry_markup, "shared enquiry handler").group(0)
    script = script.replace("source:'dedicated-enquiry'", "source:'"+source+"'").replace("if(['Bangalore','Birmingham'].includes(query.get('city')))f.elements.location.value=query.get('city');", "")
    return '<section id="city-enquiry" class="we-city-section we-city-enquiry"><div class="we-city-trust"><h2>More than office space <span class="red">for your business.</span></h2><p>Move into a workspace that suits your team, with straightforward conversations and flexible options as your business grows.</p>'+values+metrics+founder+'</div>'+form+'</section>'+script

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
    parts = [city_editorial_hero(city, location_cards), landing_clientele(home_markup), landing_services(city, products)]
    parts.append('<section id="city-locations" class="we-city-section"><div class="we-city-section-head"><h2>Find us across <span class="red">South '+esc(name)+'.</span></h2><p>Choose a location to explore the workspace, nearby landmarks and map.</p></div><div class="we-city-location-tabs" role="group" aria-label="Choose a location">')
    rows = []
    for index, key in enumerate(city["locations"]):
        card = location_cards[key]
        code = html.unescape(require(r'<h3>(.*?)</h3>', card, key+" name").group(1))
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
        parts.append('<article id="city-property-'+str(i)+'" class="we-city-property" data-map="'+esc(embed)+'" data-external="'+esc(maps)+'" data-name="'+esc(title)+'"'+(' hidden' if i else '')+'><img src="'+esc(img)+'" alt="'+esc(title)+' workspace" loading="lazy"><div class="we-city-property-copy"><span class="we-city-property-code">'+esc(code)+'</span><h3>'+esc(title)+'</h3><p>'+esc(address)+'</p><h4>Nearby landmarks</h4><ul>'+''.join('<li>'+esc(x)+'</li>' for x in landmarks)+'</ul>'+('' if exact else '<small>Map shows the neighbourhood; confirm the exact address with our team.</small>')+'<a class="we-city-primary" href="'+esc(href)+'">Explore workspace '+ARROW+'</a></div></article>')
    parts.append('</div><div class="we-city-map we-lc__mapcard"><iframe id="city-map-frame" title="Map showing '+esc(rows[0][0])+', '+esc(name)+'" src="'+esc(rows[0][6])+'" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe><div class="we-city-map-caption"><strong id="city-map-label">'+esc(rows[0][0])+'</strong><a id="city-map-external" href="'+esc(rows[0][5])+'" target="_blank" rel="noopener noreferrer">Open in Maps '+OUT+'</a></div></div></div></section>')
    parts.extend([landing_guide(home_markup), landing_enquiry(name,name,"city-"+city["slug"],enquiry_markup,home_markup,values,metrics,founder), landing_stories(home_markup), landing_faq(city)])
    parts.append("""<script>(function(){var root=document.getElementById('city-locations'),buttons=Array.from(root.querySelectorAll('[data-city-location]')),cards=Array.from(root.querySelectorAll('.we-city-property')),frame=document.getElementById('city-map-frame'),label=document.getElementById('city-map-label'),external=document.getElementById('city-map-external');function choose(i){buttons.forEach(function(b,j){b.setAttribute('aria-pressed',String(j===i));});cards.forEach(function(c,j){c.hidden=j!==i;});var c=cards[i];if(frame.getAttribute('src')!==c.dataset.map)frame.src=c.dataset.map;frame.title='Map showing '+c.dataset.name+', Bangalore';label.textContent=c.dataset.name;external.href=c.dataset.external;}buttons.forEach(function(b,i){b.addEventListener('click',function(){choose(i);});});document.querySelectorAll('[data-city-jump]').forEach(function(a){a.addEventListener('click',function(){var i=Number(a.dataset.cityJump);if(cards[i])choose(i);});});})();</script>""")
    return "".join(parts)
