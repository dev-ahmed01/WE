"""all_solutions_page_nav_logo_01_Default — all_solutions page design element. Reference only; not used by the build."""
from all_solutions_base import *  # noqa: F401,F403


def all_solutions_page_nav_logo_01_Default():
    return {
        "element": "Brand logo — Workspace by Emlen",
        "selector": "a.brand > img",
        "html": '<a class="brand" href="/" aria-label="Workspace by Emlen home">'
                '<img src="/assets/img/workspace-by-emlen-d50fe795.png" alt="Workspace by Emlen"></a>',
        "image": "/assets/img/workspace-by-emlen-d50fe795.png",
        "note": "Same wordmark as every page; links home.",
    }
