"""One universal footer. Retain valid page routes, enquiry jumps and contact details."""
import re
from html import escape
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
        uk = "".join('<li><a href="' + escape(BIRMINGHAM, quote=True) + '">' + escape(name) + ' in Birmingham <span class="we-footer-enquiry-note">— enquire</span></a></li>' for name, _ in products)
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
    enquiry = "#enquire" if key == "home" else ("/workspaces/#enquiry" if key == "legal" else "#enquiry")
    logo = "/assets/img/workspace-by-emlen-d50fe795.png"
    footer = f'''<footer class="we-universal-footer">
      <div class="we-footer-inner">
        {solution_directory()}
        <div class="we-footer-grid">
          <div class="we-footer-brand"><a href="/" aria-label="Workspace by Emlen home"><img src="{logo}" alt="Workspace by Emlen" width="640" height="85" loading="lazy"></a><p>Flexible workspaces across Bangalore and Birmingham.</p></div>
          <nav aria-label="Footer navigation"><h4>Explore</h4><ul><li><a href="/">Home</a></li><li><a href="/workspaces/">Workspaces</a></li><li><a href="/managed-office/south-bangalore/">Managed Offices</a></li><li><a href="/managed-office/one-person-office/">One Person Office</a></li></ul></nav>
          <div><h4>Locations</h4><ul><li><a href="/locations/">All locations</a></li><li><a href="/locations/#location-jayanagar">Jayanagar</a></li><li><a href="/locations/#location-jp-nagar">JP Nagar</a></li><li><a href="/locations/#location-bannerghatta-road">Bannerghatta Road</a></li><li><a href="/locations/#location-arekere">Arekere</a></li><li><a href="/locations/#location-birmingham">Birmingham</a></li></ul></div>
          <div><h4>Contact</h4><ul><li><a href="tel:+919814953954">+91 98149 53954</a></li><li><a href="{enquiry}">Enquire now</a></li><li><a href="/workspaces/#faqs">FAQs</a></li><li><a href="/legal/">Legal</a></li></ul></div>
        </div>
        <div class="we-footer-bottom"><div class="we-footer-legal"><a href="/legal/privacy-policy/">Privacy Policy</a><a href="/legal/terms-of-use/">Terms and Conditions</a><a href="/legal/payment-policy/">Payment &amp; Refund</a><a href="/legal/house-rules/">House Rules</a></div><small>© Workspace by Emlen. All rights reserved.</small></div>
      </div>
    </footer>'''
    body,n=re.subn(r'<footer\b[^>]*>[\s\S]*?</footer>',lambda _:footer,body,count=1)
    if n!=1:raise SystemExit("Expected one existing footer: "+key)
    return body + '<script>' + DIRECTORY_SCRIPT + '</script>\n'
