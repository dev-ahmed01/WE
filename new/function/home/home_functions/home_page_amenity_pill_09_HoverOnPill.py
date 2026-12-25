"""home_page_amenity_pill_09_HoverOnPill — home page design element. Reference only; not used by the build."""
from home_base import *  # noqa: F401,F403


def home_page_amenity_pill_09_HoverOnPill():
    return {"element": "Hero amenity pill — hover state", "state_of": "amenity pill",
            "trigger": ":hover, :focus-visible", "motion": "lifts; expands to show description",
            "color": {"bg": COLORS["white"], "border": COLORS["line"]}}
