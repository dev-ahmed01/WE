"""enquiry_page_clientele_logo_01_Default — enquiries page design element. Reference only; not used by the build."""
from enquiries_base import *  # noqa: F401,F403


def enquiry_page_clientele_logo_01_Default():
    return {"element": "Clientele logo (enquiry wall)", "selector": "#enquiry-clientele img",
            "html": '<img class="client-logo" alt="Client" loading="lazy" src="…">',
            "note": "Same greyscale→colour behaviour as the home logo wall.",
            "states": ["enquiry_page_clientele_logo_02_HoverColor"]}
