#!/usr/bin/env python3
"""Report grammar points that repeat across levels and whether the higher level adds content.

A grammar point may legitimately appear at A1, A2 and B1. The higher level should add
examples, sections or vocabulary, not repeat the lower page. This script groups pages by
their normalised <h1> within one language, then compares the lower and higher page.

Usage:
  python3 scripts/check_grammar_progression.py --report
  python3 scripts/check_grammar_progression.py --json > catalog/grammar_progression.json
  python3 scripts/check_grammar_progression.py --check
"""
from __future__ import annotations

import argparse
import fnmatch
import glob
import html
import json
import os
import re
import sys
import unicodedata
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEVEL_ORDER = {"a1": 1, "a2": 2, "b1": 3, "b2": 4, "c1": 5, "c2": 6}

# Leading articles that do not change the grammar point.
ARTICLES = {
    "fr": r"le|la|les|l",
    "es": r"el|la|los|las",
    "pt": r"o|a|os|as",
    "it": r"il|lo|la|i|gli|le|l",
    "de": r"der|die|das",
    "en": r"the",
    "ru": r"",
    "el": r"ο|η|το|οι|τα",
}

SECTION_MARKERS = [
    ("outcome", r"outcome-banner"),
    ("table", r"<table"),
    ("observe", r"👀|&#128064;|&#128065;"),
    ("examples", r"<ul"),
    ("ccq", r'class="ccq-panel"'),
    ("mistakes", r'class="mistakes"'),
    ("memory", r"Astuce m|Truco de memoria|Truque de memória|Как запомнить|Memory trick|💡"),
    ("connect", r"Enlaza con|Connect|Relacionado|Voir aussi|Siehe auch|Смотрите также"),
    ("quiz", r'class="quiz-panel"'),
    ("native", r"Pensez comme un natif|Piensa como un nativo|Pense como um nativo|Denken Sie wie ein Muttersprachler|🗣"),
]

STOP = set(
    "the a an and or but if of to in on at for with from by is are was were be been being "
    "this that these those it its as not no yes you your we our they their he she his her "
    "le la les un une des du de et ou mais si en dans sur pour par est sont ete etait etaient "
    "ce cette ces il elle ils elles nous vous je tu son sa ses leur leurs ne pas que qui "
    "el la los las un una unos unas de del y o pero si en sobre para por es son era eran "
    "este esta estos estas se su sus que no lo le les un une des et ou mais dans sur pour "
    "o a os as um uma uns umas de do da dos das e ou mas se em sobre para por e sao era "
    "der die das ein eine einer eines und oder aber wenn in auf fur von mit ist sind war "
    "waren nicht kein keine sich sie er es wir ihr ich du den dem des".split()
)


def strip_tags(value: str) -> str:
    value = re.sub(r"<(script|style)\b.*?</\1>", " ", value, flags=re.S | re.I)
    value = re.sub(r"<[^>]+>", " ", value)
    return re.sub(r"\s+", " ", html.unescape(value)).strip()


def main_body(page: str) -> str:
    match = re.search(r"<main\b.*?</main>", page, re.S | re.I)
    return match.group(0) if match else page


def title_of(page: str) -> str:
    match = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S | re.I)
    return strip_tags(match.group(1)) if match else ""


def normalise_title(title: str, lang: str) -> str:
    text = html.unescape(title).lower()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"\([^)]*\)", " ", text)
    text = re.sub(r"\b\d+\b", " ", text)
    articles = ARTICLES.get(lang, "")
    if articles:
        text = re.sub(rf"^(?:{articles})\s+", "", text)
    text = re.sub(r"[^\w]+", " ", text, flags=re.UNICODE)
    return re.sub(r"\s+", " ", text).strip()


def word_set(text: str, content_only: bool = False) -> set[str]:
    words = re.findall(r"[^\W\d_]+", text.lower(), re.UNICODE)
    if content_only:
        return {w for w in words if len(w) >= 4 and w not in STOP}
    return set(words)


