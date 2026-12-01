#!/usr/bin/env python3
"""Add Subresource Integrity to pinned third-party assets.

The ecosystem strip is vendored under `shared/vendor/ecosystem-strip/`, so it
is served from this repository and needs no SRI. This script only protects the
pinned Supabase SDK.

Run:
    python3 scripts/add_sri.py --check
    python3 scripts/add_sri.py --apply
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXCLUDE_PREFIXES = ("docs/", "templates/", "shared/templates/", "node_modules/", ".git/")

ASSETS = {
    "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.49.1":
        "sha384-YieCqqg9gQufX7+5HcFvCEg/n3KUEdl8/Jb+A6J0npf1mB740VayvwKjTrtCeUoy",
}

TAG = re.compile(r"<(?:script|link)\b[^>]*>", re.I)


def add_integrity(tag: str, digest: str) -> str:
    if re.search(r"\bintegrity\s*=", tag, re.I):
        return tag
    return tag[:-1].rstrip() + f' integrity="{digest}" crossorigin="anonymous">'


def process(source: str) -> str:
    def replace(match: re.Match) -> str:
        tag = match.group(0)
        for url, digest in ASSETS.items():
            if f'"{url}"' in tag or f"'{url}'" in tag:
                return add_integrity(tag, digest)
        return tag

    return TAG.sub(replace, source)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    stats = {"files": 0, "changed": 0, "skipped": 0}
    for path in sorted(ROOT.rglob("*.html")):
        rel = path.relative_to(ROOT).as_posix()
        if rel.startswith(EXCLUDE_PREFIXES):
            stats["skipped"] += 1
            continue
        stats["files"] += 1
        source = path.read_text(encoding="utf-8", errors="replace")
        updated = process(source)
        if updated != source:
            stats["changed"] += 1
            if args.apply:
                path.write_text(updated, encoding="utf-8")
    print(json.dumps(stats, indent=2, sort_keys=True))
    if args.check and stats["changed"]:
        raise SystemExit(f"{stats['changed']} files need SRI")


if __name__ == "__main__":
    main()
