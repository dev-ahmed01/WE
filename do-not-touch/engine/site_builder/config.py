"""Site-wide constants: brand, contact details, and the deploy-time robots policy.

Extracted from do-not-touch/source/site_builder/pipeline.py (Stage 2 pipeline refactor).
Values are unchanged byte-for-byte; only their location moved.
"""
import os

SITE_URL = os.environ.get("EMLEN_SITE_URL", "https://workspacebyemlen.co.uk")
PHONE_TEL = "+919814953954"
PHONE_PRETTY = "+91 98149 53954"
BRAND_RED = "#ED2024"

# The .co.uk preview is not intended for crawler visits. Deny crawling through
# robots.txt and retain noindex/nofollow metadata if the pages are accessed.
ROBOTS_POLICY = "noindex, nofollow, noarchive, nosnippet, noimageindex"

HOME_DESCRIPTION = ("Flexible, fully managed workspaces in South Bengaluru: private offices, coworking and team "
                    "offices in Jayanagar, JP Nagar, Bannerghatta Road and Arekere.")
