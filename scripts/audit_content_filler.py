#!/usr/bin/env python3
"""Find generic template copy that does not teach the page's topic.

The generated English lessons contain a small set of reusable sentences that
are grammatically safe but pedagogically empty: quiz explanations that do not
mention the answer, pronunciation notes that could belong to any topic, and
"Connects to" text that only points at the manual. They are tracked here so
the backlog is visible and new pages cannot add more of them.

Run:
    python3 scripts/audit_content_filler.py --report
    python3 scripts/audit_content_filler.py --check
"""
from __future__ import annotations

import argparse
import collections
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "catalog" / "content_filler.json"

PATTERNS = [
    "This structure provides explicit grammatical function and clarity.",
    "This demonstrates proper grammatical form and function for this structure.",
    "Accurate form and agreement choices prevent misunderstandings.",
    "Precise use of this structure prevents ambiguity.",
    "Review foundational rules or connect this topic to related structures in the",
    "Focus on natural sentence rhythm: emphasize the main content words when expressing",
    "matching subject, verb, and modifier agreements",
]


def text_of(source: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", source)))


def scan():
    pages = []
    totals = collections.Counter()
    for path in sorted((ROOT / "manuals").rglob("*.html")):
        rel = path.relative_to(ROOT).as_posix()
        parts = rel.split("/")
        if len(parts) > 2 and parts[2] == "print":
            continue
        text = text_of(path.read_text(encoding="utf-8", errors="replace"))
        hits = {pattern: text.count(pattern) for pattern in PATTERNS if pattern in text}
        if not hits:
            continue
        totals.update(hits)
        pages.append({
            "path": rel,
            "lang": parts[1] if len(parts) > 1 else None,
            "level": parts[3] if len(parts) > 3 else None,
            "hits": sum(hits.values()),
            "patterns": hits,
        })
    return pages, totals


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--report", action="store_true")
    args = parser.parse_args()

    pages, totals = scan()
    by_lang = collections.Counter()
    by_level = collections.Counter()
    for page in pages:
        by_lang[page["lang"]] += page["hits"]
        by_level[page["level"]] += page["hits"]

    stats = {
        "pages": len(pages),
        "hits": sum(totals.values()),
        "by_lang": dict(sorted(by_lang.items())),
        "by_level": dict(sorted(by_level.items())),
        "top_patterns": totals.most_common(),
    }
    print(json.dumps(stats, indent=2, sort_keys=True))

    if args.report:
        QUEUE.parent.mkdir(parents=True, exist_ok=True)
        QUEUE.write_text(json.dumps({"generated_by": "scripts/audit_content_filler.py", "totals": stats, "pages": pages}, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {QUEUE.relative_to(ROOT)} ({len(pages)} pages)")

    if args.check:
        baseline = json.loads(QUEUE.read_text(encoding="utf-8"))["totals"]["hits"] if QUEUE.exists() else 0
        if sum(totals.values()) > baseline:
            raise SystemExit(f"generic filler grew from {baseline} to {sum(totals.values())} hits; rewrite the page instead of adding template copy")


if __name__ == "__main__":
    main()
