"""location_page_country_group_01_Heading — all_locations page design element. Reference only; not used by the build."""
from all_locations_base import *  # noqa: F401,F403


def location_page_country_group_01_Heading():
    return {"element": "Country group heading (groups WE codes by country)",
            "selector": ".we-location-country > h2", "color": {"fg": COLORS["ink"]}}
