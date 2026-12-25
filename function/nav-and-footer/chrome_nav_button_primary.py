"""chrome_nav_button_primary — home page design element. Reference only; not used by the build."""
from chrome_base import *  # noqa: F401,F403


def chrome_nav_button_primary():
    r = button_record("Enquire now", "btn-red")
    r["states"] = ["chrome_nav_button_primary_hover"]
    return r
