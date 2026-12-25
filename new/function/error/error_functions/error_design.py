"""Error (404) page element catalogue (public/404.html).

A centred, minimal page: a large heading, a short message and a CTA back to the
site. Design function per element. Reference only — not imported by the build.
Nav/footer shared; see new/functions/home/home_design.py.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from _design_system import COLORS  # noqa: E402

def error_page_heading_01_Ink():
    return {"element": "404 heading — 'This page has moved out.'",
            "selector": ".error h1",
            "html": '<h1>This page has moved out.</h1>',
            "color": {"fg": COLORS["ink"]}, "type": {"family": "Bricolage Grotesque", "weight": 700},
            "note": "Centred; the largest element on the page."}

def error_page_message_01_Muted():
    return {"element": "404 supporting message", "selector": ".error p",
            "html": '<p>The page you were looking for isn\'t here anymore.</p>',
            "color": {"fg": COLORS["muted"]}, "type": {"family": "Poppins", "weight": 400}}

def error_page_button_01_Red():
    return {"element": "404 CTA — back to home", "selector": ".error a.btn-red",
            "html": '<a class="btn btn-red" href="/">Back to home</a>',
            "color": {"bg": COLORS["red"], "fg": COLORS["white"]},
            "box": {"height": "50px", "radius": "13px", "pad": "12px 22px"},
            "type": {"family": "Poppins", "weight": 600, "size": "13px"},
            "shadow": "0 8px 18px rgba(237,32,36,.16)",
            "states": ["error_page_button_02_HoverOnRed"]}

def error_page_button_02_HoverOnRed():
    return {"element": "404 CTA — hover state", "state_of": "error_page_button_01_Red",
            "trigger": ":hover, :focus-visible", "color": {"bg": COLORS["red"], "fg": COLORS["white"]},
            "motion": "glow shadow retained; 0.22s ease"}
