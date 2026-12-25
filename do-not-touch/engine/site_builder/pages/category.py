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
that fits your work" section -- see do-not-touch/source/site_builder/pages/solution.py.
Managed Offices keeps its existing, independently bespoke category page at
/managed-office/south-bangalore/, which this module does not touch.
"""
import re

from ..paths import SRC, ROOT, STATIC, DYNAMIC, PAGES, STATIC_PAGES, DB, OTHER
from .city import esc, landing_highlights, landing_stories
from .solution import (VALUE_PLUS, solution_hero, solution_consultation, solution_benefits_detail,
                        solution_steps, solution_locations, solution_enquiry, solution_faq)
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
        "detail_benefits": [
            ("Pick the pace that fits your work.", "Choose a dedicated desk, a flexible access plan or a day pass depending on how often you need a workspace.",
             ["A dedicated desk for regular use", "A flexible access plan for changing schedules", "A day pass for occasional, single-day use", "Switch between options as your needs change"]),
            ("Work alongside other professionals.", "Shared amenities and a managed, well-maintained space are included wherever you work from.",
             ["Internet and common areas included", "A professional, managed environment", "Everyday facilities included with every plan", "Consistent experience across locations"]),
            ("No long-term lock-in.", "Plans and passes are structured around how often you actually need a workspace, not a fixed lease.",
             ["No fixed long-term lease required", "Plans matched to your actual usage", "Flexibility to adjust as you grow", "Straightforward terms, no hidden lock-in"]),
            ("Room to grow when you need it.", "Move to a private or team office at our managed locations as your business grows.",
             ["Upgrade path to a private office", "Same locations as you scale", "Move to a team office when needed", "A managed transition handled by our team"]),
        ],
        "steps": [
            ("Tell us your requirement", "Share how often you need a workspace and your preferred location."),
            ("We get you the best offer", "We recommend the dedicated desk, access plan or day pass that fits how you work."),
            ("Move into your coworking space", "Finalise the details and start using your coworking space."),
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
    """Mirrors One-Person Office's section order, same as the solution
    pages: rich hero (with offer ticket) -> why-it-works highlights ->
    the category's own service options -> consultation -> benefits rows
    (scroll-reveal) -> how-it-works steps -> locations -> enquiry ->
    testimonials -> FAQ. category_values (the separate "Why choose X" card
    grid) duplicated the highlights section and is dropped, matching the
    solution pages."""
    page = dict(data, key=data["key"], headline=data["name"], url=data["url"])
    hero_product = products[data["services"][0][1]]
    parts = [
        solution_hero(page, hero_product),
        landing_highlights({"highlights": [(t, d, None) for t, d, _icon in data["highlights"]]}),
        category_services(data, products),
        solution_consultation(page),
        solution_benefits_detail(page),
        solution_steps(page),
        solution_locations(location_cards),
    ]
    if enquiry_markup:
        parts.append(solution_enquiry({"headline": data["name"]}, enquiry_markup, values, metrics, founder))
    parts.append(landing_stories(home_markup))
    parts.append(solution_faq({"headline": data["name"], "faqs": data["faqs"]}))
    parts.append('<script>' + (PAGES / "solution/content/rich-hero.js").read_text(encoding="utf-8") + '</script>')
    parts.append('<script>' + (PAGES / "solution/content/benefits-reveal.js").read_text(encoding="utf-8") + '</script>')
    return "".join(parts)
