#!/usr/bin/env python3
"""Vendor the shared ecosystem strip and rewrite live pages to the local copy.

The strip is a navigation bar, not page content. Loading it from another GitHub
Pages repository made every manual depend on that repository's deploy and made
SRI pins fragile. The local copy is refreshed deliberately with `--update`.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import os
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VENDOR = ROOT / "shared" / "vendor" / "ecosystem-strip"
VERSION = "20261202-3"
CSS_URL = f"https://cosylanguages.github.io/COSYlanguages/css/ecosystem-strip.css?v={VERSION}"
JS_URL = f"https://cosylanguages.github.io/COSYlanguages/js/ecosystem-strip.js?v={VERSION}"
FILES = {
    "ecosystem-strip.css": CSS_URL,
    "ecosystem-strip.js": JS_URL,
}
TAG_RE = re.compile(r"<(?:link|script)\b[^>]*(?:ecosystem-strip\.(?:css|js))[^>]*>", re.I)


def digest(path: Path) -> str:
    return base64.b64encode(hashlib.sha384(path.read_bytes()).digest()).decode()


def update() -> None:
    VENDOR.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        request = urllib.request.Request(url, headers={"User-Agent": "COSYmanuals-vendor/1"})
        with urllib.request.urlopen(request, timeout=30) as response:
            (VENDOR / name).write_bytes(response.read())
        print(f"{name}: sha384-{digest(VENDOR / name)}")


def target(html: Path, asset: str) -> str:
    if html.relative_to(ROOT).as_posix().startswith(("templates/", "shared/templates/")):
        return f"/COSYmanuals/shared/vendor/ecosystem-strip/{asset}"
    return os.path.relpath(VENDOR / asset, html.parent).replace(os.sep, "/")


def apply() -> int:
    changed = 0
    for html in sorted(ROOT.rglob("*.html")):
        if ".git" in html.parts or "node_modules" in html.parts:
            continue
        source = html.read_text(encoding="utf-8", errors="replace")
        if "ecosystem-strip." not in source:
            continue
        css_target = target(html, "ecosystem-strip.css") + f"?v={VERSION}"
        js_target = target(html, "ecosystem-strip.js") + f"?v={VERSION}"

        def rewrite(match: re.Match[str]) -> str:
            tag = match.group(0)
            tag = re.sub(r'https://cosylanguages\.github\.io/COSYlanguages/css/ecosystem-strip\.css(?:\?v=[^"\']*)?', css_target, tag)
            tag = re.sub(r'https://cosylanguages\.github\.io/COSYlanguages/js/ecosystem-strip\.js(?:\?v=[^"\']*)?', js_target, tag)
            tag = re.sub(r'\s+integrity="[^"]*"', "", tag)
            tag = re.sub(r'\s+crossorigin="[^"]*"', "", tag)
            return tag

        updated = TAG_RE.sub(rewrite, source)
        if updated != source:
            html.write_text(updated, encoding="utf-8")
            changed += 1
    print(f"rewrote {changed} HTML files")
    return changed


def check() -> None:
    missing = [name for name in FILES if not (VENDOR / name).is_file()]
    if missing:
        raise SystemExit(f"missing vendored files: {', '.join(missing)}")
    stale = []
    for html in ROOT.rglob("*.html"):
        if ".git" in html.parts or "node_modules" in html.parts:
            continue
        text = html.read_text(encoding="utf-8", errors="replace")
        if CSS_URL in text or JS_URL in text:
            stale.append(html.relative_to(ROOT).as_posix())
    if stale:
        raise SystemExit(f"{len(stale)} pages still load the cross-repo strip: {stale[:5]}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--update", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.update:
        update()
    if args.apply:
        apply()
    if args.check:
        check()


if __name__ == "__main__":
    main()
