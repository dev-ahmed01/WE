"""Shared site-wide statistics and value-proposition copy for Why Us / enquiry."""
from shared_experience_template import SECTIONS
MODULE = 'shared_experience'
SINGLETON = True
ADMIN_FORM = [
    {'name': 'stat_companies_label', 'label': 'Companies label', 'type': 'text'},
    {'name': 'stat_companies_value', 'label': 'Companies number', 'type': 'text'},
    {'name': 'stat_seats_label', 'label': 'Seats label', 'type': 'text'},
    {'name': 'stat_seats_value', 'label': 'Seats number', 'type': 'text'},
    {'name': 'stat_years_label', 'label': 'Years label', 'type': 'text'},
    {'name': 'stat_years_value', 'label': 'Years number', 'type': 'text'},
]
for i in range(1, 5):
    ADMIN_FORM += [
        {'name': f'value{i}_title', 'label': f'Why us {i} heading', 'type': 'text'},
        {'name': f'value{i}_copy', 'label': f'Why us {i} description', 'type': 'textarea'},
    ]
DATABASE_TABLE = {'name': 'shared_experience', 'columns': [
    {'name': f['name'], 'type': 'text'} for f in ADMIN_FORM
]}
DEFAULTS = {
    'stat_companies_label':'Companies Assisted','stat_companies_value':'109+',
    'stat_seats_label':'Seats','stat_seats_value':'500+',
    'stat_years_label':'Years of Experience','stat_years_value':'2+',
    'value1_title':'No Deception in Dealing','value1_copy':'Straightforward conversations and honest dealings.',
    'value2_title':'No Unnecessary Constraints','value2_copy':'Flexible workspace options built around your business.',
    'value3_title':'No Compromise on Quality','value3_copy':'A workplace designed for a dependable everyday experience.',
    'value4_title':'No Hidden Terms & Charges','value4_copy':'Clear pricing and transparent terms, so you know what to expect before committing.'
}
def template():
    return SECTIONS
