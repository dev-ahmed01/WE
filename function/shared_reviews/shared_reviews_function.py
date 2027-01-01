"""Site-wide reviews used by every marked testimonial carousel."""
from shared_reviews_template import SECTIONS
MODULE = 'shared_reviews'
SINGLETON = True
ADMIN_FORM = [
 {'name':'spotlight_quote', 'label':'Spotlight review quote', 'type':'textarea'},
 {'name':'spotlight_author', 'label':'Spotlight reviewer name', 'type':'text'},
 {'name':'spotlight_role', 'label':'Spotlight reviewer company', 'type':'text'},
 {'name':'reviews', 'label':'Rotating testimonials', 'type':'repeater'},
]
DATABASE_TABLE = {'name':'shared_reviews','columns':[{'name':f['name'],'type':'json' if f['type']=='repeater' else 'text'} for f in ADMIN_FORM]}
DEFAULTS = {'spotlight_quote':'The best you can ask for in the heart of Jayanagar, near main road, yet very quiet. I thoroughly enjoy coming to office and look forward to meet amazing people especially the staff at Emlen.', 'spotlight_author':'Saandeep K Das','spotlight_role':'Upman Placements Pvt Ltd','reviews':[]}
def template():
    return SECTIONS
