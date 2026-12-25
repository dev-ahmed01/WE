"""country_page_benefits_card — country page design element. Reference only; not used by the build."""
from country_base import *  # noqa: F401,F403


def country_page_benefits_card():
    # benefit = highlight family; geometry from the hub, country keeps markup + accent.
    r = highlight_card("Country benefit card", selector=".benefits-section .benefit-card",
                       radius="16px", hover_state="country_page_benefits_card_hover")
    r["html"] = '<article class="benefit-card"><h3>Heading</h3><p>Copy</p></article>'
    r["color"]["accent"] = COLORS["red"]
    return r
