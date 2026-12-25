"""category_page_benefits_row_01_Default — category page design element. Reference only; not used by the build."""
from category_base import *  # noqa: F401,F403


def category_page_benefits_row_01_Default():
    return {"element": "Benefit row — alternating text / photo",
            "selector": ".bn-section .bn-row[data-side]",
            "html": '<article class="bn-row" data-side="left"><div class="bn-row-text">'
                    '<h3 class="bn-row-heading">Heading</h3><p class="bn-row-desc">Copy</p>'
                    '<ul class="bn-row-points"><li>Point</li></ul></div>'
                    '<figure class="bn-row-photo"><img alt="" loading="lazy" src="…"></figure></article>',
            "color": {"fg": COLORS["ink"]}, "note": "Side alternates left/right per index."}
