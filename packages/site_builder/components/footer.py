"""One universal footer. Retain valid page routes and contact details."""
import re
from html import escape
from urllib.parse import urlencode
from ..paths import SRC
import json
from string import Template
# Only link to existing published destinations. Birmingham is a location enquiry,
# not a claim of confirmed product inventory or a separate product landing page.
BIRMINGHAM = "/locations/?location=birmingham#location-birmingham"
GROUPS = json.loads((SRC / "components/footer/directory.json").read_text(encoding="utf-8"))

def solution_directory():
    tabs, panels = [], []
    for i, (title, products) in enumerate(GROUPS):
        local = "".join('<li><a href="' + escape(href, quote=True) + '">' + escape(name) + ' in Bangalore</a></li>' for name, href in products)
        uk = "".join('<li><a href="' + escape(BIRMINGHAM, quote=True) + '">' + escape(name) + ' in Birmingham</a></li>' for name, _ in products)
        tab_id, panel_id = f"we-footer-tab-{i}", f"we-footer-panel-{i}"
        tabs.append(f'<button type="button" class="we-footer-category" id="{tab_id}" role="tab" aria-controls="{panel_id}" aria-selected="{str(i == 0).lower()}" tabindex="{0 if i == 0 else -1}">{escape(title)}</button>')
        panels.append(f'<section class="we-footer-panel" id="{panel_id}" role="tabpanel" aria-labelledby="{tab_id}" tabindex="0"><h5 class="we-footer-panel-title">{escape(title)}</h5><div class="we-footer-city-grid"><div><h5>Bangalore, India</h5><ul>{local}</ul></div><div><h5>Birmingham, United Kingdom</h5><ul>{uk}</ul></div></div></section>')
    return ('<details class="we-footer-directory"><summary>Explore workspaces by location</summary><div class="we-footer-categories" role="tablist" aria-label="Workspace solutions">' + "".join(tabs) + '</div><div class="we-footer-panels">' + "".join(panels) + '</div></details>')

DIRECTORY_SCRIPT = (SRC / "components/footer/directory.js").read_text(encoding="utf-8")

# Local SVG brand marks: Lobe Icons (AI) and Simple Icons (social).
FOOTER_ICONS = json.loads((SRC / "components/footer/icons.json").read_text(encoding="utf-8"))

def footer_solution_links():
    """List every canonical product once, grouped into two balanced columns."""
    catalogue = json.loads((SRC / "data/solutions.json").read_text(encoding="utf-8"))
    products = {p["name"]: p["href"] for group in catalogue for p in group["products"]}
    columns = [
        [
            ("Office spaces", ["Managed Offices", "Private Offices", "One-Person Office",
                               "Small Team Office", "Large Team Office", "Full Floor Office"]),
            ("On-demand", ["Day Office"]),
        ],
        [
            ("Coworking", ["Dedicated Desk", "Coworking Access Plans", "Day Pass"]),
            ("Meeting & events", ["Meeting Rooms", "Training Rooms", "Event Space"]),
            ("Virtual office", ["Virtual Office"]),
            ("Enterprise & GCC", ["Enterprise & GCC"]),
        ],
    ]
    names = [name for column in columns for _, entries in column for name in entries]
    if sorted(names) != sorted(products):
        raise SystemExit("Footer must list every workspace solution exactly once")
    # Category roots that now have their own overview page get a linked
    # heading; the rest stay plain labels over their listed solutions.
    category_roots = {"Coworking": "/coworking/"}
    def group(label, entries):
        links = ''.join('<li><a href="'+escape(products[name], quote=True)+'">'+escape(name)+'</a></li>' for name in entries)
        heading = ('<a href="'+escape(category_roots[label], quote=True)+'">'+escape(label)+'</a>') if label in category_roots else escape(label)
        return '<div class="we-footer-link-group"><h5>'+heading+'</h5><ul>'+links+'</ul></div>'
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
    footer = Template((SRC / "components/footer/template.html").read_text(encoding="utf-8")).substitute(
        logo=logo, ai_icons=ai_icons, social_icons=social_icons,
        solution_links=footer_solution_links(), directory=solution_directory(),
    )
    body,n=re.subn(r'<footer\b[^>]*>[\s\S]*?</footer>',lambda _:footer,body,count=1)
    if n!=1:raise SystemExit("Expected one existing footer: "+key)
    return body + '<script>' + DIRECTORY_SCRIPT + '</script>\n'
