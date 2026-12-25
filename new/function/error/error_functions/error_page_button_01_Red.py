"""error_page_button_01_Red — error page design element. Reference only; not used by the build."""
from error_base import *  # noqa: F401,F403


def error_page_button_01_Red():
    return {"element": "404 CTA — back to home", "selector": ".error a.btn-red",
            "html": '<a class="btn btn-red" href="/">Back to home</a>',
            "color": {"bg": COLORS["red"], "fg": COLORS["white"]},
            "box": {"height": "50px", "radius": "13px", "pad": "12px 22px"},
            "type": {"family": "Poppins", "weight": 600, "size": "13px"},
            "shadow": "0 8px 18px rgba(237,32,36,.16)",
            "states": ["error_page_button_02_HoverOnRed"]}
