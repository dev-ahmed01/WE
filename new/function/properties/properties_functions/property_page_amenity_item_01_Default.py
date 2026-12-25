"""property_page_amenity_item_01_Default — properties page design element. Reference only; not used by the build."""
from properties_base import *  # noqa: F401,F403


def property_page_amenity_item_01_Default():
    return {"element": "Amenity item (e.g. 'High-speed WiFi')", "selector": ".we-amenities .amenity",
            "html": '<li class="amenity"><span class="amenity-icon"></span>High-speed WiFi</li>',
            "color": {"fg": COLORS["ink"], "icon": COLORS["red"]},
            "note": "Icon + label grid; icon tinted brand red."}
