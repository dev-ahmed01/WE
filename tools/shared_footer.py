"""One universal footer. Retain valid page routes and contact details."""
import re
from html import escape
from urllib.parse import urlencode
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

def apply_shared_footer(body,key):
    logo = "/assets/img/workspace-by-emlen-d50fe795.png"
    ai_query = urlencode({"q": "What workspace options does Workspace by Emlen offer? Use https://workspacebyemlen.co.uk/ and other reliable public sources; distinguish confirmed details from estimates."})
    chatgpt_url = escape("https://chatgpt.com/?" + ai_query, quote=True)
    perplexity_url = escape("https://www.perplexity.ai/search?" + ai_query, quote=True)
    footer = f'''<footer class="we-universal-footer">
      <div class="we-footer-inner">
        <div class="we-footer-grid">
          <div class="we-footer-brand"><a href="/" aria-label="Workspace by Emlen home"><img src="{logo}" alt="Workspace by Emlen" width="640" height="85" loading="lazy"></a><p>Flexible workspaces across Bangalore and Birmingham.</p><div class="we-footer-socials" aria-label="Social media and AI tools"><a href="https://in.linkedin.com/company/workspace-by-emlen" aria-label="Workspace by Emlen on LinkedIn" target="_blank" rel="noopener noreferrer"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M5.2 8.5H2v13h3.2zM3.6 2a1.9 1.9 0 1 0 0 3.8 1.9 1.9 0 0 0 0-3.8zM22 13.5c0-3.8-2-5.5-4.7-5.5-2 0-3 1.1-3.5 2V8.5h-3.2v13h3.2v-7.2c0-1.9.9-3 2.5-3 1.5 0 2.3 1.1 2.3 3v7.2H22z"/></svg></a><a href="https://wa.me/919814953954" aria-label="Message Workspace by Emlen on WhatsApp" target="_blank" rel="noopener noreferrer"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20.5 11.7a8.5 8.5 0 0 1-12.6 7.5L3 20.5l1.3-4.8a8.5 8.5 0 1 1 16.2-4z"/><path d="M8.2 7.5c-.6.2-1 1-1 1.8 0 2.7 3.9 6.4 6.7 6.4.8 0 1.6-.4 1.8-1l.2-1-2.7-1.3-.9 1.1c-1.6-.8-2.5-1.7-3.2-3.2l1.1-.9-1.3-2.7z"/></svg></a><a class="we-footer-ai" href="{chatgpt_url}" aria-label="Ask ChatGPT about Workspace by Emlen" title="Ask ChatGPT" target="_blank" rel="noopener noreferrer"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><path d="M4 4h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2h-7l-5 4v-4H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2Z"/><path d="m12 7 1.4 3.6L17 12l-3.6 1.4L12 17l-1.4-3.6L7 12l3.6-1.4Z"/></svg></a><a class="we-footer-ai" href="{perplexity_url}" aria-label="Ask Perplexity about Workspace by Emlen" title="Ask Perplexity" target="_blank" rel="noopener noreferrer"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linejoin="round" aria-hidden="true"><path d="M6 2v15h12V2L6 12h12L6 2ZM12 7v15M4 12h16v8l-8-5-8 5z"/></svg></a></div><div class="we-footer-brand-login"><a class="we-footer-login" href="https://dashboard.workspacebyemlen.co.in/" target="_blank" rel="noopener noreferrer">Login <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 3h6v18h-6M3 12h12m-4-4 4 4-4 4"/></svg></a></div></div>
          <nav aria-label="Footer navigation"><h4>Explore</h4><ul><li><a href="/">Home</a></li><li><a href="/workspaces/">Workspaces</a></li><li><a href="/managed-office/south-bangalore/">Managed Offices</a></li><li><a href="/managed-office/one-person-office/">One Person Office</a></li></ul></nav>
          <div><h4>Locations</h4><ul><li><a href="/locations/">All locations</a></li><li><a href="/locations/#location-jayanagar">Jayanagar, Bangalore</a></li><li><a href="/locations/#location-jp-nagar">JP Nagar, Bangalore</a></li><li><a href="/locations/#location-bannerghatta-road">Bannerghatta Road, Bangalore</a></li><li><a href="/locations/#location-arekere">Arekere, Bangalore</a></li><li><a href="/locations/#location-birmingham">Birmingham, United Kingdom</a></li></ul></div>
          <div><h4>Contact</h4><ul><li><a href="tel:+919814953954">+91 98149 53954</a></li><li><a href="/workspaces/#faqs">FAQs</a></li></ul></div>
          <nav class="we-footer-legal-column" aria-label="Legal policies"><h4>Legal</h4><ul><li><a href="/legal/privacy-policy/">Privacy Policy</a></li><li><a href="/legal/terms-of-use/">Terms and Conditions</a></li><li><a href="/legal/payment-policy/">Payment &amp; Refund</a></li><li><a href="/legal/house-rules/">House Rules</a></li><li><a href="/legal/">All policies</a></li></ul></nav>
        </div>
        <div class="we-footer-bottom"><small>© Workspace by Emlen. All rights reserved.</small></div>
        {solution_directory()}
      </div>
    </footer>'''
    body,n=re.subn(r'<footer\b[^>]*>[\s\S]*?</footer>',lambda _:footer,body,count=1)
    if n!=1:raise SystemExit("Expected one existing footer: "+key)
    return body + '<script>' + DIRECTORY_SCRIPT + '</script>\n'
