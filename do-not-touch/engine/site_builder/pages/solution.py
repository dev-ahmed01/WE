"""Dedicated solution landing pages, composed entirely from already-approved
shared sections (property-detail hero, quadrant highlights, enquiry value
cards, the real location directory and client testimonials), PLUS the richer
sections approved for the One-Person Office page (detailed benefit rows,
consultation banner, "how it works" steps with illustration, cross-sell
option cards, and the founder-note enquiry form) -- extended here to every
other solution page so they match One-Person Office's depth. No new
illustrations, photos or invented claims: every reused fragment already
ships on the homepage, Enquiry, One-Person Office, City or Managed Offices
pages.
"""
import json
import re
from urllib.parse import quote

from ..paths import SRC, ROOT, STATIC, DYNAMIC, PAGES, STATIC_PAGES, DB, OTHER
from .city import esc, landing_highlights, landing_stories

VALUE_PLUS = ('<svg class="we-value-plus" viewBox="0 0 48 48" aria-hidden="true" focusable="false">'
              '<line class="we-q-horizontal" x1="3" y1="24" x2="45" y2="24"/>'
              '<line class="we-q-vertical" x1="24" y1="3" x2="24" y2="45"/></svg>')

ARROW = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
         'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14m-6-6 6 6-6 6"/></svg>')

# The four real interior photos used in the approved One-Person Office
# "A workspace that works around you" benefits section. Reused verbatim
# (same files, same alt text) across every solution page -- no new photos.
BENEFIT_PHOTOS = [
    ("/assets/img/img-58b92861.jpg", "A warm, fully furnished private office with desk, laptop and chair"),
    ("/assets/img/a-quiet-private-office-workspace-with-desk-and-g-07f0d268.jpg", "A quiet private office workspace with desk and glass partition"),
    ("/assets/img/a-tidy-serviced-office-interior-with-desk-chair--2d11a7d7.jpg", "A tidy serviced office interior with desk, chair and plant"),
    ("/assets/img/furnished-small-team-office-with-desk-and-chairs-32edef95.jpg", "A premium glass-enclosed office meeting area with modern furnishings"),
]

# Full product catalogue (same source as the homepage "Find your kind of
# workspace" grid), used here only to pick real, already-approved cross-sell
# cards -- same names, descriptions and photos that already ship elsewhere.
SOLUTION_GROUPS = json.loads((DB / "solutions.json").read_text(encoding="utf-8"))


def _group_for(name):
    for group in SOLUTION_GROUPS:
        if any(p["name"] == name for p in group["products"]):
            return group
    return None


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


