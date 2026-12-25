"""chrome_header_minimal_01_LogoOnly — shared minimal header (logo only). Reference only."""
from chrome_base import *  # noqa: F401,F403


def chrome_header_minimal_01_LogoOnly():
    return {
        "element": "Minimal header — logo only (content pages)",
        "selector": "header.legal-original > a > img",
        "html": '<header class="legal-original"><a href="/">'
                '<img src="/assets/img/workspace-by-emlen-d50fe795.png" alt="Workspace by Emlen" width="640" height="85"></a></header>',
        "image": "/assets/img/workspace-by-emlen-d50fe795.png",
        "note": "Logo-only header used on content pages (category, solution, enquiry, legal, the landings, city, country). Links home; no nav links.",
    }
