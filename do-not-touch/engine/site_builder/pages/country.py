"""Country landing pages built from the existing city and managed-office components."""
import re
from urllib.parse import urlencode
from site_builder.pages.city import (BANGALORE, esc, require, landing_hero, landing_highlights,
                       landing_services, landing_guide, landing_clientele,
                       landing_enquiry, landing_faq, landing_stories, OFFICE_ARROW)

COUNTRIES = [
    {
        "slug":"india", "name":"India", "city":"Bangalore", "city_href":"/locations/bangalore/",
        "property":"location-jayanagar", "headline":"Flexible workspaces in",
        "intro":"Find a professional workspace in India, from a desk for the day to a fully managed office. Explore our Bangalore locations and choose a space that fits your business.",
        "presence":"Explore our workspaces in Bangalore, including Jayanagar, JP Nagar, Bannerghatta Road and Arekere.",
        "description":"Explore office space, coworking and flexible workspace solutions in India. Discover our Bangalore locations and request a tailored workspace quote.",
    },
    {
        "slug":"united-kingdom", "name":"the United Kingdom", "city":"Birmingham", "city_href":"/locations/?location=birmingham",
        "property":"location-birmingham", "headline":"Flexible workspaces in",
        "intro":"Explore flexible workspace options in the United Kingdom, starting with Birmingham. Tell us how your team works and our team will help you find a suitable space.",
        "presence":"Explore our Birmingham workspace presence and speak with our team about local options.",
        "description":"Explore workspace solutions in the United Kingdom. Discover our Birmingham location and enquire about office space, coworking and meeting rooms.",
    },
]

BENEFITS = [
    ("Workspace that fits your business",
     "Choose a space that reflects the way your team works, from a quiet desk to a dedicated office. Our team can help you compare the options available in your chosen location.",
     ["Options for individuals and teams","Private and shared workspace options","Solutions for growing businesses","Location-specific availability"]),
    ("Understand your workspace costs",
     "Compare inclusions, upfront costs and recurring charges before deciding. Ask our team for a tailored quote so you know what is included in your chosen workspace.",
     ["Clear information on inclusions","Compare plans and pricing","Discuss deposits and setup costs","Understand recurring charges"]),
    ("Flexibility as your needs evolve",
     "Your business needs may change. Discuss your team size, move-in plans and future requirements so we can help you find a workspace with suitable terms.",
     ["Discuss your preferred commitment","Workspace options for changing teams","Compare short- and longer-term needs","Review terms before signing"]),
    ("Focus on the way you work",
     "Tell us what your business needs, whether that means dedicated desks, meeting space, a professional address or a more tailored office. We will help you explore available solutions.",
     ["Private offices and workstations","Meeting and collaboration spaces","Discuss layout and facilities","Speak with our workspace team"]),
]

def country_config(country):
    name, city = country["name"], country["city"]
    return dict(country, services=BANGALORE["services"], highlights=[
        ("Workspace for every team", "Explore workspace options for individuals, small teams and growing organisations.", ""),
        ("Flexible ways to work", "Compare desks, offices and meeting spaces to suit your working needs.", ""),
        ("Connected business locations", "Discover our workspace presence in "+city+" and explore the local area.", ""),
        ("A team that supports you", "Speak with our team about availability, pricing and your workspace requirements.", ""),
    ], faqs=[
        ("Where can I find Workspace by Emlen in "+name+"?", "Our current listed city presence is "+city+". Explore the city link above for location information and contact our team to confirm availability."),
        ("What workspace solutions can I enquire about?", "Our catalogue includes managed offices, private offices, coworking, meeting rooms, virtual offices, day passes and enterprise solutions. Availability and inclusions vary by location."),
        ("How much does office space cost in "+name+"?", "Pricing depends on the workspace type, team size, location, inclusions and terms. Request a callback to discuss a tailored quote."),
        ("Can I arrange a workspace visit?", "Contact our team with your preferred location and workspace requirements so we can discuss arranging a visit."),
        ("Can I find a workspace for a single day?", "You can enquire about day passes and other short-term workspace options. Our team can confirm local availability and pricing."),
        ("How do I get started?", "Explore the city and workspace options, download our free office checklist, or complete the enquiry form to speak with our team."),
    ])

