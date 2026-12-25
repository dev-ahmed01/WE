"""property_page_map_01_Embed — properties page design element. Reference only; not used by the build."""
from properties_base import *  # noqa: F401,F403


def property_page_map_01_Embed():
    return {"element": "Location map embed", "selector": ".we-map iframe",
            "note": "Google Maps embed of the property location; lazy-loaded."}