# One entry per dedicated-route solution. `key` matches the CMS live-publication
# catalogue key (dashboard-we `apps/api/app/live_publication.py`). `name` must
# match the product name in `source/data/solutions.json` exactly.
SOLUTIONS = [
    {
        "key": "private-office", "name": "Private Offices", "url": "/managed-office/private-office/",
        "headline": "Private Offices", "query_interest": "Private Offices",
        "intro": "Dedicated offices, ready to move in. A private office gives your team a defined, lockable space within our managed office locations, with furniture and shared amenities included.",
        "highlights": [
            ("Ready to move in", "Fully furnished private offices, set up so your team can start work without building out a separate office."),
            ("Your own space", "A lockable, dedicated office for your team, separate from shared coworking areas."),
            ("Flexible team sizes", "Office sizes to suit a range of team sizes, with the option to scale as your team grows."),
            ("Managed for you", "Facilities, maintenance and day-to-day office management are handled by our team."),
        ],
        "benefits": [
            ("Furnished and ready", "Move in to a fully furnished office with desks, seating and essential office infrastructure already in place."),
            ("Flexible terms", "Choose a plan and commitment that suits your business, with the option to scale your space as you grow."),
            ("On-site support", "Our on-site team handles facilities and day-to-day office management."),
            ("Prime locations", "Private offices are available across our South Bangalore locations."),
        ],
        "detail_benefits": [
            ("Move in without the setup work.", "Skip the hassle of fitting out an office. Step into a fully furnished private office and get your team working from day one.",
             ["Furnished desks, seating and essential infrastructure", "No furniture sourcing or fit-out hassles", "Internet and utilities already arranged", "Ready for your team from day one"]),
            ("Your own space, separate from shared areas.", "A lockable, dedicated office that is yours alone, away from the shared coworking floor.",
             ["A private, lockable office", "Separate from shared coworking areas", "A professional setting for client meetings and calls", "Freedom to work the way your team prefers"]),
            ("We take care of the everyday.", "Facilities, maintenance and day-to-day office management are handled by our team, so you can focus on your business.",
             ["Facilities and maintenance covered", "Cleaning and upkeep handled for you", "On-site support when you need it", "Less time spent on office admin"]),
            ("Sized and scaled to how you grow.", "Choose an office sized for your team today, with the option to move to a larger space as you grow.",
             ["Office sizes to suit a range of team sizes", "Move to a larger office as your team expands", "Flexible terms and commitments", "Available across our South Bangalore locations"]),
        ],
        "steps": [
            ("Tell us your requirement", "Share your team size, preferred location and move-in timeline."),
            ("We get you the best offer", "We shortlist suitable private offices and recommend the most relevant plan for your needs."),
            ("Move into your office space", "Finalise the details and settle into your private office."),
        ],
        "faqs": [
            ("What is included in a private office?", "A private office includes furniture and access to shared facilities at the property. Exact inclusions vary by location; ask our team for a detailed quote."),
            ("Can I choose the size of my private office?", "Yes. Private offices are available in a range of sizes. Tell us your team size and we will recommend a suitable option."),
            ("Which locations offer private offices?", "Private offices are available across our South Bangalore locations. Contact our team to confirm current availability."),
            ("How do I enquire about a private office?", "Use the enquiry form on this page or contact our team directly, and we will help you find a suitable private office."),
        ],
    },
    {
        "key": "small-team-office", "name": "Small Team Office", "url": "/managed-office/small-team-office/",
        "headline": "Small Team Office", "query_interest": "Small Team Office",
        "intro": "A dedicated base for your team. A managed office sized for small teams, with furniture, facilities and day-to-day management included.",
        "highlights": [
            ("Built for small teams", "An office designed around the needs of a small, growing team."),
            ("Fully furnished", "Move in to a ready-to-use office with desks, seating and meeting space."),
            ("Room to grow", "Upgrade to a larger office as your team expands, without changing locations."),
            ("Everyday essentials included", "Internet, facilities and office upkeep are handled by our team."),
        ],
        "benefits": [
            ("Dedicated office", "A private, lockable office exclusively for your team."),
            ("Flexible commitments", "Choose a plan that matches how your business is growing."),
            ("On-site support", "Our team manages facilities so you can focus on your business."),
            ("Convenient locations", "Available across our South Bangalore properties."),
        ],
        "detail_benefits": [
            ("Move in without the setup work.", "Step into a fully furnished office sized for a small team, with desks, seating and meeting space ready to use.",
             ["Fully furnished workspace from day one", "No furniture sourcing or fit-out hassles", "Desks and meeting space already arranged", "Internet and facilities set up for you"]),
            ("A dedicated office for your team.", "A private, lockable office exclusively for your team, separate from shared coworking areas.",
             ["A dedicated office for your team alone", "Separate from shared coworking floors", "Comfortable space for team discussions", "A professional setting for your business"]),
            ("We handle the everyday running of the office.", "Office upkeep, facilities and day-to-day management are taken care of, so your team can focus on work.",
             ["Facilities and maintenance covered", "Internet and utility arrangements included", "Assistance when you need it", "Less day-to-day office administration"]),
            ("Room to grow, without moving locations.", "Upgrade to a larger office within our locations as your team expands.",
             ["Upgrade to a larger office as you grow", "Stay within the same location", "Flexible plans that match your pace", "Available across our South Bangalore properties"]),
        ],
        "steps": [
            ("Tell us your requirement", "Share your team size, preferred location and move-in timeline."),
            ("We get you the best offer", "We shortlist suitable small team offices and recommend the most relevant plan for your needs."),
            ("Move into your office space", "Finalise the details and settle your team into the office."),
        ],
        "faqs": [
            ("How many people does a small team office suit?", "Small team offices are suited to small, growing teams. Tell us your team size and we will recommend a suitable office."),
            ("Can I upgrade to a larger office later?", "Yes. You can move to a larger office within our locations as your team grows."),
            ("What is included?", "Furniture, facilities and day-to-day office management are included. Ask our team for a detailed quote."),
            ("How do I enquire about a small team office?", "Use the enquiry form on this page or contact our team directly."),
        ],
    },
    {
        "key": "large-team-office", "name": "Large Team Office", "url": "/managed-office/large-team-office/",
        "headline": "Large Team Office", "query_interest": "Large Team Office",
        "intro": "Room for growing teams. A larger managed office designed for established teams that need more space and privacy.",
        "highlights": [
            ("Space for larger teams", "An office sized for established teams, with room for desks and dedicated meeting space."),
            ("Dedicated meeting areas", "Space set aside for team discussions, separate from individual workstations."),
            ("Scalable as you grow", "Move to a larger configuration within our locations as your headcount changes."),
            ("Fully managed facilities", "Our team looks after maintenance and day-to-day office management."),
        ],
        "benefits": [
            ("More space, one office", "A single dedicated office sized for your full team."),
            ("Flexible terms", "Commitments structured around how your business is growing."),
            ("On-site support", "Facilities and office management handled by our team."),
            ("South Bangalore locations", "Available across our managed office properties."),
        ],
        "detail_benefits": [
            ("Space built for an established team.", "A single office sized for your full headcount, with room for desks and dedicated meeting space.",
             ["Office sized for larger, established teams", "Room for desks and breakout space", "Dedicated meeting areas included", "Fully furnished from day one"]),
            ("A quieter, more private setting.", "A dedicated office that keeps your team together and away from shared coworking floors.",
             ["A private, lockable office for your whole team", "Separate from shared coworking areas", "Space for focused work and client meetings", "A professional base for your business"]),
            ("We handle the everyday running of the office.", "Facilities, maintenance and day-to-day office management are handled by our team.",
             ["Facilities and maintenance covered", "Internet and utility arrangements included", "On-site support when you need it", "Less time spent on office admin"]),
            ("Scalable as your headcount changes.", "Move to a larger configuration within our locations as your team keeps growing.",
             ["Move to a larger configuration as you grow", "Stay within the same South Bangalore locations", "Flexible terms structured around your growth", "A dedicated point of contact for changes"]),
        ],
        "steps": [
            ("Tell us your requirement", "Share your headcount, preferred location and move-in timeline."),
            ("We get you the best offer", "We shortlist suitable large team configurations and recommend the most relevant plan."),
            ("Move into your office space", "Finalise the details and settle your team into the office."),
        ],
        "faqs": [
            ("How large a team can this office support?", "Large team offices are sized for established teams; tell us your headcount and we will recommend a suitable configuration."),
            ("Can we include dedicated meeting space?", "Yes. Large team offices can include dedicated meeting areas; ask our team about current layouts."),
            ("What is included in the office?", "Furniture, facilities and day-to-day management are included. Ask our team for a detailed quote."),
            ("How do I enquire about a large team office?", "Use the enquiry form on this page or contact our team directly."),
        ],
    },
    {
        "key": "full-floor-office", "name": "Full Floor Office", "url": "/managed-office/full-floor-office/",
        "headline": "Full Floor Office", "query_interest": "Full Floor Office",
        "intro": "A dedicated floor for larger teams. Take an entire floor as your own managed office, with the privacy and scale larger organisations need.",
        "highlights": [
            ("An entire floor to yourselves", "A dedicated floor, separate from shared coworking and other tenants."),
            ("Custom layout options", "Discuss how the floor is divided between workstations, meeting rooms and breakout space."),
            ("Dedicated facilities", "Office upkeep and facilities for the floor are managed by our team."),
            ("Built for larger organisations", "Suited to organisations that have outgrown a standard managed office."),
        ],
        "benefits": [
            ("Full privacy", "An entire floor dedicated to your organisation."),
            ("Flexible configuration", "Discuss your preferred layout with our team."),
            ("On-site support", "Our team manages facilities for the floor."),
            ("South Bangalore locations", "Available across our managed office properties, subject to availability."),
        ],
        "detail_benefits": [
            ("An entire floor, built around you.", "A dedicated floor separate from shared coworking areas and other tenants, scaled for a larger organisation.",
             ["A full floor dedicated to your organisation", "Separate from shared coworking and other tenants", "Room for workstations, meeting rooms and breakout space", "Built for organisations that have outgrown a standard office"]),
            ("A layout shaped around your teams.", "Discuss how the floor is divided between workstations, meeting rooms and breakout areas.",
             ["Custom layout options for workstations and teams", "Dedicated meeting rooms within the floor", "Breakout and collaboration space", "Discussed and planned with our team"]),
            ("We handle the everyday running of the floor.", "Office upkeep and facilities for the entire floor are managed by our team.",
             ["Facilities and maintenance covered", "Cleaning and upkeep for the whole floor", "On-site support when you need it", "Less time spent on office admin"]),
            ("Terms shaped around your organisation.", "Flexible configuration and commitments discussed directly with our team, so the floor fits how your organisation actually works.",
             ["Flexible configuration options", "Terms structured around your organisation", "A dedicated point of contact for planning", "Available across our managed office properties"]),
        ],
        "steps": [
            ("Tell us your requirement", "Share your organisation's size, preferred location and move-in timeline."),
            ("We get you the best offer", "We confirm availability and recommend a suitable floor configuration for your team."),
            ("Move into your office space", "Finalise the layout and settle your organisation into the floor."),
        ],
        "faqs": [
            ("Which properties offer full floor offices?", "Availability depends on the property; contact our team to confirm what is currently available."),
            ("Can the floor layout be customised?", "Discuss your requirements with our team, and we will confirm what can be accommodated."),
            ("What is included?", "Facilities and day-to-day management for the floor are included. Ask our team for a detailed quote."),
            ("How do I enquire about a full floor office?", "Use the enquiry form on this page or contact our team directly."),
        ],
    },
    {
        "key": "day-office", "name": "Day Office", "url": "/managed-office/day-office/",
        "headline": "Day Office", "query_interest": "Day Office",
        "intro": "A private office for the day. Book a fully furnished private office for a single day, without a long-term commitment.",
        "highlights": [
            ("Book by the day", "A private office for the day, with no long-term agreement required."),
            ("No long-term commitment", "Pay for the day you need, rather than a fixed-term lease."),
            ("Fully furnished", "A ready-to-use office with desks, seating and essential facilities."),
            ("Available across our locations", "Book a day office at any of our South Bangalore properties, subject to availability."),
        ],
        "benefits": [
            ("Work privately for the day", "A lockable, private office for focused work or client meetings."),
            ("Simple to book", "Tell us the date and location, and our team will confirm availability."),
            ("Everyday facilities included", "Internet and essential office facilities are included."),
            ("Convenient locations", "Choose from our South Bangalore properties."),
        ],
        "detail_benefits": [
            ("Book an office for just the day you need.", "A fully furnished private office for a single day, with no long-term agreement required.",
             ["A private office booked by the day", "No long-term lease or commitment", "Fully furnished and ready to use", "Pay only for the day you need"]),
            ("A private, lockable space for focus.", "A quiet, dedicated office for focused work, calls or client meetings away from shared areas.",
             ["A private, lockable office for the day", "Away from shared coworking floors", "Comfortable space for client meetings", "A professional setting for important calls"]),
            ("Everyday facilities, already arranged.", "Internet and essential office facilities are included for the day, with nothing to set up yourself.",
             ["Internet already arranged", "Essential office facilities included", "Desk and seating ready to use", "Assistance from our on-site team when you need it"]),
            ("Simple to book, wherever you need it.", "Tell us the date and location, and our team will confirm availability across our properties.",
             ["Simple booking by date and location", "Available across our South Bangalore properties", "Confirmed directly by our team", "Flexible if your plans change"]),
        ],
        "steps": [
            ("Tell us your requirement", "Share your preferred date and location."),
            ("We get you the best offer", "Our team confirms availability and the office best suited to your plans."),
            ("Move into your office space", "Arrive and settle into your furnished day office."),
        ],
        "faqs": [
            ("How do I book a day office?", "Use the enquiry form on this page with your preferred date and location, and our team will confirm availability."),
            ("Can I book for just a few hours?", "Day offices are generally booked by the day; ask our team about shorter bookings."),
            ("What is included?", "Furniture and essential office facilities are included. Ask our team for a detailed quote."),
            ("Which locations offer day offices?", "Day offices are available across our South Bangalore properties, subject to availability."),
        ],
    },
    {
        "key": "enterprise-gcc", "name": "Enterprise & GCC", "url": "/managed-office/enterprise-gcc/",
        "headline": "Enterprise & GCC Solutions", "query_interest": "Enterprise & GCC",
        "intro": "Tailored options for larger organisations. Enterprise and Global Capability Centre solutions designed around your organisation's requirements.",
        "highlights": [
            ("Tailored to your organisation", "A workspace solution scoped around your organisation's size, structure and timeline."),
            ("Dedicated facilities", "Space and facilities dedicated to your organisation."),
            ("Scalable across locations", "Discuss requirements that span one or several of our properties."),
            ("A dedicated point of contact", "Work with our team throughout planning and setup."),
        ],
        "benefits": [
            ("Built around your requirements", "A workspace scoped to your organisation's structure and timeline."),
            ("Dedicated support", "A dedicated point of contact for planning and day-to-day questions."),
            ("Facilities included", "Office upkeep and facilities management are included."),
            ("South Bangalore locations", "Available across our managed office properties."),
        ],
        "detail_benefits": [
            ("Scoped around your organisation.", "A workspace solution planned around your organisation's size, structure and timeline, not a fixed template.",
             ["Scoped to your organisation's size and structure", "Planning built around your timeline", "Discussed directly with our team", "Suited to enterprise and GCC requirements"]),
            ("Dedicated space and facilities.", "Space and facilities set aside for your organisation, with the privacy a larger setup needs.",
             ["Dedicated space for your organisation", "Facilities arranged for your requirements", "A professional setting for your teams", "Privacy away from shared coworking areas"]),
            ("A dedicated point of contact throughout.", "Work with one point of contact through planning, setup and the everyday running of your workspace.",
             ["A dedicated contact for planning", "Support through setup and onboarding", "Assistance with day-to-day questions", "Facilities and maintenance managed for you"]),
            ("Scalable across one or more locations.", "Discuss requirements that span a single property or several of our South Bangalore locations.",
             ["Options across one or several properties", "Scalable as your organisation grows", "Flexible terms structured around you", "Available across our managed office locations"]),
        ],
        "steps": [
            ("Tell us your requirement", "Share your organisation's structure, size and planning timeline."),
            ("We get you the best offer", "Our team scopes a suitable Enterprise or GCC solution and recommends next steps."),
            ("Move into your office space", "Finalise the plan and settle your organisation into the workspace."),
        ],
        "faqs": [
            ("What counts as an Enterprise or GCC requirement?", "Enterprise and GCC solutions suit organisations needing a larger, tailored workspace, often with a longer planning timeline. Tell us your requirements and our team will advise."),
            ("Can this span more than one property?", "Discuss your requirements with our team, who can advise on options across our South Bangalore locations."),
            ("What is included?", "Facilities and day-to-day management are included; exact inclusions are agreed with our team based on your requirements."),
            ("How do I start an Enterprise or GCC enquiry?", "Use the enquiry form on this page or contact our team directly to discuss your organisation's requirements."),
        ],
    },
    {
        "key": "dedicated-desk", "name": "Dedicated Desk", "url": "/coworking/dedicated-desk/",
        "headline": "Dedicated Desk", "query_interest": "Dedicated Desk",
        "intro": "Your regular desk in a shared workspace. A dedicated desk gives you a consistent place to work within our coworking spaces.",
        "highlights": [
            ("Your own desk", "A consistent desk that is yours alone, within a shared coworking space."),
            ("Access to shared facilities", "Use of coworking amenities, meeting areas and common spaces."),
            ("Flexible plans", "Choose a plan that matches how often you need a workspace."),
            ("A professional environment", "Work alongside other professionals in a managed coworking space."),
        ],
        "benefits": [
            ("Consistency", "The same desk each time you come in, rather than hot-desking."),
            ("Shared amenities included", "Access to coworking facilities and common areas."),
            ("Flexible terms", "Plans suited to individuals and small teams."),
            ("South Bangalore locations", "Available across our coworking spaces."),
        ],
        "detail_benefits": [
            ("The same desk, every time.", "A consistent desk that is yours alone within the coworking space, rather than finding a new spot each visit.",
             ["Your own regular desk", "No hot-desking or searching for a spot", "A familiar, consistent place to work", "Within a professional coworking space"]),
            ("Access to the whole coworking space.", "Use of coworking amenities, meeting areas and common spaces alongside your desk.",
             ["Access to coworking facilities and common areas", "Use of meeting areas when you need them", "Internet and everyday amenities included", "A professional environment to work in"]),
            ("Plans that match how you work.", "Choose a plan structured around how often you actually need a workspace.",
             ["Plans suited to individuals and small teams", "Structured around your actual usage", "Simple to adjust as your needs change", "Transparent, straightforward pricing"]),
            ("Room to move up when you're ready.", "Move to a private or team office at our managed locations as your needs change.",
             ["Upgrade path to a private office", "Stay within the same location", "No disruption to your routine", "Available across our coworking spaces"]),
        ],
        "steps": [
            ("Tell us your requirement", "Share your preferred location and how often you'll need a desk."),
            ("We get you the best offer", "We recommend a dedicated desk plan that matches your schedule."),
            ("Move into your office space", "Settle into your regular desk and the coworking space around it."),
        ],
        "faqs": [
            ("What is the difference between a dedicated desk and a day pass?", "A dedicated desk is your own regular desk within the coworking space, while a day pass is for occasional, single-day use."),
            ("What is included with a dedicated desk?", "Access to coworking facilities and common areas is included. Ask our team for a detailed quote."),
            ("Can I upgrade to a private office later?", "Yes. You can move to a private or team office at our managed locations as your needs change."),
            ("How do I enquire about a dedicated desk?", "Use the enquiry form on this page or contact our team directly."),
        ],
    },
    {
        "key": "coworking-access-plans", "name": "Coworking Access Plans", "url": "/coworking/access-plans/",
        "headline": "Coworking Access Plans", "query_interest": "Coworking Access Plans",
        "intro": "Flexible access for changing schedules. Choose a coworking access plan that matches how often you need a workspace.",
        "highlights": [
            ("Plans for every schedule", "Access options to suit occasional, part-time or regular use."),
            ("Access to coworking spaces", "Use of our coworking locations within your chosen plan."),
            ("Upgrade or downgrade anytime", "Change your plan as your workspace needs change."),
            ("Simple, transparent plans", "Ask our team for current plan options and pricing."),
        ],
        "benefits": [
            ("Pay for what you need", "Plans structured around how often you actually use a workspace."),
            ("Access to shared facilities", "Coworking amenities and common areas included in your plan."),
            ("Flexible to change", "Move between plans as your schedule changes."),
            ("South Bangalore locations", "Available across our coworking spaces."),
        ],
        "detail_benefits": [
            ("A plan for your actual schedule.", "Access options structured around occasional, part-time or regular use, not a one-size-fits-all membership.",
             ["Plans for occasional, part-time or regular use", "Structured around how you actually work", "No paying for access you won't use", "Simple, transparent plan options"]),
            ("Access across our coworking spaces.", "Use of coworking amenities, common areas and facilities within your chosen plan.",
             ["Access to coworking facilities and common areas", "Use of our South Bangalore coworking spaces", "Internet and everyday amenities included", "A professional environment to work in"]),
            ("Change your plan as you need to.", "Move between plans as your schedule or workspace needs change, without a long commitment.",
             ["Upgrade or downgrade anytime", "No long-term lock-in", "Adjust as your schedule changes", "Straightforward to manage with our team"]),
            ("Support when you need it.", "Our team is on hand to help with plan changes and everyday questions.",
             ["Assistance from our on-site team", "Simple plan changes when you need them", "Clear, transparent pricing", "Available across our coworking spaces"]),
        ],
        "steps": [
            ("Tell us your requirement", "Share how often you need access and your preferred location."),
            ("We get you the best offer", "We recommend an access plan that matches your schedule."),
            ("Move into your office space", "Start using your coworking access plan at your chosen location."),
        ],
        "faqs": [
            ("What access plans are available?", "Plans vary by how often you need access; contact our team for current options and pricing."),
            ("Can I change my plan later?", "Yes. You can move to a different access plan as your requirements change."),
            ("What is included in an access plan?", "Access to coworking facilities and common areas is included. Ask our team for a detailed quote."),
            ("How do I sign up for an access plan?", "Use the enquiry form on this page or contact our team directly."),
        ],
    },
    {
        "key": "day-pass", "name": "Day Pass", "url": "/coworking/day-pass/",
        "headline": "Day Pass", "query_interest": "Day Pass",
        "intro": "A professional workspace for the day. Use a day pass to work from one of our coworking spaces whenever you need it.",
        "highlights": [
            ("Work for a day, no commitment", "A single day's access to a coworking space, with no ongoing plan required."),
            ("Access to coworking amenities", "Use of common areas and facilities for the day."),
            ("Available across our locations", "Book a day pass at any of our South Bangalore coworking spaces."),
            ("Simple to book", "Tell us the date and location, and our team will confirm availability."),
        ],
        "benefits": [
            ("No long-term commitment", "Pay for the day you need, rather than a recurring plan."),
            ("Professional setting", "A managed coworking environment, away from home or a cafe."),
            ("Facilities included", "Access to shared amenities for the day."),
            ("South Bangalore locations", "Available across our coworking spaces, subject to availability."),
        ],
        "detail_benefits": [
            ("Work for a day, with nothing to commit to.", "A single day's access to a coworking space whenever you need it, with no recurring plan.",
             ["A day's access with no ongoing commitment", "Pay only for the day you need", "Simple, occasional use", "Book whenever it suits you"]),
            ("A professional space away from home.", "A managed coworking environment set up for focused work, away from the distractions of home or a cafe.",
             ["A professional, managed environment", "Away from the distractions of home", "Comfortable space for calls and work", "A consistent, reliable place to work"]),
            ("Everyday facilities for the day.", "Access to shared amenities and common areas for the duration of your day pass.",
             ["Internet and shared amenities included", "Access to common areas", "Facilities ready to use on arrival", "Assistance from our on-site team"]),
            ("Simple to book, wherever you need it.", "Tell us the date and location, and our team will confirm availability across our coworking spaces.",
             ["Simple booking by date and location", "Available across our South Bangalore spaces", "Confirmed directly by our team", "Ask about multi-day or recurring options"]),
        ],
        "steps": [
            ("Tell us your requirement", "Share your preferred date and location."),
            ("We get you the best offer", "Our team confirms availability for your day pass."),
            ("Move into your office space", "Arrive and start working from your chosen coworking space."),
        ],
        "faqs": [
            ("How do I book a day pass?", "Use the enquiry form on this page with your preferred date and location, and our team will confirm availability."),
            ("What is included with a day pass?", "Access to coworking facilities and common areas is included. Ask our team for a detailed quote."),
            ("Can I buy multiple day passes?", "Yes. Ask our team about multi-day or recurring day-pass options."),
            ("Which locations offer day passes?", "Day passes are available across our South Bangalore coworking spaces."),
        ],
    },
    {
        "key": "meeting-rooms", "name": "Meeting Rooms", "url": "/meeting-rooms/",
        "headline": "Meeting Rooms", "query_interest": "Meeting Rooms",
        "intro": "A professional setting for conversations. Book a meeting room by the hour for client meetings, interviews or team discussions.",
        "highlights": [
            ("Professional meeting spaces", "Rooms set up for client meetings, interviews and team discussions."),
            ("Book by the hour", "Reserve a room for the time you actually need."),
            ("Equipped for presentations", "Rooms suited to screen sharing and in-person presentations."),
            ("Available across our locations", "Book a meeting room at any of our South Bangalore properties."),
        ],
        "benefits": [
            ("Impress clients and candidates", "A professional setting away from a busy coworking floor."),
            ("Flexible booking", "Reserve by the hour, for the time you need."),
            ("Facilities included", "Essential meeting room equipment is included."),
            ("South Bangalore locations", "Available across our properties, subject to availability."),
        ],
        "detail_benefits": [
            ("A professional setting for every conversation.", "Rooms set up for client meetings, interviews and team discussions, away from a busy coworking floor.",
             ["A quiet, professional meeting setting", "Suited to client meetings and interviews", "Away from shared coworking areas", "A polished setting for important conversations"]),
            ("Book for exactly the time you need.", "Reserve a room by the hour, so you only pay for the time your meeting actually takes.",
             ["Booked by the hour", "No paying for unused time", "Simple to extend if your meeting runs on", "Confirmed quickly by our team"]),
            ("Ready for presentations and screen sharing.", "Rooms equipped for screen sharing and in-person presentations, with essentials already set up.",
             ["Equipped for screen sharing", "Suited to in-person presentations", "Essential meeting room equipment included", "Ready to use on arrival"]),
            ("Available wherever you need to meet.", "Book a meeting room at any of our South Bangalore properties, subject to availability.",
             ["Available across our South Bangalore properties", "Confirmed directly by our team", "Flexible if your plans change", "Ask about current availability"]),
        ],
        "steps": [
            ("Tell us your requirement", "Share your preferred date, time and location."),
            ("We get you the best offer", "Our team confirms availability and the room best suited to your meeting."),
            ("Move into your office space", "Arrive and run your meeting in a ready-to-use room."),
        ],
        "faqs": [
            ("How do I book a meeting room?", "Use the enquiry form on this page with your preferred date, time and location, and our team will confirm availability."),
            ("What is included in a meeting room booking?", "Essential meeting room equipment is included. Ask our team for a detailed quote."),
            ("Can I book for just one hour?", "Meeting rooms are generally bookable by the hour; ask our team about minimum durations."),
            ("Which locations offer meeting rooms?", "Meeting rooms are available across our South Bangalore properties."),
        ],
    },
    {
        "key": "training-rooms", "name": "Training Rooms", "url": "/meeting-rooms/training-rooms/",
        "headline": "Training Rooms", "query_interest": "Training Rooms",
        "intro": "Adaptable spaces for workshops. Book a training room for workshops, sessions and small group training.",
        "highlights": [
            ("Adaptable layouts", "Rooms that can be arranged to suit workshops and group training."),
            ("Equipped for workshops", "Suited to presentations, group exercises and discussion."),
            ("Book for the hours you need", "Reserve a training room for a session, a half-day or a full day."),
            ("Available across our locations", "Book a training room at any of our South Bangalore properties."),
        ],
        "benefits": [
            ("Space built for groups", "Rooms sized and arranged for workshops and training sessions."),
            ("Flexible booking", "Reserve for the hours your session actually needs."),
            ("Facilities included", "Essential training-room equipment is included."),
            ("South Bangalore locations", "Available across our properties, subject to availability."),
        ],
        "detail_benefits": [
            ("A room that adapts to your session.", "Layouts that can be arranged to suit workshops, group training and discussion-based sessions.",
             ["Adaptable layouts for workshops", "Suited to group exercises and discussion", "Arranged around your session format", "Comfortable for a full day of training"]),
            ("Equipped for presentations and group work.", "Rooms suited to presentations, screen sharing and group exercises, with essentials already in place.",
             ["Suited to presentations and group exercises", "Essential training-room equipment included", "Space for discussion and breakout work", "Ready to use on arrival"]),
            ("Book for exactly the hours you need.", "Reserve a training room for a session, a half-day or a full day, paying only for the time you use.",
             ["Flexible booking by the hour or day", "No paying for unused time", "Simple to adjust session length", "Confirmed quickly by our team"]),
            ("Available wherever you need to train.", "Book a training room at any of our South Bangalore properties, with capacity to suit your group.",
             ["Available across our South Bangalore properties", "Capacity confirmed to suit your group size", "Confirmed directly by our team", "Ask about current availability"]),
        ],
        "steps": [
            ("Tell us your requirement", "Share your preferred date, duration and location."),
            ("We get you the best offer", "Our team confirms availability and a suitable room for your group size."),
            ("Move into your office space", "Arrive and run your workshop in a ready-to-use room."),
        ],
        "faqs": [
            ("How do I book a training room?", "Use the enquiry form on this page with your preferred date, duration and location, and our team will confirm availability."),
            ("What is included?", "Essential training-room equipment is included. Ask our team for a detailed quote."),
            ("How many people can a training room hold?", "Capacity varies by property; tell us your group size and we will confirm a suitable room."),
            ("Which locations offer training rooms?", "Training rooms are available across our South Bangalore properties."),
        ],
    },
    {
        "key": "event-space", "name": "Event Space", "url": "/meeting-rooms/event-space/",
        "headline": "Event Space", "query_interest": "Event Space",
        "intro": "Flexible spaces for professional gatherings. Book an event space for launches, workshops and professional gatherings.",
        "highlights": [
            ("Flexible event space", "A space that can be arranged for a range of professional gatherings."),
            ("Suited to professional gatherings", "From product launches to team offsites and workshops."),
            ("Support from our on-site team", "Our team can help with set-up requirements."),
            ("Available across our locations", "Book an event space at select South Bangalore properties."),
        ],
        "benefits": [
            ("Space for every occasion", "A flexible layout for a range of event formats."),
            ("On-site support", "Our team can help plan your set-up."),
            ("Facilities included", "Essential event facilities are included."),
            ("South Bangalore locations", "Available at select properties, subject to availability."),
        ],
        "detail_benefits": [
            ("A space that fits your event.", "A flexible layout that can be arranged for launches, offsites, workshops and other professional gatherings.",
             ["A flexible layout for a range of events", "Suited to launches, offsites and workshops", "Arranged around your event format", "Space for both presentations and mingling"]),
            ("Support with your set-up.", "Our on-site team can help plan the layout and set-up requirements for your event.",
             ["Assistance with set-up requirements", "Guidance on layout from our on-site team", "Essential event facilities included", "A point of contact on the day"]),
            ("Facilities ready for your gathering.", "Essential event facilities are included, so there is less to arrange yourself.",
             ["Essential event facilities included", "Internet and everyday amenities available", "Ready to use on arrival", "Support if your requirements change"]),
            ("Available at select locations.", "Book an event space at select South Bangalore properties, subject to availability.",
             ["Available at select South Bangalore properties", "Confirmed directly by our team", "Tell us your expected numbers in advance", "Ask about current availability"]),
        ],
        "steps": [
            ("Tell us your requirement", "Share your event date, expected numbers and location."),
            ("We get you the best offer", "Our team confirms availability and helps plan your set-up."),
            ("Move into your office space", "Arrive and host your event in a ready-to-use space."),
        ],
        "faqs": [
            ("How do I book an event space?", "Use the enquiry form on this page with your event date, expected numbers and location, and our team will confirm availability."),
            ("What kind of events can I host?", "Event spaces suit a range of professional gatherings, from launches to workshops and offsites; tell us your plans and we will advise."),
            ("What is included?", "Essential event facilities are included; exact inclusions depend on the property and event. Ask our team for a detailed quote."),
            ("Which locations offer event space?", "Event space is available at select South Bangalore properties."),
        ],
    },
    {
        "key": "virtual-office", "name": "Virtual Office", "url": "/virtual-office/",
        "headline": "Virtual Office", "query_interest": "Virtual Office",
        "intro": "A professional business presence. Use a Workspace by Emlen address for company registration and business correspondence, without needing a physical desk.",
        "highlights": [
            ("A professional business address", "Use one of our locations as your registered business address."),
            ("Use for company registration", "A recognised address for company registration and official correspondence."),
            ("Mail handling support", "Ask our team about mail handling and forwarding options."),
            ("Flexible plans", "Plans suited to businesses that do not need a daily physical desk."),
        ],
        "benefits": [
            ("A credible business address", "Present a professional address to clients and partners."),
            ("Support with registration", "Our team can advise on using the address for company registration."),
            ("Mail handling", "Ask about mail receipt and forwarding options."),
            ("Upgrade when you need a desk", "Add coworking or a private office at the same location later."),
        ],
        "detail_benefits": [
            ("A professional address, without the overhead.", "Present a credible business address to clients and partners, without needing a daily physical desk.",
             ["A recognised, professional business address", "No daily desk or office overhead", "A credible presence for clients and partners", "Suited to businesses working remotely"]),
            ("Support with company registration.", "Our team can advise on using the address for company registration and official correspondence.",
             ["Use for company registration", "Support with official correspondence", "Guidance from our team on requirements", "A recognised address for your business"]),
            ("Mail handled on your behalf.", "Ask our team about mail receipt and forwarding options for your plan.",
             ["Mail receipt at your registered address", "Forwarding options available", "Assistance from our team when you need it", "Flexible to your plan"]),
            ("Room to grow into a physical desk.", "Add coworking access or a private office at the same location as your needs change.",
             ["Upgrade path to coworking or a private office", "Stay at the same, familiar location", "No disruption to your registered address", "Flexible plans as your business grows"]),
        ],
        "steps": [
            ("Tell us your requirement", "Share your business details and preferred location."),
            ("We get you the best offer", "Our team confirms the right virtual office plan for your needs."),
            ("Move into your office space", "Start using your registered address and mail handling."),
        ],
        "faqs": [
            ("Can I use a virtual office address for company registration?", "Yes, this is a common use for a virtual office; our team can advise on the requirements for your business."),
            ("Is mail handling included?", "Ask our team about current mail handling and forwarding options for your plan."),
            ("Can I upgrade to a physical desk later?", "Yes. You can add coworking access or a private office at the same location as your needs change."),
            ("How do I set up a virtual office?", "Use the enquiry form on this page or contact our team directly to get started."),
        ],
    },
]


