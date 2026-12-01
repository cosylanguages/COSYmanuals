#!/usr/bin/env python3
"""Generate sitemap.xml from the page catalog.

  python3 scripts/build_sitemap.py
"""

import json
import os
import re
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG = os.path.join(ROOT, "catalog", "pages.json")
OUT = os.path.join(ROOT, "sitemap.xml")
BASE = "https://cosylanguages.github.io/COSYmanuals/"


def is_noindex(path):
    try:
        with open(os.path.join(ROOT, path), encoding="utf-8", errors="replace") as fh:
            return bool(re.search(r'<meta\s+name=["\']robots["\'][^>]*noindex', fh.read(), re.I))
    except OSError:
        return True


def main():
    with open(CATALOG, encoding="utf-8") as fh:
        data = json.load(fh)
    cols = data["columns"]
    rows = [dict(zip(cols, row)) for row in data["rows"]]
    paths = sorted({
        row["path"] for row in rows
        if row["status"] == "real"
        and row["path"].endswith(".html")
        and row["path"] != "manuals/founder-portal.html"
        and not is_noindex(row["path"])
    })
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    lines.extend("  <url><loc>%s</loc></url>" % escape(BASE + path) for path in paths)
    lines.append("</urlset>")
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
