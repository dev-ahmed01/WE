"""Benefits section — "A workspace that works around you".

Design code for the detailed benefit rows (alternating text / photo rows under
a "BENEFITS" eyebrow). Shared verbatim by the solution, property and category
pages, so its design lives here in one place.
"""
from site_builder.pages.city import esc

# The four real interior photos used in the approved One-Person Office
# "A workspace that works around you" benefits section. Reused verbatim
# (same files, same alt text) across every page that shows this section --
# no new photos.
BENEFIT_PHOTOS = [
    ("/assets/img/img-58b92861.jpg", "A warm, fully furnished private office with desk, laptop and chair"),
    ("/assets/img/a-quiet-private-office-workspace-with-desk-and-g-07f0d268.jpg", "A quiet private office workspace with desk and glass partition"),
    ("/assets/img/a-tidy-serviced-office-interior-with-desk-chair--2d11a7d7.jpg", "A tidy serviced office interior with desk, chair and plant"),
    ("/assets/img/furnished-small-team-office-with-desk-and-chairs-32edef95.jpg", "A premium glass-enclosed office meeting area with modern furnishings"),
]


def solution_benefits_detail(data):
    rows = []
    for index, (heading, desc, bullets) in enumerate(data["detail_benefits"]):
        side = "left" if index % 2 == 0 else "right"
        img, alt = BENEFIT_PHOTOS[index % len(BENEFIT_PHOTOS)]
        rows.append(
            '<article class="bn-row" data-side="' + side + '"><div class="bn-row-text">'
            '<h3 class="bn-row-heading">' + esc(heading) + '</h3><p class="bn-row-desc">' + esc(desc) + '</p>'
            '<ul class="bn-row-points">' + ''.join('<li>' + esc(b) + '</li>' for b in bullets) + '</ul></div>'
            '<figure class="bn-row-photo"><img alt="' + esc(alt) + '" decoding="async" loading="lazy" src="' + esc(img) + '"/></figure></article>')
    return ('<section aria-labelledby="benefits-title" class="bn-section" id="benefits"><div class="container">'
            '<header class="bn-head"><div class="eyebrow">BENEFITS</div>'
            '<h2 id="benefits-title" class="bn-heading"><span class="bn-heading-line">A workspace that</span> '
            '<span class="bn-heading-line bn-heading-line--accent">works around you.</span></h2>'
            '<p class="section-intro">Everything designed to make it easier to choose, move in and settle into your ' + esc(data["headline"]) + '.</p>'
            '</header><div class="bn-rows">' + ''.join(rows) + '</div></div></section>')
