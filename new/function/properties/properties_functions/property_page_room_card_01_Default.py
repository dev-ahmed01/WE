"""property_page_room_card_01_Default — properties page design element. Reference only; not used by the build."""
from properties_base import *  # noqa: F401,F403


def property_page_room_card_01_Default():
    return {"element": "Room / plan card", "selector": ".we-rooms .room-card",
            "html": '<article class="room-card"><h3>Private office</h3><p class="room-price">From £X / mo</p>'
                    '<a class="btn btn-red" href="/enquiry/">Enquire</a></article>',
            "color": {"bg": COLORS["white"], "border": COLORS["line"], "price": COLORS["red"]},
            "box": {"radius": "16px"}, "states": ["property_page_room_card_02_HoverLift"]}
