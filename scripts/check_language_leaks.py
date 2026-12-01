#!/usr/bin/env python3
"""Enforce the source-language policy for learner-facing pages.

COSYmanuals writes lessons monolingually: the target language explains the
target language. English is the source language for code and UI templates, so
known English template strings on a non-English page are debt. A page that
still carries them must be marked `noindex` and shown with the
content-under-review banner until a native speaker translates the strings.

Run:
    python3 scripts/check_language_leaks.py --check
    python3 scripts/check_language_leaks.py --report
"""
from __future__ import annotations

import argparse
import collections
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "catalog" / "language_leaks.json"
NOINDEX = re.compile(r'<meta\b[^>]*\bname=["\']robots["\'][^>]*\bcontent=["\'][^"\']*noindex', re.I)


def load_localizer():
    spec = importlib.util.spec_from_file_location(
        "localize_ui", ROOT / "scripts" / "localize_ui.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def scan(lu):
    pages = []
    for path in sorted((ROOT / "manuals").rglob("*.html")):
        rel = path.relative_to(ROOT).as_posix()
        parts = rel.split("/")
        lang = parts[1] if len(parts) > 2 and len(parts[1]) == 2 else None
        if not lang or lang == "en":
            continue
        source = path.read_text(encoding="utf-8", errors="replace")
        leaks = lu.remaining_english(source, lang)
        if not leaks:
            continue
        pages.append({
            "path": rel,
            "lang": lang,
            "noindex": bool(NOINDEX.search(source)),
            "leaks": len(leaks),
            "strings": sorted(set(leaks)),
        })
    return pages


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--report", action="store_true")
    args = parser.parse_args()

    pages = scan(load_localizer())
    by_lang = collections.Counter(page["lang"] for page in pages)
    exposed = [page["path"] for page in pages if not page["noindex"]]
    stats = {
        "pages": len(pages),
        "strings": sum(page["leaks"] for page in pages),
        "by_lang": dict(sorted(by_lang.items())),
        "exposed": len(exposed),
    }
    print(json.dumps(stats, indent=2, sort_keys=True))
    if args.report:
        QUEUE.parent.mkdir(parents=True, exist_ok=True)
        QUEUE.write_text(json.dumps({"generated_by": "scripts/check_language_leaks.py", "pages": pages}, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {QUEUE.relative_to(ROOT)} ({len(pages)} pages)")
    if args.check and exposed:
        print("indexable pages with English template strings:")
        print(*exposed[:20], sep="\n  ")
        raise SystemExit(f"{len(exposed)} page(s) leak English without noindex")


if __name__ == "__main__":
    main()
