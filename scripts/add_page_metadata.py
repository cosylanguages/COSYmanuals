#!/usr/bin/env python3
"""Add a non-empty meta description and a self-referencing canonical link.

The generated manuals grew page by page, so 2,500+ pages have a title but no
description and almost none have a canonical URL. This script derives a short,
useful description from the title and the first readable paragraph, then adds
the canonical URL for the page's public GitHub Pages address.

Run:
    python3 scripts/add_page_metadata.py --check
    python3 scripts/add_page_metadata.py --apply
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://cosylanguages.github.io/COSYmanuals/"
EXCLUDE_PREFIXES = ("docs/", "templates/", "shared/templates/", "node_modules/", ".git/")

TITLE = re.compile(r"<title\b[^>]*>(.*?)</title>", re.I | re.S)
DESC = re.compile(r'<meta\b[^>]*\bname=["\']description["\'][^>]*>', re.I)
DESC_CONTENT = re.compile(r'\bcontent=["\']([^"\']*)["\']', re.I)
CANONICAL = re.compile(r'<link\b[^>]*\brel=["\']canonical["\'][^>]*>', re.I)
CANONICAL_HREF = re.compile(r'\bhref=["\']([^"\']*)["\']', re.I)
HEAD_CLOSE = re.compile(r"</head\s*>", re.I)
FAVICON = re.compile(r'<link\b[^>]*\brel=["\'](?:shortcut\s+)?icon["\'][^>]*>', re.I)
FAVICON_HREF = re.compile(r'\bhref=["\']([^"\']*)["\']', re.I)
FAVICON_FILE = ROOT / "favicon.svg"
TITLE_CLOSE = re.compile(r"</title\s*>", re.I)
MAIN = re.compile(r"<main\b[^>]*>(.*?)</main>", re.I | re.S)
PARAGRAPH = re.compile(r"<p\b([^>]*)>(.*?)</p>", re.I | re.S)
TAG = re.compile(r"<[^>]+>")
SPACE = re.compile(r"\s+")


def clean(fragment: str) -> str:
    return SPACE.sub(" ", html.unescape(TAG.sub(" ", fragment))).strip()


def page_title(source: str) -> str:
    match = TITLE.search(source)
    if match:
        title = clean(match.group(1))
        if title:
            return title
    match = re.search(r"<h1\b[^>]*>(.*?)</h1>", source, re.I | re.S)
    return clean(match.group(1)) if match else "COSYmanuals language lesson"


def first_paragraph(source: str) -> str:
    main = MAIN.search(source)
    scope = main.group(1) if main else source
    for match in PARAGRAPH.finditer(scope):
        attrs, body = match.group(1), match.group(2)
        if re.search(r'class=["\'][^"\']*(?:print-key|celebration-msg|sr-only|quiz-|qopt|pager)', attrs, re.I):
            continue
        text = clean(body)
        if len(text) >= 40:
            return text
    return ""


def description(source: str, title: str) -> str:
    if "Page Moved" in title:
        return "This page has moved to a new location in the COSYmanuals language library."
    paragraph = first_paragraph(source)
    if paragraph and paragraph.lower() not in {"content under review", "this page has moved."}:
        text = paragraph
    else:
        text = f"{title}. A free COSYmanuals language lesson."
    if len(text) > 158:
        text = text[:155].rsplit(" ", 1)[0].rstrip(" ,;:.") + "…"
    return text


def canonical_for(path: Path) -> str:
    rel = path.relative_to(ROOT).as_posix()
    if rel == "index.html":
        return SITE
    if rel.endswith("/index.html"):
        rel = rel[: -len("index.html")]
    return SITE + quote(rel, safe="/-._~")


def canonical_ok(source: str, expected: str) -> bool:
    for match in CANONICAL.finditer(source):
        href = CANONICAL_HREF.search(match.group(0))
        if href and href.group(1).strip() == expected:
            return True
    return False


def has_value(pattern: re.Pattern, source: str, value: re.Pattern) -> bool:
    for match in pattern.finditer(source):
        value_match = value.search(match.group(0))
        if value_match and value_match.group(1).strip():
            return True
    return False


def favicon_for(path: Path) -> str:
    return os.path.relpath(FAVICON_FILE, path.parent).replace(os.sep, "/")


def process(path: Path, apply: bool) -> str | None:
    source = path.read_text(encoding="utf-8", errors="replace")
    if "cosy-legacy-redirect" in source:
        return "legacy-redirect"
    if "</head>" not in source.lower():
        return "no-head"
    changed = False
    title = page_title(source)
    desc = description(source, title)
    canonical = canonical_for(path)

    if not has_value(DESC, source, DESC_CONTENT):
        tag = f'<meta name="description" content="{html.escape(desc, quote=True)}">'
        existing = DESC.search(source)
        if existing:
            source = source[: existing.start()] + tag + source[existing.end() :]
        else:
            title_match = TITLE_CLOSE.search(source)
            if title_match:
                source = source[: title_match.end()] + "\n" + tag + source[title_match.end() :]
            else:
                head = HEAD_CLOSE.search(source)
                source = source[: head.start()] + tag + "\n" + source[head.start() :]
        changed = True

    if not canonical_ok(source, canonical):
        tag = f'<link rel="canonical" href="{html.escape(canonical, quote=True)}">'
        existing = CANONICAL.search(source)
        if existing:
            source = source[: existing.start()] + tag + source[existing.end() :]
        else:
            head = HEAD_CLOSE.search(source)
            source = source[: head.start()] + tag + "\n" + source[head.start() :]
        changed = True

    favicon = favicon_for(path)
    tag = f'<link rel="icon" href="{html.escape(favicon, quote=True)}" type="image/svg+xml">'
    existing = FAVICON.search(source)
    if existing:
        href = FAVICON_HREF.search(existing.group(0))
        if not href or href.group(1).strip() != favicon:
            source = source[: existing.start()] + tag + source[existing.end() :]
            changed = True
    else:
        head = HEAD_CLOSE.search(source)
        source = source[: head.start()] + tag + "\n" + source[head.start() :]
        changed = True

    if changed and apply:
        path.write_text(source, encoding="utf-8")
    return "changed" if changed else None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    stats = {"files": 0, "changed": 0, "no_head": 0, "skipped": 0}
    for path in sorted(ROOT.rglob("*.html")):
        rel = path.relative_to(ROOT).as_posix()
        if rel.startswith(EXCLUDE_PREFIXES):
            stats["skipped"] += 1
            continue
        stats["files"] += 1
        result = process(path, args.apply)
        if result == "changed":
            stats["changed"] += 1
        elif result == "no-head":
            stats["no_head"] += 1
    print(json.dumps(stats, indent=2, sort_keys=True))
    if args.check and stats["changed"]:
        raise SystemExit(f"{stats['changed']} files need metadata")


if __name__ == "__main__":
    main()
