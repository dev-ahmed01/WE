"""city_page_hero_collage_01_ImageTop — city page design element. Reference only; not used by the build."""
from city_base import *  # noqa: F401,F403


def city_page_hero_collage_01_ImageTop():
    return {"element": "Hero collage photo 1 (top-right, overlapping)",
            "selector": ".we-hero-collage .we-hero-collage-img:nth-child(1) img",
            "html": '<figure class="we-hero-collage-img"><img alt="" decoding="async" loading="lazy" '
                    'src="/assets/img/welcome-area-712a74c1.webp"></figure>',
            "box": {"radius": "16px", "shadow": "layered card shadow"},
            "note": "Three generic workspace photos, absolutely positioned, overlapping; no labels."}