# Solution types billed per booking/day/hour (or, for Virtual Office, with no
# physical space at all) rather than as a monthly rent -- "1 month rent free"
# would misdescribe the product, so these pages keep the rest of the approved
# hero but omit the rent-free offer ticket.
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


def solution_values(data):
    return ('<section id="solution-values" class="we-enquiry-block" aria-labelledby="solution-values-title">'
            '<h2 id="solution-values-title">Why choose <span class="red">' + esc(data["headline"]) + '.</span></h2>'
            '<div class="we-enquiry-values">' + ''.join(
                '<article class="we-enquiry-value">' + VALUE_PLUS + '<h3>' + esc(title) + '</h3><p>' + esc(copy) + '</p></article>'
                for title, copy in data["benefits"]) + '</div></section>')


def solution_crosssell(data):
    """"Find the office that fits your work" -- real sibling solutions, same
    photos, descriptions and routes already approved in solutions.json."""
    name = data["name"]
    group = _group_for(name)
    siblings = [p for p in (group["products"] if group else []) if p["name"] not in (name, "Managed Offices")]
    if len(siblings) < 2:
        office_group = next(g for g in SOLUTION_GROUPS if g["id"] == "office-spaces")
        siblings = [p for p in office_group["products"] if p["name"] not in (name, "Managed Offices")]
    siblings = siblings[:4]
    cards = []
    for p in siblings:
        cards.append(
            '<li class="sol-item"><article class="sol-card" data-highlight="false">'
            '<img alt="" class="sol-bg" decoding="async" loading="lazy" src="' + esc(p["img"]) + '"/>'
            '<div class="sol-glass"><span class="we-office-shine" aria-hidden="true"></span>'
            '<h3 class="sol-name">' + esc(p["name"]) + '</h3><p class="sol-desc">' + esc(p["desc"]) + '</p>'
            '<a class="sol-link" data-office="' + esc(p["name"]) + '" href="' + esc(p["href"]) + '">Explore'
            '<span class="sr-only">: ' + esc(p["name"]) + '</span></a></div></article></li>')
    return ('<section aria-labelledby="optionsTitle" class="options-section" id="options"><div class="container">'
            '<div class="sol-head"><h2 id="optionsTitle">Find the option that <span class="red">fits your work.</span></h2>'
            '<p class="sol-lede">Explore other flexible workspace solutions from Workspace by Emlen.</p></div>'
            '<ul aria-label="Related workspace options" class="sol-grid" role="list">' + ''.join(cards) + '</ul>'
            '</div></section>')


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


