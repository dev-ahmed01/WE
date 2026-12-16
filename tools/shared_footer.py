"""One universal footer. Retain valid page routes and contact details."""
import re
from html import escape
from urllib.parse import urlencode
from pathlib import Path
import json
# Only link to existing published destinations. Birmingham is a location enquiry,
# not a claim of confirmed product inventory or a separate product landing page.
BIRMINGHAM = "/locations/?location=birmingham#location-birmingham"
GROUPS = [
    ("Office space", [("Managed office", "/managed-office/south-bangalore/"), ("Private office", "/managed-office/south-bangalore/#offices"), ("One-person office", "/managed-office/one-person-office/"), ("Small team office", "/managed-office/south-bangalore/#small-team-office"), ("Large team office", "/managed-office/south-bangalore/#large-team-office"), ("Full-floor office", "/managed-office/south-bangalore/#full-floor-office")]),
    ("Coworking", [("Dedicated desk", "/workspaces/?solution=Coworking&product=Dedicated%20Desk#solutions"), ("Coworking access plans", "/workspaces/?solution=Coworking&product=Coworking%20Access%20Plans#solutions"), ("Day pass", "/workspaces/?solution=Coworking&product=Day%20Pass#solutions")]),
    ("Meeting & event spaces", [("Meeting rooms", "/workspaces/?solution=Meeting%20Rooms&product=Meeting%20Rooms#solutions"), ("Training rooms", "/workspaces/?solution=Meeting%20Rooms&product=Training%20Rooms#solutions"), ("Event space", "/workspaces/?solution=Additional&product=Event%20Space#solutions")]),
    ("Virtual office", [("Virtual office", "/workspaces/?solution=Additional&product=Virtual%20Office#solutions")]),
    ("On-demand workspace", [("Day office", "/workspaces/?solution=Additional&product=Day%20Office#solutions"), ("Day coworking", "/workspaces/?solution=Coworking&product=Day%20Pass#solutions"), ("Hourly meetings", "/workspaces/?solution=Meeting%20Rooms#solutions")]),
    ("Enterprise & GCC", [("Enterprise & GCC solutions", "/managed-office/south-bangalore/#enterprise-gcc-solutions"), ("Full-floor office", "/managed-office/south-bangalore/#full-floor-office")]),
]

def solution_directory():
    tabs, panels = [], []
    for i, (title, products) in enumerate(GROUPS):
        local = "".join('<li><a href="' + escape(href, quote=True) + '">' + escape(name) + ' in Bangalore</a></li>' for name, href in products)
        uk = "".join('<li><a href="' + escape(BIRMINGHAM, quote=True) + '">' + escape(name) + ' in Birmingham</a></li>' for name, _ in products)
        tab_id, panel_id = f"we-footer-tab-{i}", f"we-footer-panel-{i}"
        tabs.append(f'<button type="button" class="we-footer-category" id="{tab_id}" role="tab" aria-controls="{panel_id}" aria-selected="{str(i == 0).lower()}" tabindex="{0 if i == 0 else -1}">{escape(title)}</button>')
        panels.append(f'<section class="we-footer-panel" id="{panel_id}" role="tabpanel" aria-labelledby="{tab_id}" tabindex="0"><h5 class="we-footer-panel-title">{escape(title)}</h5><div class="we-footer-city-grid"><div><h5>Bangalore, India</h5><ul>{local}</ul></div><div><h5>Birmingham, United Kingdom</h5><ul>{uk}</ul></div></div></section>')
    return ('<details class="we-footer-directory"><summary>Explore workspaces by location</summary><div class="we-footer-categories" role="tablist" aria-label="Workspace solutions">' + "".join(tabs) + '</div><div class="we-footer-panels">' + "".join(panels) + '</div></details>')

