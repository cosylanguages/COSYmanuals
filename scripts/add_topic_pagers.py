#!/usr/bin/env python3
"""Add previous/next links to topic pages that lack a pager.

The order comes from the level index, which is the curriculum order a learner
sees. Pages that already have a hand-written pager are left alone.

Run:
    python3 scripts/add_topic_pagers.py --apply
    python3 scripts/add_topic_pagers.py --check
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANUALS = ROOT / "manuals"
HREF = re.compile(r'href="(?:\.\./)?topics/([^"#?]+\.html)"', re.I)
H1 = re.compile(r"<h1\b[^>]*>(.*?)</h1>", re.I | re.S)
TAG = re.compile(r"<[^>]+>")
PAGER = re.compile(r'class="pager"', re.I)

LABELS = {
    "en": ("Previous", "Next"),
    "fr": ("Précédent", "Suivant"),
    "de": ("Zurück", "Weiter"),
    "es": ("Anterior", "Siguiente"),
    "it": ("Precedente", "Successivo"),
    "ru": ("Назад", "Далее"),
    "pt": ("Anterior", "Seguinte"),
    "el": ("Προηγούμενο", "Επόμενο"),
    "br": ("A-raok", "Goude"),
}


def title_of(source: str, fallback: str) -> str:
    match = H1.search(source)
    if match:
        title = re.sub(r"\s+", " ", html.unescape(TAG.sub(" ", match.group(1)))).strip()
        if title:
            return title
    return fallback.replace("-", " ").title()


def order_for(index: Path) -> list[str]:
    if not index.is_file():
        return []
    seen = []
    for href in HREF.findall(index.read_text(encoding="utf-8", errors="replace")):
        if href not in seen:
            seen.append(href)
    return seen


def pager(lang: str, prev_href: str | None, prev_title: str, next_href: str | None, next_title: str) -> str:
    previous, following = LABELS.get(lang, ("", ""))
    left = ""
    right = ""
    if prev_href:
        left = f'<a class="prev" href="{html.escape(prev_href, quote=True)}"><span class="dir">&larr; {html.escape(previous)}</span><span class="ttl">{html.escape(prev_title)}</span></a>'
    if next_href:
        right = f'<a class="next" href="{html.escape(next_href, quote=True)}"><span class="dir">{html.escape(following)} &rarr;</span><span class="ttl">{html.escape(next_title)}</span></a>'
    if not left and not right:
        return ""
    if not left:
        left = "<span></span>"
    if not right:
        right = "<span></span>"
    return f'<div class="pager">{left}{right}</div>'


def main() -> None:
    apply = "--apply" in sys.argv
    check = "--check" in sys.argv
    missing = []
    changed = 0

    for index in sorted(MANUALS.glob("*/*/*/index.html")):
        parts = index.relative_to(MANUALS).parts
        if len(parts) != 4 or len(parts[0]) != 2:
            continue
        lang, module, level, _ = parts
        if module not in {"grammar", "vocabulary", "communication"}:
            continue
        order = order_for(index)
        if len(order) < 2:
            continue
        topic_dir = index.parent / "topics"
        paths = [topic_dir / name for name in order]
        paths = [path for path in paths if path.is_file()]
        if len(paths) < 2:
            continue
        titles = {path: title_of(path.read_text(encoding="utf-8", errors="replace"), path.stem) for path in paths}
        for position, path in enumerate(paths):
            source = path.read_text(encoding="utf-8", errors="replace")
            if PAGER.search(source):
                continue
            if "</main>" not in source:
                continue
            prev_path = paths[position - 1] if position else None
            next_path = paths[position + 1] if position + 1 < len(paths) else None
            block = pager(
                lang,
                f"../topics/{prev_path.name}" if prev_path else None,
                titles[prev_path] if prev_path else "",
                f"../topics/{next_path.name}" if next_path else None,
                titles[next_path] if next_path else "",
            )
            if not block:
                continue
            changed += 1
            if apply:
                path.write_text(source.replace("</main>", block + "\n</main>", 1), encoding="utf-8")
            else:
                missing.append(str(path.relative_to(ROOT)))

    if check:
        if missing:
            print("topic pages need a pager:")
            print(*missing[:20], sep="\n  ")
            raise SystemExit(f"{len(missing)} page(s) need previous/next links")
        print("topic pagers: current")
        return
    print(f"topic pagers: {changed} page(s) {'updated' if apply else 'would change'}")


if __name__ == "__main__":
    main()