def solution_benefits_detail(data):
    rows = []
    for index, (heading, desc, bullets) in enumerate(data["detail_benefits"]):
        side = "left" if index % 2 == 0 else "right"
        img, alt = BENEFIT_PHOTOS[index % len(BENEFIT_PHOTOS)]
        rows.append(
            '<article class="bn-row" data-side="' + side + '"><div class="bn-row-text">'
            '<h3 class="bn-row-heading">' + esc(heading) + '</h3><p class="bn-row-desc">' + esc(desc) + '</p>'
            '<ul class="bn-row-points">' + ''.join('<li>' + esc(b) + '</li>' for b in bullets) + '</ul></div>'
            '<figure class="bn-row-photo"><img alt="' + esc(alt) + '" decoding="async" loading="lazy" src="' + esc(img) + '"/></figure></article>')
    return ('<section aria-labelledby="benefits-title" class="bn-section" id="benefits"><div class="container">'
            '<header class="bn-head"><div class="eyebrow">BENEFITS</div>'
            '<h2 id="benefits-title" class="bn-heading"><span class="bn-heading-line">A workspace that</span> '
            '<span class="bn-heading-line bn-heading-line--accent">works around you.</span></h2>'
            '<p class="section-intro">Everything designed to make it easier to choose, move in and settle into your ' + esc(data["headline"]) + '.</p>'
            '</header><div class="bn-rows">' + ''.join(rows) + '</div></div></section>')