def landing_benefits(category_markup, name):
    section = require(r'<section\b(?=[^>]*\bid="benefits")[^>]*>[\s\S]*?</section>',category_markup,"managed-office benefits").group(0)
    section = re.sub(r'(<p class="section-intro">)[\s\S]*?</p>',lambda m:m[1]+"Explore the benefits of choosing a workspace in "+esc(name)+", with options built around your business needs.</p>",section,count=1)
    section = section.replace('href="#enquiry"', 'href="#city-enquiry"')
    i=0
    def update(m):
        nonlocal i
        title, description, points = BENEFITS[i]
        i += 1
        card=m[0]
        card=re.sub(r'aria-label="Benefit [^"]+"','aria-label="Benefit '+str(i)+': '+esc(title)+'"',card,count=1)
        card=re.sub(r'(<h3 class="bn-title">)[\s\S]*?</h3>',lambda x:x[1]+esc(title)+'</h3>',card,count=1)
        card=re.sub(r'(<p class="bn-text">)[\s\S]*?</p>',lambda x:x[1]+esc(description)+'</p>',card,count=1)
        card=re.sub(r'<ul class="bn-points">[\s\S]*?</ul>',lambda _: '<ul class="bn-points">'+''.join('<li>'+esc(p)+'</li>' for p in points)+'</ul>',card,count=1)
        card=re.sub(r'data-title="[^"]*"','data-title="'+esc(title)+'"',card,count=1)
        card=re.sub(r'alt="[^"]*"','alt="Workspace by Emlen illustrative workspace photograph"',card,count=1)
        return card
    section=re.sub(r'<article\b[^>]*class="bn-card[^"]*"[^>]*>[\s\S]*?</article>',update,section)
    if i != 4: raise SystemExit("Country benefits expected four shared cards")
    return section

def compose_country(country, products, location_cards, home_markup, enquiry_markup, values, metrics, founder, category_markup):
    country=country_config(country)
    name,city=country["name"],country["city"]
    property_card=location_cards[country["property"]]
    photo=re.search(r'<img\b[^>]*\bsrc="([^"]+)"',property_card)
    image=photo.group(1) if photo else ""
    if 'lk-image-frame--illustrative' in property_card and image:
        city_media=('<img src="'+esc(image)+'" alt="Illustrative office interior, not the confirmed Birmingham property" loading="lazy">'
                    '<span class="office-illustrative-label">Illustrative image</span>')
    elif image:
        city_media='<img src="'+esc(image)+'" alt="'+esc(city)+' workspace" loading="lazy">'
    else:
        city_media=require(r'<div class="lc-photo-placeholder"[^>]*>[\s\S]*?</div>',property_card,"country photo placeholder").group(0)
    hero=landing_hero(country, products)
    # Link UK enquiries locally rather than sending them to India-specific product pages.
    links={}
    if country["slug"]=="united-kingdom":
        for label,key in country["services"]:
            links[key]="/enquiry/?"+urlencode({"city":city,"interest":label})
    city_card='<section id="city-locations" class="we-city-section we-country-presence"><div class="we-city-section-head"><h2>Our city <span class="red">presence.</span></h2><p>'+esc(country["presence"])+'</p></div><div class="office-grid"><a class="office-tile" href="'+esc(country["city_href"])+'">'+city_media+'<span class="office-glass"><strong>'+esc(city)+'</strong><span class="office-arrow" aria-hidden="true">'+OFFICE_ARROW+'</span></span></a></div></section>'
    return "".join([
        hero,
        landing_services(country,products,links),
        city_card,
        landing_guide(home_markup, country),
        landing_benefits(category_markup,name),
        landing_clientele(home_markup, moving=True),
        landing_enquiry(name,city,"country-"+country["slug"],enquiry_markup,home_markup,values,metrics,founder),
        landing_stories(home_markup),
        landing_faq(country),
    ])

def component_styles(css, pattern, keyframe_pattern=None):
    """Retain the exact rules for the shared benefits component, including media queries.
    Avoid importing the entire category stylesheet and changing other landing sections."""
    css=re.sub(r'/\*[\s\S]*?\*/','',css)
    tokens=re.compile(r"""(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|[{}]""")
    def walk(source):
        result=[]
        start=0
        depth=0
        opening=0
        for token in tokens.finditer(source):
            if token[0]=='{':
                if depth==0: opening=token.start()
                depth+=1
            elif token[0]=='}':
                depth-=1
                if depth==0:
                    selector=source[start:opening].strip()
                    body=source[opening+1:token.start()]
                    start=token.end()
                    if selector.startswith(('@media','@supports','@layer')):
                        nested=walk(body)
                        if nested: result.append(selector+'{'+nested+'}')
                    elif selector.startswith(('@keyframes','@-webkit-keyframes')):
                        if keyframe_pattern is None or re.search(keyframe_pattern,selector): result.append(selector+'{'+body+'}')
                    elif re.search(pattern,selector):
                        # Keep only the benefit selectors in grouped rules.
                        # Complex :is() lists retain their full declaration.
                        result.append(selector+'{'+body+'}')
        return '\n'.join(result)
    return walk(css)

def benefit_styles(css):
    return component_styles(css,r'\.bn[-_]|#benefits\b|\.benefits-section\b')
