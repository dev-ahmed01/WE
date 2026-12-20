"""Category landing pages: an overview above a family of solution pages.

Composed entirely from already-approved shared sections -- the same
illustrated landing hero and quadrant highlights used on the Bangalore city
page and the Managed Office category page, the dedicated-solution cross-sell
tile styling, the real location directory, the founder-note enquiry form and
the homepage testimonials. No new illustrations or invented claims.

Only Coworking gets a new route here. Meeting Rooms, Virtual Office,
Enterprise & GCC and Day Office (On-Demand) already have their own dedicated
solution pages at exactly the URL a category overview would use, and those
pages already cross-link to their category siblings via the "Find the option
that fits your work" section -- see packages/site_builder/pages/solution.py.
Managed Offices keeps its existing, independently bespoke category page at
/managed-office/south-bangalore/, which this module does not touch.
"""
import re

from .city import esc, landing_hero, landing_highlights, landing_stories
from .solution import VALUE_PLUS, solution_locations, solution_enquiry, solution_faq
from .managed_office import ARROW as OFFICE_ARROW

CATEGORIES = [
    {
        "key": "coworking", "name": "Coworking", "url": "/coworking/",
        "query_interest": "Coworking",
        "intro": "Shared workspace built around how you actually work: a regular desk, a flexible access plan or a day pass, all within our managed coworking spaces.",
        "highlights": [
            ("Pick your own pace", "Choose a desk, an access plan or a day pass depending on how often you need a workspace.", '<path d="M12 8v4l3 3"/><circle cx="12" cy="12" r="9"/>'),
            ("Shared amenities included", "Internet, common areas and everyday facilities are included wherever you work from.", '<path d="M3 21h18M6 21V3h12v18M14 12h1"/>'),
            ("Room to grow", "Move to a private or team office at our managed locations as your needs change.", '<path d="M3 8h18m-4-4 4 4-4 4M21 16H3m4-4-4 4 4 4"/>'),
            ("South Bangalore locations", "Explore Jayanagar, JP Nagar, Bannerghatta Road and Arekere.", '<path d="M20 10c0 6-8 11-8 11S4 16 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.5"/>'),
        ],
        "services": [("Dedicated Desk", "Dedicated Desk"), ("Coworking Access Plans", "Coworking Access Plans"), ("Day Pass", "Day Pass")],
        "benefits": [
            ("No long-term lock-in", "Plans and passes structured around how often you actually need a workspace, not a fixed lease."),
            ("A professional environment", "Work alongside other professionals in a managed, well-maintained space."),
            ("Everyday amenities included", "Internet, common areas and facilities are included with every plan."),
            ("An upgrade path when you need it", "Move to a private or team office at the same locations as your business grows."),
        ],
        "faqs": [
            ("What's the difference between a dedicated desk, an access plan and a day pass?", "A dedicated desk is your own regular desk, an access plan is flexible recurring access structured around your schedule, and a day pass is for occasional, single-day use. Tell us how you work and we will recommend the right fit."),
            ("Can I switch between coworking options later?", "Yes. You can move between a dedicated desk, an access plan and a day pass, or upgrade to a private office, as your needs change."),
            ("Which locations offer coworking?", "Coworking is available across our South Bangalore locations. Contact our team to confirm current availability."),
            ("How do I get started with coworking?", "Use the enquiry form on this page or contact our team directly, and we will help you find the right coworking option."),
        ],
    },
]


def category_services(data, products):
    name = data["name"]
    parts = ['<section id="city-services" class="we-city-section" aria-label="'+esc(name)+' options"><div class="we-city-section-head"><h2>Explore '+esc(name)+' <span class="red">options.</span></h2><p>Choose the '+esc(name).lower()+' option that fits how your business works.</p></div><div class="office-grid">']
    for index, (label, key) in enumerate(data["services"]):
        product = products[key]
        classes = 'office-tile'+(' tile-3' if index == 2 else '')
        media = '<img src="'+esc(product["img"])+'" alt="" loading="lazy" decoding="async">'
        parts.append('<a class="'+classes+'" href="'+esc(product["href"])+'">'+media+'<span class="office-glass"><span class="we-office-shine" aria-hidden="true"></span><strong>'+esc(label)+'</strong><span class="office-arrow" aria-hidden="true">'+OFFICE_ARROW+'</span></span></a>')
    return "".join(parts)+'</div></section>'


def category_values(data):
    return ('<section id="category-values" class="we-enquiry-block" aria-labelledby="category-values-title">'
            '<h2 id="category-values-title">Why choose <span class="red">' + esc(data["name"]) + '.</span></h2>'
            '<div class="we-enquiry-values">' + ''.join(
                '<article class="we-enquiry-value">' + VALUE_PLUS + '<h3>' + esc(title) + '</h3><p>' + esc(copy) + '</p></article>'
                for title, copy in data["benefits"]) + '</div></section>')


def compose_category(data, products, location_cards, home_markup, enquiry_markup=None, values="", metrics="", founder=""):
    city = {"name": "spaces", "headline": data["name"], "intro": data["intro"], "highlights": data["highlights"]}
    hero = landing_hero(city, explore_href="#city-services").replace('href="#city-enquiry"', 'href="#solution-enquiry"', 1)
    parts = [
        hero,
        category_services(data, products),
        category_values(data),
        solution_locations(location_cards),
    ]
    if enquiry_markup:
        parts.append(solution_enquiry({"headline": data["name"]}, enquiry_markup, values, metrics, founder))
    parts.append(landing_stories(home_markup))
    parts.append(solution_faq({"headline": data["name"], "faqs": data["faqs"]}))
    return "".join(parts)