def solution_steps(data):
    illustration = (PAGES / "solution/content/steps-illustration.html").read_text(encoding="utf-8")
    items = []
    for index, (heading, desc) in enumerate(data["steps"], start=1):
        items.append(
            '<li class="hs-step" data-step="' + str(index) + '"><article class="hs-card">'
            '<span class="hs-step-num" aria-hidden="true">0' + str(index) + '</span>'
            '<h3>' + esc(heading) + '</h3><p>' + esc(desc) + '</p></article></li>')
    return ('<section aria-labelledby="stepsTitle" class="steps-section" id="how-it-works"><div class="hs-inner">'
            '<div class="hs-head"><header class="steps-heading"><p class="steps-kicker">HOW TO GET STARTED</p>'
            '<h2 id="stepsTitle">Your workspace, <span class="red">made simple.</span></h2></header>'
            '<div class="hs-cta"><a class="btn btn-red" href="tel:+919814953954">Talk with us</a></div></div>'
            '<ol class="hs">' + ''.join(items) + '</ol></div>'
            '<div class="hs-stage">' + illustration + '</div></section>')


LOCATION_CHEVRON = ('<svg class="we-action-chevron" aria-hidden="true" focusable="false" viewBox="0 0 24 24" '
                     'fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round">'
                     '<path d="M9 5l7 7-7 7"/></svg>')


