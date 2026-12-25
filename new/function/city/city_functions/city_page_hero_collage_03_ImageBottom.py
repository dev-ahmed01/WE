"""city_page_hero_collage_03_ImageBottom — city page design element. Reference only; not used by the build."""
from city_base import *  # noqa: F401,F403


def city_page_hero_collage_03_ImageBottom():
    return {"element": "Hero collage photo 3 (bottom, overlapping)",
            "selector": ".we-hero-collage .we-hero-collage-img:nth-child(3) img",
            "html": '<figure class="we-hero-collage-img"><img alt="" loading="lazy" '
                    'src="/assets/img/private-meeting-room-ca25c712.webp"></figure>', "box": {"radius": "16px"}}
