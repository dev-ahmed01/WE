"""solution_page_hero_offer_ticket — solution page design element. Reference only; not used by the build."""
from solution_base import *  # noqa: F401,F403


def solution_page_hero_offer_ticket():
    return {"element": "Hero '1 month rent free' offer ticket", "selector": ".hero-ticket",
            "html": '<div class="hero-ticket"><div class="ticket-title">Get <strong>1 month rent free</strong></div>'
                    '<button class="ticket-unlock" id="unlock-offer" type="button">Unlock offer</button></div>',
            "color": {"accent": COLORS["red"]},
            "states": ["solution_page_hero_button_primary_hover"]}
