"""error_page_message_01_Muted — error page design element. Reference only; not used by the build."""
from error_base import *  # noqa: F401,F403


def error_page_message_01_Muted():
    return {"element": "404 supporting message", "selector": ".error p",
            "html": '<p>The page you were looking for isn\'t here anymore.</p>',
            "color": {"fg": COLORS["muted"]}, "type": {"family": "Poppins", "weight": 400}}
