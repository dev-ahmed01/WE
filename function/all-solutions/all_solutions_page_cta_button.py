"""all_solutions_page_cta_button — all_solutions page design element. Reference only; not used by the build."""
from all_solutions_base import *  # noqa: F401,F403


def all_solutions_page_cta_button():
    r = primary_button("Start an enquiry")
    r["selector"] = "section.needs-cta a.btn-red"
    r["states"] = ["all_solutions_page_cta_button_hover"]
    return r
