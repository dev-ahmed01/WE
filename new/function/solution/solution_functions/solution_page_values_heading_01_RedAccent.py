"""solution_page_values_heading_01_RedAccent — solution page design element. Reference only; not used by the build."""
from solution_base import *  # noqa: F401,F403


def solution_page_values_heading_01_RedAccent():
    return {"element": "Values heading — 'Why choose <name>.'", "selector": "#solution-values h2",
            "html": '<h2 id="solution-values-title">Why choose <span class="red">One Person Office.</span></h2>',
            "color": {"fg": COLORS["ink"], "accent": COLORS["red"]}}
