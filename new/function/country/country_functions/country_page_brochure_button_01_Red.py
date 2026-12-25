"""country_page_brochure_button_01_Red — country page design element. Reference only; not used by the build."""
from country_base import *  # noqa: F401,F403


def country_page_brochure_button_01_Red():
    return {"element": "Brochure download button", "selector": ".we-brochure-section a.btn-red",
            "html": '<a class="btn btn-red" href="#">Download brochure</a>',
            "color": {"bg": COLORS["red"], "fg": COLORS["white"]}, "box": {"height": "50px", "radius": "13px"},
            "states": ["country_page_brochure_button_02_HoverOnRed"]}
