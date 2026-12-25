"""city_page_hero_collage_02_ImageMid — city page design element. Reference only; not used by the build."""
from city_base import *  # noqa: F401,F403


def city_page_hero_collage_02_ImageMid():
    return {"element": "Hero collage photo 2 (mid, overlapping)",
            "selector": ".we-hero-collage .we-hero-collage-img:nth-child(2) img",
            "html": '<figure class="we-hero-collage-img"><img alt="" loading="lazy" '
                    'src="/assets/img/workstations-2d09a12b.jpg"></figure>', "box": {"radius": "16px"}}
