"""all_solutions_page_cta_heading — all_solutions page design element. Reference only; not used by the build."""
from all_solutions_base import *  # noqa: F401,F403


def all_solutions_page_cta_heading():
    return {"element": "CTA heading", "selector": "section.needs-cta h2",
            "html": "<h2>Tell us what your team needs</h2>", "color": {"fg": COLORS["ink"]}}
