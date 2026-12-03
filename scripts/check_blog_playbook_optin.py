#!/usr/bin/env python3
"""Validate current blog CTAs and prevent promotion of the retired Playbook.

Keep the historical script path so the existing required CI job continues
to run. The old opt-in destination no longer exists.
"""
from pathlib import Path
from html.parser import HTMLParser
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
BLOG = ROOT / "blog"
errors = []
APPROVED = {"/", "/pricing/"}

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.hrefs.append(dict(attrs).get("href", ""))

if not BLOG.is_dir():
    errors.append("Missing blog directory")
posts = sorted((BLOG / "posts").rglob("index.html"))
if not posts:
    errors.append("Missing article files")

for path in sorted(BLOG.rglob("*.html")):
    html = path.read_text(encoding="utf-8")
    rel = path.relative_to(ROOT)
    if re.search(r"retention\s+playbook|#playbook|Proper-Emails-Complete-Retention-Playbook|free\s+playbook", html, re.I):
        errors.append(f"{rel}: discontinued Playbook promotion or link")
    if path in posts:
        cta = re.search(r'<section class="article-cta">([\s\S]*?)</section>', html)
        if not cta:
            errors.append(f"{rel}: missing article CTA")
            continue
        links = Links()
        links.feed(cta.group(1))
        if not links.hrefs or any(href not in APPROVED for href in links.hrefs):
            errors.append(f"{rel}: use an approved product CTA: {links.hrefs}")
        for href in links.hrefs:
            if href in APPROVED and not (ROOT / href.lstrip("/") / "index.html").is_file():
                errors.append(f"{rel}: CTA target does not exist: {href}")

if errors:
    print("Blog CTA policy violations:")
    for issue in errors:
        print(" -", issue)
    sys.exit(1)
print("PASS: Blog CTAs use current product destinations; retired Playbook is not promoted.")