def examples_of(page: str) -> list[str]:
    """Example sentences from an examples block, a table example column, or the first list."""
    found = []
    for block in re.findall(r'<div class="examples"[^>]*>(.*?)</div>', page, re.S | re.I):
        found += [strip_tags(item) for item in re.findall(r"<li[^>]*>(.*?)</li>", block, re.S | re.I)]
    for table in re.findall(r"<table\b.*?</table>", page, re.S | re.I):
        for row in re.findall(r"<tr[^>]*>(.*?)</tr>", table, re.S | re.I):
            cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S | re.I)
            if len(cells) >= 3:
                found.append(strip_tags(cells[-1]))
    if not found:
        start = re.search(r"<h1[^>]*>.*?</h1>", page, re.S | re.I)
        if start:
            tail = page[start.end():]
            cut = re.search(r'<section id="ccq"|class="ccq-panel"', tail)
            if cut:
                tail = tail[:cut.start()]
            match = re.search(r"<ul\b.*?</ul>", tail, re.S | re.I)
            if match:
                found = [strip_tags(item) for item in re.findall(r"<li[^>]*>(.*?)</li>", match.group(0), re.S | re.I)]
    return [item for item in found if item]


def section_count(page: str) -> int:
    return sum(1 for _, pattern in SECTION_MARKERS if re.search(pattern, page, re.I))


def quiz_count(page: str) -> int:
    return len(re.findall(r'"correct"\s*:', page))


def jaccard(left: set[str], right: set[str]) -> float:
    if not left and not right:
        return 1.0
    return len(left & right) / len(left | right)


def load_nonlesson_globs() -> list[str]:
    path = os.path.join(ROOT, "config", "nonlesson_topics.json")
    try:
        data = json.load(open(path, encoding="utf-8"))
    except FileNotFoundError:
        return []
    return [item["glob"] for item in data.get("exclude", [])]


def load_pages() -> list[dict]:
    nonlesson = load_nonlesson_globs()
    rows = []
    for path in sorted(glob.glob(os.path.join(ROOT, "manuals", "*", "grammar", "*", "topics", "*.html"))):
        rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
        if any(fnmatch.fnmatch(rel, pattern) for pattern in nonlesson):
            continue
        page = open(path, encoding="utf-8", errors="replace").read()
        if 'http-equiv="refresh"' in page:
            continue
        parts = path.split(os.sep)
        lang, level = parts[-5], parts[-3]
        body = strip_tags(main_body(page))
        examples = examples_of(page)
        rows.append(
            {
                "path": rel,
                "lang": lang,
                "level": level,
                "title": title_of(page),
                "key": normalise_title(title_of(page), lang) or os.path.basename(path)[:-5],
                "words": len(re.findall(r"[^\W\d_]+", body, re.UNICODE)),
                "word_set": word_set(body),
                "content_set": word_set(body, content_only=True),
                "examples": examples,
                "example_set": {e.lower() for e in examples},
                "sections": section_count(page),
                "quiz": quiz_count(page),
            }
        )
    return rows


def compare(lower: dict, higher: dict) -> dict:
    new_examples = [e for e in higher["examples"] if e.lower() not in lower["example_set"]]
    added_sections = max(0, higher["sections"] - lower["sections"])
    word_overlap = jaccard(lower["word_set"], higher["word_set"])
    content_overlap = jaccard(lower["content_set"], higher["content_set"])
    example_overlap = jaccard(lower["example_set"], higher["example_set"])
    if not new_examples and higher["words"] < lower["words"] * 0.9:
        verdict = "shorter"
    elif not new_examples and added_sections == 0 and higher["words"] <= lower["words"] * 1.1:
        verdict = "no_progression"
    elif new_examples or added_sections >= 2:
        verdict = "progression"
    else:
        verdict = "thin"
    return {
        "new_examples": len(new_examples),
        "added_sections": added_sections,
        "word_overlap": round(word_overlap, 3),
        "content_overlap": round(content_overlap, 3),
        "example_overlap": round(example_overlap, 3),
        "verdict": verdict,
    }


