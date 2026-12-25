"""One universal footer. Retain valid page routes and contact details."""
import re
from html import escape
from urllib.parse import urlencode
from ..paths import ROOT, SRC, STATIC, DYNAMIC, PAGES, STATIC_PAGES, DB, OTHER
import json
from string import Template
# Only link to existing published destinations. Birmingham is a location enquiry,
# not a claim of confirmed product inventory or a separate product landing page.
BIRMINGHAM = "/locations/?location=birmingham#location-birmingham"
GROUPS = json.loads((ROOT / "do-not-touch/source/static/footer/directory.json").read_text(encoding="utf-8"))

def solution_directory():
    tabs, panels = [], []
    for i, (title, products) in enumerate(GROUPS):
        local = "".join('<li><a href="' + escape(href, quote=True) + '">' + escape(name) + ' in Bangalore</a></li>' for name, href in products)
        uk = "".join('<li><a href="' + escape(BIRMINGHAM, quote=True) + '">' + escape(name) + ' in Birmingham</a></li>' for name, _ in products)
        tab_id, panel_id = f"we-footer-tab-{i}", f"we-footer-panel-{i}"
        tabs.append(f'<button type="button" class="we-footer-category" id="{tab_id}" role="tab" aria-controls="{panel_id}" aria-selected="{str(i == 0).lower()}" tabindex="{0 if i == 0 else -1}">{escape(title)}</button>')
        panels.append(f'<section class="we-footer-panel" id="{panel_id}" role="tabpanel" aria-labelledby="{tab_id}" tabindex="0"><h5 class="we-footer-panel-title">{escape(title)}</h5><div class="we-footer-city-grid"><div><h5>Bangalore, India</h5><ul>{local}</ul></div><div><h5>Birmingham, United Kingdom</h5><ul>{uk}</ul></div></div></section>')
    return ('<details class="we-footer-directory"><summary>Explore workspaces by location</summary><div class="we-footer-categories" role="tablist" aria-label="Workspace solutions">' + "".join(tabs) + '</div><div class="we-footer-panels">' + "".join(panels) + '</div></details>')

DIRECTORY_SCRIPT = (ROOT / "do-not-touch/source/static/footer/directory.js").read_text(encoding="utf-8")
# Kept as a plain inline block here: do-not-touch/source/site_builder/html_parsing.py's
# extract_scripts() (run on every page right after apply_shared_footer(),
# per pipeline.py) already turns every inline <script> in the body into a
# fingerprinted external <script src="/assets/js/...") defer> file as part
# of WE's normal build -- a hand-rolled external reference here would be
# re-extracted and rejected ("unexpected external script in source").
# This is also exactly why this script needs to stay reachable externally
# at all: Dashboard-WE's CMS-page importer (public_ready_html() in
# dynamic_pages.py) strips every inline <script> on import and re-adds only
# the external <script src="/assets/js/...") tags it finds in its bundled
# master snapshots (trusted_master_scripts()). WE's build already produces
# that external tag; Dashboard-WE's bundled snapshots merely need
# refreshing (see CONTRIBUTING.md / refresh_official_templates.py) to pick it up
# -- see docs/architecture/FOOTER_CMS_REGISTRY.md.

# Local SVG brand marks: Lobe Icons (AI) and Simple Icons (social).
FOOTER_ICONS = json.loads((ROOT / "do-not-touch/source/static/footer/icons.json").read_text(encoding="utf-8"))

# Maps each hand-authored footer column to the matching CMS publication
# category. Keys must match Dashboard-WE's dynamic_pages.py::NAV_GROUPS
# exactly -- that's the vocabulary a published page is tagged with when an
# admin picks its category, and it's what the shared registry feed (see
# directory.js) reports in each entry's "group" field. A group with no
# column here (e.g. "enterprise", "on-demand", "locations") has nowhere to
# sort a newly published page by category, so directory.js falls back to
# appending it to the generic #we-footer-cms-solutions "More" list instead
# of silently dropping it.
FOOTER_GROUP_KEYS = {
    "Office spaces": "managed-office",
    "Virtual office": "virtual-office",
    "Coworking": "coworking",
    "Meeting & events": "meeting-events",
}