def _simple_location_card(card_html):
    """Mirror One-Person Office's real (live-built) simple locations card:
    a plain photo with a frosted-glass name pill and a dark chevron arrow --
    no WE-code badge, address line, category chips or "View details" button,
    unlike the richer homepage/Enquiry-page location-directory card this was
    built from. Birmingham has no photo yet, so its existing "coming soon"
    placeholder box is kept verbatim instead of an <img>."""
    name_match = re.search(r'<h3>([^<]*)</h3>', card_html)
    img_match = re.search(r'<img\b[^>]*\bsrc="([^"]+)"[^>]*\balt="([^"]*)"', card_html)
    placeholder_match = re.search(r'<div class="lc-photo-placeholder"[\s\S]*?</div>', card_html)
    href_match = re.search(r'<a class="lk-c" href="([^"]+)"', card_html)
    name = name_match.group(1) if name_match else ""
    href = href_match.group(1) if href_match else "/properties/"
    if img_match:
        photo = '<img src="' + esc(img_match.group(1)) + '" alt="' + esc(img_match.group(2)) + '" loading="lazy" decoding="async">'
    elif placeholder_match:
        photo = placeholder_match.group(0)
    else:
        photo = ''
    return ('<a class="location-card choose-location" href="' + esc(href) + '">' + photo +
            '<span class="location-label"><span class="we-office-shine" aria-hidden="true"></span>'
            '<h3>' + esc(name) + '</h3>'
            '<span aria-hidden="true" class="round-arrow">' + LOCATION_CHEVRON + '</span>'
            '</span></a>')