DIRECTORY_SCRIPT = """
(function(){
  document.querySelectorAll('.we-footer-directory').forEach(function(directory){
    const tabs=Array.from(directory.querySelectorAll('[role="tab"]'));
    const panels=Array.from(directory.querySelectorAll('[role="tabpanel"]'));
    if(!tabs.length||tabs.length!==panels.length)return;
    function select(index,focus){
      tabs.forEach(function(tab,i){
        tab.setAttribute('aria-selected',String(i===index));
        tab.tabIndex=i===index?0:-1;
        panels[i].hidden=i!==index;
      });
      if(focus)tabs[index].focus();
    }
    tabs.forEach(function(tab,i){
      tab.addEventListener('click',function(){select(i,false);});
      tab.addEventListener('keydown',function(event){
        let next=i;
        if(event.key==='ArrowRight')next=(i+1)%tabs.length;
        else if(event.key==='ArrowLeft')next=(i+tabs.length-1)%tabs.length;
        else if(event.key==='Home')next=0;
        else if(event.key==='End')next=tabs.length-1;
        else return;
        event.preventDefault();select(next,true);
      });
    });
    select(0,false);
    directory.classList.add('we-footer-ready');
  });
})();
"""

# Local SVG brand marks: Lobe Icons (AI) and Simple Icons (social).
FOOTER_ICONS = {
    "openai": '<svg viewBox="0 0 24 24" fill="#161616" fill-rule="evenodd" aria-hidden="true" focusable="false"><path d="M9.205 8.658v-2.26c0-.19.072-.333.238-.428l4.543-2.616c.619-.357 1.356-.523 2.117-.523 2.854 0 4.662 2.212 4.662 4.566 0 .167 0 .357-.024.547l-4.71-2.759a.797.797 0 00-.856 0l-5.97 3.473zm10.609 8.8V12.06c0-.333-.143-.57-.429-.737l-5.97-3.473 1.95-1.118a.433.433 0 01.476 0l4.543 2.617c1.309.76 2.189 2.378 2.189 3.948 0 1.808-1.07 3.473-2.76 4.163zM7.802 12.703l-1.95-1.142c-.167-.095-.239-.238-.239-.428V5.899c0-2.545 1.95-4.472 4.591-4.472 1 0 1.927.333 2.712.928L8.23 5.067c-.285.166-.428.404-.428.737v6.898zM12 15.128l-2.795-1.57v-3.33L12 8.658l2.795 1.57v3.33L12 15.128zm1.796 7.23c-1 0-1.927-.332-2.712-.927l4.686-2.712c.285-.166.428-.404.428-.737v-6.898l1.974 1.142c.167.095.238.238.238.428v5.233c0 2.545-1.974 4.472-4.614 4.472zm-5.637-5.303l-4.544-2.617c-1.308-.761-2.188-2.378-2.188-3.948A4.482 4.482 0 014.21 6.327v5.423c0 .333.143.571.428.738l5.947 3.449-1.95 1.118a.432.432 0 01-.476 0zm-.262 3.9c-2.688 0-4.662-2.021-4.662-4.519 0-.19.024-.38.047-.57l4.686 2.71c.286.167.571.167.856 0l5.97-3.448v2.26c0 .19-.07.333-.237.428l-4.543 2.616c-.619.357-1.356.523-2.117.523zm5.899 2.83a5.947 5.947 0 005.827-4.756C22.287 18.339 24 15.84 24 13.296c0-1.665-.713-3.282-1.998-4.448.119-.5.19-.999.19-1.498 0-3.401-2.759-5.947-5.946-5.947-.642 0-1.26.095-1.88.31A5.962 5.962 0 0010.205 0a5.947 5.947 0 00-5.827 4.757C1.713 5.447 0 7.945 0 10.49c0 1.666.713 3.283 1.998 4.448-.119.5-.19 1-.19 1.499 0 3.401 2.759 5.946 5.946 5.946.642 0 1.26-.095 1.88-.309a5.96 5.96 0 004.162 1.713z"></path></svg>',
    "claude": '<svg viewBox="0 0 24 24" fill="#D97757" fill-rule="evenodd" aria-hidden="true" focusable="false"><path d="M4.709 15.955l4.72-2.647.08-.23-.08-.128H9.2l-.79-.048-2.698-.073-2.339-.097-2.266-.122-.571-.121L0 11.784l.055-.352.48-.321.686.06 1.52.103 2.278.158 1.652.097 2.449.255h.389l.055-.157-.134-.098-.103-.097-2.358-1.596-2.552-1.688-1.336-.972-.724-.491-.364-.462-.158-1.008.656-.722.881.06.225.061.893.686 1.908 1.476 2.491 1.833.365.304.145-.103.019-.073-.164-.274-1.355-2.446-1.446-2.49-.644-1.032-.17-.619a2.97 2.97 0 01-.104-.729L6.283.134 6.696 0l.996.134.42.364.62 1.414 1.002 2.229 1.555 3.03.456.898.243.832.091.255h.158V9.01l.128-1.706.237-2.095.23-2.695.08-.76.376-.91.747-.492.584.28.48.685-.067.444-.286 1.851-.559 2.903-.364 1.942h.212l.243-.242.985-1.306 1.652-2.064.73-.82.85-.904.547-.431h1.033l.76 1.129-.34 1.166-1.064 1.347-.881 1.142-1.264 1.7-.79 1.36.073.11.188-.02 2.856-.606 1.543-.28 1.841-.315.833.388.091.395-.328.807-1.969.486-2.309.462-3.439.813-.042.03.049.061 1.549.146.662.036h1.622l3.02.225.79.522.474.638-.079.485-1.215.62-1.64-.389-3.829-.91-1.312-.329h-.182v.11l1.093 1.068 2.006 1.81 2.509 2.33.127.578-.322.455-.34-.049-2.205-1.657-.851-.747-1.926-1.62h-.128v.17l.444.649 2.345 3.521.122 1.08-.17.353-.608.213-.668-.122-1.374-1.925-1.415-2.167-1.143-1.943-.14.08-.674 7.254-.316.37-.729.28-.607-.461-.322-.747.322-1.476.389-1.924.315-1.53.286-1.9.17-.632-.012-.042-.14.018-1.434 1.967-2.18 2.945-1.726 1.845-.414.164-.717-.37.067-.662.401-.589 2.388-3.036 1.44-1.882.93-1.086-.006-.158h-.055L4.132 18.56l-1.13.146-.487-.456.061-.746.231-.243 1.908-1.312-.006.006z" fill="#D97757" fill-rule="nonzero"></path></svg>',
    "perplexity": '<svg viewBox="0 0 24 24" fill="#161616" fill-rule="evenodd" aria-hidden="true" focusable="false"><path d="M19.785 0v7.272H22.5V17.62h-2.935V24l-7.037-6.194v6.145h-1.091v-6.152L4.392 24v-6.465H1.5V7.188h2.884V0l7.053 6.494V.19h1.09v6.49L19.786 0zm-7.257 9.044v7.319l5.946 5.234V14.44l-5.946-5.397zm-1.099-.08l-5.946 5.398v7.235l5.946-5.234V8.965zm8.136 7.58h1.844V8.349H13.46l6.105 5.54v2.655zm-8.982-8.28H2.59v8.195h1.8v-2.576l6.192-5.62zM5.475 2.476v4.71h5.115l-5.115-4.71zm13.219 0l-5.115 4.71h5.115v-4.71z"></path></svg>',
    "gemini": '<svg viewBox="0 0 24 24" fill="#3186FF" fill-rule="evenodd" aria-hidden="true" focusable="false"><path d="M20.616 10.835a14.147 14.147 0 01-4.45-3.001 14.111 14.111 0 01-3.678-6.452.503.503 0 00-.975 0 14.134 14.134 0 01-3.679 6.452 14.155 14.155 0 01-4.45 3.001c-.65.28-1.318.505-2.002.678a.502.502 0 000 .975c.684.172 1.35.397 2.002.677a14.147 14.147 0 014.45 3.001 14.112 14.112 0 013.679 6.453.502.502 0 00.975 0c.172-.685.397-1.351.677-2.003a14.145 14.145 0 013.001-4.45 14.113 14.113 0 016.453-3.678.503.503 0 000-.975 13.245 13.245 0 01-2.003-.678z" fill="#3186FF"></path><path d="M20.616 10.835a14.147 14.147 0 01-4.45-3.001 14.111 14.111 0 01-3.678-6.452.503.503 0 00-.975 0 14.134 14.134 0 01-3.679 6.452 14.155 14.155 0 01-4.45 3.001c-.65.28-1.318.505-2.002.678a.502.502 0 000 .975c.684.172 1.35.397 2.002.677a14.147 14.147 0 014.45 3.001 14.112 14.112 0 013.679 6.453.502.502 0 00.975 0c.172-.685.397-1.351.677-2.003a14.145 14.145 0 013.001-4.45 14.113 14.113 0 016.453-3.678.503.503 0 000-.975 13.245 13.245 0 01-2.003-.678z" fill="url(#lobe-icons-gemini-0-_R_0_)"></path><path d="M20.616 10.835a14.147 14.147 0 01-4.45-3.001 14.111 14.111 0 01-3.678-6.452.503.503 0 00-.975 0 14.134 14.134 0 01-3.679 6.452 14.155 14.155 0 01-4.45 3.001c-.65.28-1.318.505-2.002.678a.502.502 0 000 .975c.684.172 1.35.397 2.002.677a14.147 14.147 0 014.45 3.001 14.112 14.112 0 013.679 6.453.502.502 0 00.975 0c.172-.685.397-1.351.677-2.003a14.145 14.145 0 013.001-4.45 14.113 14.113 0 016.453-3.678.503.503 0 000-.975 13.245 13.245 0 01-2.003-.678z" fill="url(#lobe-icons-gemini-1-_R_0_)"></path><path d="M20.616 10.835a14.147 14.147 0 01-4.45-3.001 14.111 14.111 0 01-3.678-6.452.503.503 0 00-.975 0 14.134 14.134 0 01-3.679 6.452 14.155 14.155 0 01-4.45 3.001c-.65.28-1.318.505-2.002.678a.502.502 0 000 .975c.684.172 1.35.397 2.002.677a14.147 14.147 0 014.45 3.001 14.112 14.112 0 013.679 6.453.502.502 0 00.975 0c.172-.685.397-1.351.677-2.003a14.145 14.145 0 013.001-4.45 14.113 14.113 0 016.453-3.678.503.503 0 000-.975 13.245 13.245 0 01-2.003-.678z" fill="url(#lobe-icons-gemini-2-_R_0_)"></path><defs><linearGradient gradientUnits="userSpaceOnUse" id="lobe-icons-gemini-0-_R_0_" x1="7" x2="11" y1="15.5" y2="12"><stop stop-color="#08B962"></stop><stop offset="1" stop-color="#08B962" stop-opacity="0"></stop></linearGradient><linearGradient gradientUnits="userSpaceOnUse" id="lobe-icons-gemini-1-_R_0_" x1="8" x2="11.5" y1="5.5" y2="11"><stop stop-color="#F94543"></stop><stop offset="1" stop-color="#F94543" stop-opacity="0"></stop></linearGradient><linearGradient gradientUnits="userSpaceOnUse" id="lobe-icons-gemini-2-_R_0_" x1="3.5" x2="17.5" y1="13.5" y2="12"><stop stop-color="#FABC12"></stop><stop offset=".46" stop-color="#FABC12" stop-opacity="0"></stop></linearGradient></defs></svg>',
    "linkedin": '<svg viewBox="0 0 24 24" fill="#0A66C2" fill-rule="evenodd" aria-hidden="true" focusable="false"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/></svg>',
    "whatsapp": '<svg viewBox="0 0 24 24" fill="#25D366" fill-rule="evenodd" aria-hidden="true" focusable="false"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/></svg>',
}