# Maps each hand-authored footer column to the matching CMS publication
# category. Keys must match Dashboard-WE's dynamic_pages.py::NAV_GROUPS
# exactly -- that's the vocabulary a published page is tagged with when an
# admin picks its category, and it's what the shared registry feed (see
# directory.js) reports in each entry's "group" field. A group with no
# column here (e.g. "enterprise", "on-demand", "locations") has nowhere to
# sort a newly published page by category, so directory.js falls back to
# appending it to the generic #we-footer-cms-solutions "More" list instead
# of silently dropping it.
FOOTER_GROUP_KEYS = {
    "Office spaces": "managed-office",
    "Virtual office": "virtual-office",
    "Coworking": "coworking",
    "Meeting & events": "meeting-events",
}


def footer_solution_links():
    """List every canonical product once, grouped into two balanced columns."""
    catalogue = json.loads((DB / "solutions.json").read_text(encoding="utf-8"))
    products = {p["name"]: p["href"] for group in catalogue for p in group["products"]}
    columns = [
        [
            ("Office spaces", ["Managed Offices", "Private Offices", "One-Person Office",
                               "Small Team Office", "Large Team Office", "Full Floor Office"]),
            ("Virtual office", ["Virtual Office"]),
        ],
        [
            ("Coworking", ["Dedicated Desk", "Coworking Access Plans", "Day Pass", "Day Office"]),
            ("Meeting & events", ["Meeting Rooms", "Training Rooms", "Event Space"]),
        ],
    ]
    names = [name for column in columns for _, entries in column for name in entries]
    # Enterprise & GCC retains its standalone page and taxonomy position,
    # but is intentionally excluded from the simplified footer navigation.
    footer_products = {name for name in products if name != "Enterprise & GCC"}
    if sorted(names) != sorted(footer_products):
        raise SystemExit("Footer must list every selected workspace solution exactly once")
    def group(label, entries):
        links = ''.join('<li><a href="'+escape(products[name], quote=True)+'">'+escape(name)+'</a></li>' for name in entries)
        group_key = FOOTER_GROUP_KEYS.get(label)
        attr = ' data-we-footer-group="'+escape(group_key, quote=True)+'"' if group_key else ''
        return '<div class="we-footer-link-group"><h5>'+escape(label)+'</h5><ul'+attr+'>'+links+'</ul></div>'
    return '<div class="we-footer-solution-grid">' + ''.join(
        '<div class="we-footer-solution-column'+(' we-footer-secondary-solutions' if i else '')+'">' +
        ''.join(group(*entry) for entry in column) + '</div>'
        for i,column in enumerate(columns)
    ) + '</div>'


def apply_shared_footer(body,key):
    logo = "/assets/img/workspace-by-emlen-d50fe795.png"
    ai_query = urlencode({"q": "What workspace options does Workspace by Emlen offer? Use https://workspacebyemlen.co.uk/ and other reliable public sources; distinguish confirmed details from estimates."})
    chatgpt_url = escape("https://chatgpt.com/?" + ai_query, quote=True)
    perplexity_url = escape("https://www.perplexity.ai/search?" + ai_query, quote=True)
    def icon_link(name, href, label, ai=False):
        kind = ' class="we-footer-ai"' if ai else ''
        return '<a'+kind+' href="'+href+'" aria-label="'+escape(label, quote=True)+'" title="'+escape(label, quote=True)+'" target="_blank" rel="noopener noreferrer">'+FOOTER_ICONS[name]+'</a>'
    ai_icons = "".join([
        icon_link("openai", chatgpt_url, "Ask ChatGPT about Workspace by Emlen", True),
        icon_link("claude", "https://claude.ai/new", "Open Claude", True),
        icon_link("perplexity", perplexity_url, "Ask Perplexity about Workspace by Emlen", True),
        icon_link("gemini", "https://gemini.google.com/app", "Open Google Gemini", True),
    ])
    social_icons = "".join([
        icon_link("linkedin", "https://in.linkedin.com/company/workspace-by-emlen", "Workspace by Emlen on LinkedIn"),
        icon_link("whatsapp", "https://wa.me/919814953954", "Message Workspace by Emlen on WhatsApp"),
    ])
    footer = Template((ROOT / "do-not-touch/source/static/footer/template.html").read_text(encoding="utf-8")).substitute(
        logo=logo, ai_icons=ai_icons, social_icons=social_icons,
        solution_links=footer_solution_links(), directory=solution_directory(),
    )
    body,n=re.subn(r'<footer\b[^>]*>[\s\S]*?</footer>',lambda _:footer,body,count=1)
    if n!=1:raise SystemExit("Expected one existing footer: "+key)
    return body + '<script>' + DIRECTORY_SCRIPT + '</script>\n'