def solution_locations(location_cards):
    cards = ''.join(_simple_location_card(card) for card in location_cards.values())
    return ('<section id="locations" class="locations-section we-enquiry-block" aria-labelledby="solution-locations-title">'
            '<h2 id="solution-locations-title">Available across our <span class="red">locations.</span></h2>'
            '<p>Explore our South Bangalore locations and find the workspace that fits your business.</p>'
            '<div class="location-grid">' + cards + '</div>'
            '<div class="other-location"><div><h3>Looking for a different location?</h3>'
            '<p>Tell us your preferred area and we will help you find the right office space.</p></div>'
            '<a class="btn btn-red" href="/enquiry/">Enquire Now <span aria-hidden="true">&rarr;</span></a></div>'
            '</section>')


def solution_enquiry(data, enquiry_markup, values, metrics, founder):
    """A workspace partner for your business growth -- the same approved
    founder-note enquiry form used on the homepage and city pages, with the
    workspace-type select kept live (not location-locked, since a solution
    page spans every location)."""
    form = re.search(r'<form id="weDedicatedEnquiry"[^>]*>[\s\S]*?</form>', enquiry_markup).group(0)
    form, n = re.subn(
        r'class="we-field field full"><label for="dedicatedSolution"(?:\s+data-we-shared="[^"]*")?>Office preference</label><select id="dedicatedSolution" name="workspaceType" required><option value=""></option>',
        'class="we-field field"><label for="dedicatedSolution">Workspace type</label><select id="dedicatedSolution" name="workspaceType"><option value=""></option>',
        form, count=1)
    if n != 1:
        raise AssertionError("solution enquiry form: expected exactly one dedicatedSolution field to relabel, found " + str(n))
    form = form.replace('<option>Managed office</option>', '<option>Managed office</option><option>Private office</option>')
    from site_builder.components.forms import TEAM_OPTIONS, WORKSPACE_OPTIONS
    for field_id, choices in (("dedicatedTeam", TEAM_OPTIONS), ("dedicatedSolution", WORKSPACE_OPTIONS)):
        form = re.sub(
            r'(<select id="' + field_id + r'"[^>]*>)[\s\S]*?</select>',
            lambda m: m[1].replace(' required', '') + '<option value=""></option>' + ''.join('<option>' + esc(choice) + '</option>' for choice in choices) + '</select>',
            form, count=1)
    form = form.replace("Enquire about an office", "Enquire about a workspace").replace("Requirements (optional)", "Any specific requirements? (optional)")
    script = re.search(r"<script>\(function\(\)\{var f=document\.getElementById\('weDedicatedEnquiry'\)[\s\S]*?</script>", enquiry_markup).group(0)
    script = script.replace("source:'dedicated-enquiry'", "source:'solution-enquiry'")
    return ('<section id="solution-enquiry" class="we-city-section we-city-enquiry">'
            '<div class="we-city-trust"><h2>A workspace partner for <span class="red">your business growth.</span></h2>'
            '<p class="we-shared-enquiry-intro">Move in to a fully managed office, scale at your pace and stay focused on your business.</p>'
            + values + metrics + founder + '</div>' + form + '</section>' + script)


