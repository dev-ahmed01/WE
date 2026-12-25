"""category_page_enquiry_value_card — category page design element. Reference only; not used by the build."""
from category_base import *  # noqa: F401,F403


def category_page_enquiry_value_card():
    return {"element": "Enquiry value card (we-enquiry-block)", "selector": ".we-enquiry-value",
            "html": '<article class="we-enquiry-value"><svg class="we-value-plus"></svg>'
                    '<h3>Title</h3><p>Copy</p></article>',
            "color": {"fg": COLORS["ink"], "plus": COLORS["red"]}}
