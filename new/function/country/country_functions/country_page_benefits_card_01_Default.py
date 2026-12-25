"""country_page_benefits_card_01_Default — country page design element. Reference only; not used by the build."""
from country_base import *  # noqa: F401,F403


def country_page_benefits_card_01_Default():
    return {"element": "Country benefit card", "selector": ".benefits-section .benefit-card",
            "html": '<article class="benefit-card"><h3>Heading</h3><p>Copy</p></article>',
            "color": {"bg": COLORS["white"], "border": COLORS["line"], "accent": COLORS["red"]},
            "box": {"radius": "16px"}, "states": ["country_page_benefits_card_02_HoverLift"]}
