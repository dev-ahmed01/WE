"""solution_page_hero_button_primary — solution page design element. Reference only; not used by the build."""
from solution_base import *  # noqa: F401,F403


def solution_page_hero_button_primary():
    r = accent_button("Enquire now", href="/enquiry/?solution=managed-office",
                      extra_class="", )
    r["selector"] = "a.btn-yellow#header-enquire"
    r["html"] = '<a class="btn btn-yellow" href="/enquiry/?solution=managed-office" id="header-enquire">Enquire now</a>'
    r["states"] = ["solution_page_hero_button_primary_hover"]
    return r
