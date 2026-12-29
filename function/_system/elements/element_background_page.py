"""element_background_page — shared element (page surface). Reference only; not used by the build."""
from element_base import *  # noqa: F401,F403


def element_background_page():
    return background_record("Page surface", "page / highlight",
                             "html#we-site body, .section",
                             COLORS["surface"],
                             note="--we-surface #FFFAF7; the base canvas behind every section.")