def solution_faq(data):
    return ('<section id="solution-faq" class="we-enquiry-block we-enquiry-faq" aria-labelledby="solution-faq-title">'
            '<div><h2 id="solution-faq-title">Before you <span class="red">decide.</span></h2>'
            '<p>Frequently asked questions about ' + esc(data["headline"]) + '.</p></div>'
            '<div class="faq-list">' + ''.join(
                '<details class="faq-item"><summary>' + esc(q) + '<span aria-hidden="true" class="faq-toggle">+</span></summary>'
                '<div class="faq-answer">' + esc(a) + '</div></details>' for q, a in data["faqs"]) + '</div></section>')


def compose_solution(data, products, location_cards, home_markup, enquiry_markup=None, values="", metrics="", founder=""):
    """Mirrors One-Person Office's exact section order: rich hero (with
    offer ticket) -> why-it-works highlights -> cross-sell -> consultation
    -> benefits rows (scroll-reveal) -> how-it-works steps -> locations ->
    enquiry -> testimonials -> FAQ. The separate "Why choose X" card grid
    (solution_values) duplicated the highlights section and has no
    equivalent on One-Person Office, so it is dropped rather than reused."""
    product = products[data["name"]]
    parts = [
        solution_hero(data, product),
        landing_highlights({"highlights": [(t, d, None) for t, d in data["highlights"]]}),
        solution_crosssell(data),
        solution_consultation(data),
        solution_benefits_detail(data),
        solution_steps(data),
        solution_locations(location_cards),
    ]
    if enquiry_markup:
        parts.append(solution_enquiry(data, enquiry_markup, values, metrics, founder))
    parts.append(landing_stories(home_markup))
    parts.append(solution_faq(data))
    parts.append('<script>' + (PAGES / "solution/content/rich-hero.js").read_text(encoding="utf-8") + '</script>')
    parts.append('<script>' + (PAGES / "solution/content/benefits-reveal.js").read_text(encoding="utf-8") + '</script>')
    return "".join(parts)
