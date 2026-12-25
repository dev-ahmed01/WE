"""How-it-works steps section — "Your workspace, made simple"."""
from site_builder.pages.city import esc
from site_builder.paths import PAGES


def solution_steps(data):
    illustration = (PAGES / "solution/content/steps-illustration.html").read_text(encoding="utf-8")
    items = []
    for index, (heading, desc) in enumerate(data["steps"], start=1):
        items.append(
            '<li class="hs-step" data-step="' + str(index) + '"><article class="hs-card">'
            '<span class="hs-step-num" aria-hidden="true">0' + str(index) + '</span>'
            '<h3>' + esc(heading) + '</h3><p>' + esc(desc) + '</p></article></li>')
    return ('<section aria-labelledby="stepsTitle" class="steps-section" id="how-it-works"><div class="hs-inner">'
            '<div class="hs-head"><header class="steps-heading"><p class="steps-kicker">HOW TO GET STARTED</p>'
            '<h2 id="stepsTitle">Your workspace, <span class="red">made simple.</span></h2></header>'
            '<div class="hs-cta"><a class="btn btn-red" href="tel:+919814953954">Talk with us</a></div></div>'
            '<ol class="hs">' + ''.join(items) + '</ol></div>'
            '<div class="hs-stage">' + illustration + '</div></section>')