def is_series(rows: list[dict]) -> bool:
    titles = [r["title"] for r in rows]
    if titles and all(re.search(r"\(\d+/\d+\)", title) for title in titles):
        return True
    slugs = [os.path.basename(r["path"])[:-5] for r in rows]
    if len(slugs) >= 2 and all(re.search(r"-\d+$", slug) for slug in slugs):
        return True
    return False


def build_report() -> dict:
    groups = defaultdict(list)
    for row in load_pages():
        groups[(row["lang"], row["key"])].append(row)

    same_level, cross_level = [], []
    for (lang, key), rows in sorted(groups.items()):
        if len(rows) < 2:
            continue
        rows.sort(key=lambda r: (LEVEL_ORDER.get(r["level"], 9), r["path"]))
        by_level = defaultdict(list)
        for row in rows:
            by_level[row["level"]].append(row)
        if any(len(v) > 1 for v in by_level.values()):
            same_level.append(
                {
                    "lang": lang,
                    "key": key,
                    "series": is_series(rows),
                    "pages": [{"level": r["level"], "path": r["path"], "title": r["title"]} for r in rows],
                }
            )
        if len(by_level) > 1:
            pairs = []
            ordered = sorted(by_level.items(), key=lambda item: LEVEL_ORDER.get(item[0], 9))
            for (low_level, low_rows), (high_level, high_rows) in zip(ordered, ordered[1:]):
                lower, higher = low_rows[0], high_rows[0]
                pairs.append(
                    {
                        "from": low_level,
                        "to": high_level,
                        "lower": lower["path"],
                        "higher": higher["path"],
                        **compare(lower, higher),
                    }
                )
            cross_level.append({"lang": lang, "key": key, "pairs": pairs})

    counts = defaultdict(int)
    for family in cross_level:
        for pair in family["pairs"]:
            counts[pair["verdict"]] += 1
    return {
        "pages": sum(len(v) for v in groups.values()),
        "families": len(groups),
        "same_level_groups": len(same_level),
        "cross_level_families": len(cross_level),
        "verdicts": dict(counts),
        "same_level": same_level,
        "cross_level": cross_level,
    }


def print_report(report: dict) -> None:
    print(
        f"{report['pages']} grammar pages | {report['cross_level_families']} cross-level families "
        f"| {report['same_level_groups']} same-level groups"
    )
    print("cross-level verdicts:", report["verdicts"])
    print("\nSame-level duplicates (pick one canonical page):")
    for group in report["same_level"]:
        if group.get("series"):
            continue
        print(f"  {group['lang']} {group['key']}")
        for page in group["pages"]:
            print(f"    {page['level']}: {page['path']}")
    print("\nIntentional multi-part series (keep all parts):")
    for group in report["same_level"]:
        if not group.get("series"):
            continue
        print(f"  {group['lang']} {group['key']}")
        for page in group["pages"]:
            print(f"    {page['level']}: {page['path']}")
    print("\nCross-level families without added content:")
    for family in report["cross_level"]:
        for pair in family["pairs"]:
            if pair["verdict"] in {"no_progression", "shorter"}:
                print(
                    f"  {family['lang']} {family['key']} | {pair['from']} -> {pair['to']} | "
                    f"{pair['verdict']} new_examples={pair['new_examples']} "
                    f"added_sections={pair['added_sections']} content_overlap={pair['content_overlap']}"
                )
                print(f"    {pair['lower']}")
                print(f"    {pair['higher']}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", action="store_true", help="human-readable report")
    parser.add_argument("--json", action="store_true", help="machine-readable report")
    parser.add_argument("--check", action="store_true", help="fail when a higher level is shorter")
    args = parser.parse_args()
    report = build_report()
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=1))
    else:
        print_report(report)
    if args.check:
        short = [
            pair
            for family in report["cross_level"]
            for pair in family["pairs"]
            if pair["verdict"] == "shorter"
        ]
        if short:
            print(f"\n{len(short)} higher-level page(s) are shorter than the lower-level page.", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
