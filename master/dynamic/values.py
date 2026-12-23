"""Enquiry value cards — "Why choose <solution>" grid of plus-marked cards."""
from site_builder.pages.city import esc
from dynamic._shared import VALUE_PLUS


def solution_values(data):
    return ('<section id="solution-values" class="we-enquiry-block" aria-labelledby="solution-values-title">'
            '<h2 id="solution-values-title">Why choose <span class="red">' + esc(data["headline"]) + '.</span></h2>'
            '<div class="we-enquiry-values">' + ''.join(
                '<article class="we-enquiry-value">' + VALUE_PLUS + '<h3>' + esc(title) + '</h3><p>' + esc(copy) + '</p></article>'
                for title, copy in data["benefits"]) + '</div></section>')
