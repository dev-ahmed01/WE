"""home_page_nav_logo_01_Default — home page design element. Reference only; not used by the build."""
from home_base import *  # noqa: F401,F403


def home_page_nav_logo_01_Default():
    return {
        "element": "Brand logo — Workspace by Emlen",
        "selector": "a.brand > img",
        "html": '<a class="brand" href="/" aria-label="Workspace by Emlen home">'
                '<img src="/assets/img/workspace-by-emlen-d50fe795.png" alt="Workspace by Emlen"></a>',
        "image": "/assets/img/workspace-by-emlen-d50fe795.png",
        "note": "Wordmark lockup; links to /. Left-aligned in the sticky nav.",
    }