def footer_solution_links():
    """List every canonical product once, grouped into two balanced columns."""
    catalogue = json.loads((Path(__file__).resolve().parents[1] / "source" / "solution-catalogue.json").read_text(encoding="utf-8"))
    products = {p["name"]: p["href"] for group in catalogue for p in group["products"]}
    columns = [
        [("Offices", ["Managed Offices", "Private Offices", "One-Person Office", "Small Team Office", "Large Team Office", "Full Floor Office", "Day Office"]), ("Enterprise", ["Enterprise & GCC"])],
        [("Coworking", ["Dedicated Desk", "Coworking Access Plans", "Day Pass"]), ("Meetings & events", ["Meeting Rooms", "Training Rooms", "Event Space"]), ("Virtual office", ["Virtual Office"])],
    ]
    names = [name for column in columns for _, entries in column for name in entries]
    if sorted(names) != sorted(products):
        raise SystemExit("Footer must list every workspace solution exactly once")
    return '<div class="we-footer-solution-grid">' + ''.join(
        '<div>'+''.join('<div class="we-footer-link-group"><h5>'+escape(label)+'</h5><ul>'+''.join(
            '<li><a href="'+escape(products[name], quote=True)+'">'+escape(name)+'</a></li>' for name in entries
        )+'</ul></div>' for label, entries in column)+'</div>' for column in columns
    )+'</div>'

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
    footer = f'''<footer class="we-universal-footer">
      <div class="we-footer-inner">
        <div class="we-footer-grid">
          <div class="we-footer-brand"><a href="/" aria-label="Workspace by Emlen home"><img src="{logo}" alt="Workspace by Emlen" width="640" height="85" loading="lazy"></a><p>Flexible workspaces built around your business needs.</p><div class="we-footer-brand-login"><a class="we-footer-login" href="https://dashboard.workspacebyemlen.co.in/" target="_blank" rel="noopener noreferrer">Login <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 3h6v18h-6M3 12h12m-4-4 4 4-4 4"/></svg></a></div></div>
          <nav class="we-footer-solutions" aria-label="Workspace solutions"><h4>Workspace Solutions</h4>{footer_solution_links()}</nav>
          <div class="we-footer-properties"><h4>Properties</h4><ul><li><a href="/locations/">All properties</a></li><li><a href="/workspaces/">Jayanagar</a></li><li><a href="/properties/jp-nagar/">JP Nagar</a></li><li><a href="/properties/bannerghatta-road/">Bannerghatta Road</a></li><li><a href="/properties/arekere/">Arekere</a></li><li><a href="/properties/birmingham/">Birmingham</a></li></ul></div>
          <div class="we-footer-contact"><h4>Contact</h4><ul><li><a href="tel:+919814953954">+91 98149 53954</a></li><li><a href="/workspaces/#faqs">FAQs</a></li></ul></div>
          <div class="we-footer-right"><nav class="we-footer-legal-column" aria-label="Legal policies"><h4>Legal</h4><ul><li><a href="/legal/privacy-policy/">Privacy Policy</a></li><li><a href="/legal/terms-of-use/">Terms and Conditions</a></li><li><a href="/legal/payment-policy/">Payment &amp; Refund</a></li><li><a href="/legal/house-rules/">House Rules</a></li><li><a href="/legal/">All policies</a></li></ul></nav><div class="we-footer-icon-group"><p class="we-footer-icon-label" id="we-footer-follow-label">Follow us</p><div class="we-footer-socials we-footer-follow-row" role="group" aria-labelledby="we-footer-follow-label">{social_icons}</div></div><div class="we-footer-icon-group"><p class="we-footer-icon-label" id="we-footer-ai-label">Ask AI about Emlen</p><div class="we-footer-socials we-footer-ai-row" role="group" aria-labelledby="we-footer-ai-label">{ai_icons}</div></div></div>
        </div>
        {solution_directory()}
        <div class="we-footer-bottom"><small>© Workspace by Emlen. All rights reserved.</small></div>
      </div>
    </footer>'''
    body,n=re.subn(r'<footer\b[^>]*>[\s\S]*?</footer>',lambda _:footer,body,count=1)
    if n!=1:raise SystemExit("Expected one existing footer: "+key)
    return body + '<script>' + DIRECTORY_SCRIPT + '</script>\n'
