# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""The math formula and AI assistant guide pages have a share image of their own (website scripts/og/pages.json).

A page missing from pages.json borrows the image of its parent guide. scripts/render-og-images.py renders the image
and writes the meta tags; the ?v= of the tags is the sha256 of the image, so a re-rendered image needs new tags."""
import hashlib
import json
import os
import unittest

from _paths import ROOT

SITE = os.path.join(ROOT, "website", "office.hasontech.vn")
PAGES = ("cong-thuc-toan", "tro-ly-ai")


class WebsiteOgPages(unittest.TestCase):
    def test_guide_pages_have_their_own_share_image(self):
        with open(os.path.join(SITE, "scripts", "og", "pages.json"), encoding="utf-8") as handle:
            entries = {entry["html"]: entry for entry in json.load(handle)["pages"]}
        for name in PAGES:
            with self.subTest(page=name):
                entry = entries[f"huong-dan/{name}/index.html"]
                self.assertEqual((entry["slug"], entry["url"]), (f"huong-dan-{name}", f"/huong-dan/{name}/"))
                with open(os.path.join(SITE, "assets", "img", "og", entry["slug"] + ".jpg"), "rb") as handle:
                    image = handle.read()
                self.assertTrue(image.startswith(b"\xff\xd8"))
                self.assertLessEqual(len(image), 300 * 1024)
                url = (f"https://office.hasontech.vn/assets/img/og/{entry['slug']}.jpg"
                       f"?v={hashlib.sha256(image).hexdigest()[:8]}")
                with open(os.path.join(SITE, entry["html"]), encoding="utf-8") as handle:
                    head = handle.read().split("</head>")[0]
                self.assertIn(f'<meta property="og:image" content="{url}">', head)
                self.assertIn(f'<meta name="twitter:image" content="{url}">', head)


if __name__ == "__main__":
    unittest.main()
