"""Dedicated solution landing pages, composed entirely from already-approved
shared sections (property-detail hero, quadrant highlights, enquiry value
cards, the real location directory and client testimonials). No new
illustrations or invented claims: every reused fragment already ships on the
homepage, Enquiry, City or Managed Offices pages.
"""
import html

from .city import esc, landing_highlights, landing_stories

VALUE_PLUS = ('<svg class="we-value-plus" viewBox="0 0 48 48" aria-hidden="true" focusable="false">'
              '<line class="we-q-horizontal" x1="3" y1="24" x2="45" y2="24"/>'
              '<line class="we-q-vertical" x1="24" y1="3" x2="24" y2="45"/></svg>')

ARROW = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
         'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14m-6-6 6 6-6 6"/></svg>')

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
        "faqs": [
            ("Can I use a virtual office address for company registration?", "Yes, this is a common use for a virtual office; our team can advise on the requirements for your business."),
            ("Is mail handling included?", "Ask our team about current mail handling and forwarding options for your plan."),
            ("Can I upgrade to a physical desk later?", "Yes. You can add coworking access or a private office at the same location as your needs change."),
            ("How do I set up a virtual office?", "Use the enquiry form on this page or contact our team directly to get started."),
        ],
    },
]


def solution_hero(data, product):
    img = product["img"]
    name = data["headline"]
    if data["url"] == "/virtual-office/":
        solution_param = "virtual-office"
    elif data["url"].startswith("/coworking/"):
        solution_param = "coworking"
    elif data["url"].startswith("/meeting-rooms/"):
        solution_param = "meeting"
    else:
        solution_param = "managed-office"
    enquiry_href = "/enquiry/?" + "&amp;".join([
        "solution=" + solution_param,
        "interest=" + html.escape(data["query_interest"].replace(" ", "%20"), quote=True),
    ])
    return ('<div class="legal-intro"><h1>' + esc(name) + '<span class="red">.</span></h1><p>' + esc(data["intro"])
            + '</p></div><section class="we-enquiry-page we-property-detail"><div><img src="' + esc(img)
            + '" alt="' + esc(name) + ' workspace" loading="lazy" decoding="async"><h2>Explore this workspace solution</h2>'
            + '<p>Discuss your business requirements with our team to confirm options, availability and a suitable visit.</p></div>'
            + '<aside><h2>Talk with us</h2><p>Tell us your requirements for ' + esc(name) + '.</p>'
            + '<a class="we-property-download-link" href="' + enquiry_href + '">Enquire about ' + esc(name) + '</a></aside></section>')


def solution_values(data):
    return ('<section id="solution-values" class="we-enquiry-block" aria-labelledby="solution-values-title">'
            '<h2 id="solution-values-title">Why choose <span class="red">' + esc(data["headline"]) + '.</span></h2>'
            '<div class="we-enquiry-values">' + ''.join(
                '<article class="we-enquiry-value">' + VALUE_PLUS + '<h3>' + esc(title) + '</h3><p>' + esc(copy) + '</p></article>'
                for title, copy in data["benefits"]) + '</div></section>')


def solution_locations(location_cards):
    return ('<section id="solution-locations" class="lc we-enquiry-block" aria-labelledby="solution-locations-title">'
            '<h2 id="solution-locations-title">Available across our <span class="red">locations.</span></h2>'
            '<p>Explore our South Bangalore locations and find the workspace that fits your business.</p>'
            '<div class="we-location-grid">' + ''.join(location_cards.values()) + '</div></section>')


def solution_faq(data):
    return ('<section id="solution-faq" class="we-enquiry-block we-enquiry-faq" aria-labelledby="solution-faq-title">'
            '<div><h2 id="solution-faq-title">Before you <span class="red">decide.</span></h2>'
            '<p>Frequently asked questions about ' + esc(data["headline"]) + '.</p></div>'
            '<div class="faq-list">' + ''.join(
                '<details class="faq-item"><summary>' + esc(q) + '<span aria-hidden="true" class="faq-toggle">+</span></summary>'
                '<div class="faq-answer">' + esc(a) + '</div></details>' for q, a in data["faqs"]) + '</div></section>')


def compose_solution(data, products, location_cards, home_markup):
    product = products[data["name"]]
    parts = [
        solution_hero(data, product),
        landing_highlights({"highlights": [(t, d, None) for t, d in data["highlights"]]}),
        solution_values(data),
        solution_locations(location_cards),
        landing_stories(home_markup),
        solution_faq(data),
    ]
    return "".join(parts)
