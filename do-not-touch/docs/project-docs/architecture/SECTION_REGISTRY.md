# Section registry

Source of truth: `master.spec.json.sections`. IDs are permanent ASCII four-letter identifiers; shared sections use G prefix. Present source indicates the approved markup or composer responsible, not a new independent implementation. Many existing DOM sections lack `data-we-section`; the registry records this explicitly. During migration, attach `data-we-section="<ID>"` to the rendered outer section while retaining existing `id`, selectors and data attributes. A section used by several families is global only when its actual implementation is shared; visual similarity alone does not qualify.

| ID | Section | Templates | Existing source |
| --- | --- | --- | --- |
| HSHR | Home hero | MT-H | `pages/home/master.html` |
| HSCL | Clientele | MT-H | `pages/home/master.html` |
| HSSO | Solutions | MT-H | `pages/home/master.html` |
| HSLM | Lead magnet | MT-H | `pages/home/master.html` |
| HSLO | Locations | MT-H | `pages/home/master.html` |
| HSTE | Testimonials | MT-H | `pages/home/master.html` |
| GSEQ | Enquiry | MT-H, MT-S, MT-C, MT-P, MT-CT, MT-CN, MT-E | `source/components/forms/enquiry.html` |
| GSFQ | FAQs | MT-H, MT-S, MT-C, MT-P, MT-CT, MT-CN, MT-E | `do-not-touch/source/site_builder/pipeline.py` |
| SSHR | Solution hero | MT-S | `source/pages/one-person/master.html` |
| SSVL | Value highlights | MT-S | `source/pages/one-person/master.html` |
| SSOP | Options | MT-S | `source/pages/one-person/master.html` |
| SSCN | Consultation | MT-S | `source/pages/one-person/master.html` |
| SSBN | Benefits | MT-S | `source/pages/one-person/master.html` |
| SSST | Steps | MT-S | `source/pages/one-person/master.html` |
| SSLO | Locations | MT-S | `source/pages/one-person/master.html` |
| SSTE | Testimonials | MT-S | `do-not-touch/source/site_builder/pages/solution.py` |
| CSHR | Category hero | MT-C | `source/pages/managed-office/master.html` |
| CSHL | Highlights | MT-C | `source/pages/managed-office/highlight-cards.html` |
| CSSL | Solutions | MT-C | `source/pages/managed-office/master.html` |
| CSOT | Other solutions | MT-C | `source/pages/managed-office/master.html` |
| CSLM | Consultation | MT-C | `source/pages/managed-office/master.html` |
| CSBN | Benefits | MT-C | `source/pages/managed-office/master.html` |
| PSHR | Property hero | MT-P | `source/pages/workspaces/master.html` |
| PSGL | Gallery | MT-P | `source/pages/workspaces/master.html` |
| PSAB | Property about | MT-P | `do-not-touch/source/site_builder/pipeline.py` |
| PSHL | Highlights | MT-P | `source/pages/workspaces/master.html` |
| PSAM | Amenities | MT-P | `source/pages/workspaces/master.html` |
| PSLO | Location details | MT-P | `source/pages/workspaces/master.html` |
| PSSO | Solutions | MT-P | `do-not-touch/source/site_builder/pipeline.py` |
| PSLM | Lead magnet | MT-P | `do-not-touch/source/site_builder/pipeline.py` |
| PSTE | Testimonials | MT-P | `source/pages/workspaces/master.html` |
| CTHR | City hero | MT-CT | `do-not-touch/source/site_builder/pages/city.py` |
| CTHL | Highlights | MT-CT | `do-not-touch/source/site_builder/pages/city.py` |
| CTSO | Solutions | MT-CT | `do-not-touch/source/site_builder/pages/city.py` |
| CTLO | Locations | MT-CT | `do-not-touch/source/site_builder/pages/city.py` |
| CNHR | Country hero | MT-CN | `do-not-touch/source/site_builder/pages/country.py` |
| CNPR | Presence | MT-CN | `do-not-touch/source/site_builder/pages/country.py` |
| CNSO | Solutions | MT-CN | `do-not-touch/source/site_builder/pages/country.py` |
| CNLO | Locations | MT-CN | `do-not-touch/source/site_builder/pages/country.py` |
| ESHR | Enquiry introduction | MT-E | `do-not-touch/source/site_builder/pipeline.py` |
| ESCL | Clientele | MT-E | `do-not-touch/source/site_builder/pipeline.py` |
| ESLO | Locations | MT-E | `do-not-touch/source/site_builder/pipeline.py` |
| LSHR | Legal introduction | MT-L | `source/pages/legal/master.html` |
| LSBD | Legal body | MT-L | `source/pages/legal/legal-terms-of-use.html` |
| DLHR | Locations introduction | MT-DL | `do-not-touch/source/site_builder/pipeline.py` |
| DLFI | Locations filters | MT-DL | `source/pages/locations/locations-directory.js` |
| DLRS | Locations results | MT-DL | `do-not-touch/source/site_builder/pipeline.py` |
| DSHR | Solutions introduction | MT-DS | `do-not-touch/source/site_builder/pipeline.py` |
| DSGR | Solution groups | MT-DS | `source/data/solutions.json` |
| DRHR | Search introduction | MT-DR | `do-not-touch/source/site_builder/pipeline.py` |
| DRFI | Search filters | MT-DR | `source/pages/locations/locations-directory.js` |
| DRRS | Search results | MT-DR | `do-not-touch/source/site_builder/pipeline.py` |
