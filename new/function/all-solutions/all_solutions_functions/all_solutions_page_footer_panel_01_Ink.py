"""all_solutions_page_footer_panel_01_Ink — all_solutions page design element. Reference only; not used by the build."""
from all_solutions_base import *  # noqa: F401,F403


def all_solutions_page_footer_panel_01_Ink():
    return {"element": "Footer panel", "selector": "section.we-footer-panel",
            "html": '<section class="we-footer-panel">… shared footer (see home_design) …</section>',
            "color": {"bg": COLORS["ink"], "fg": COLORS["white"]},
            "note": "Identical footer panel to every page; defined in full on the home catalogue."}
