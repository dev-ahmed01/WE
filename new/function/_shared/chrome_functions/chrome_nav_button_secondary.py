"""chrome_nav_button_secondary — home page design element. Reference only; not used by the build."""
from chrome_base import *  # noqa: F401,F403


def chrome_nav_button_secondary():
    r = button_record("Talk to our team", "btn-line")
    r["states"] = ["chrome_nav_button_secondary_hover"]
    return r
