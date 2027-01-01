"""Site-wide reviews used by every marked testimonial carousel."""
from shared_reviews_template import SECTIONS
MODULE = 'shared_reviews'
SINGLETON = True
ADMIN_FORM = [{'name':'reviews', 'label':'Reviews', 'type':'repeater'}]
DATABASE_TABLE = {'name':'shared_reviews','columns':[{'name':'reviews','type':'json'}]}
DEFAULTS = {'reviews':[]}
def template():
    return SECTIONS
