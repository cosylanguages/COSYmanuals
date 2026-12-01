#!/usr/bin/env python3
"""Shuffle quiz options and rewrite the answer key.

The learner-facing quiz reads only ``data-quiz``: the index of the correct
option in each ``.qopts`` block. Older pages also carry ``data-correct`` on a
button, but no ``data-quiz``, so those quizzes never initialise. This script
normalises both shapes.

The shuffle is deterministic and idempotent: options are sorted by their text,
then shuffled with a seed derived from the page path, question number, question
text and the set of option texts. Running it twice produces the same order.

Run:
    python3 scripts/shuffle_quiz_keys.py --check
    python3 scripts/shuffle_quiz_keys.py --apply
    python3 scripts/shuffle_quiz_keys.py --report
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANUALS = ROOT / "manuals"
QUEUE_PATH = ROOT / "catalog" / "quiz_shortages.json"

PANEL_START = re.compile(
    r'<div\b[^>]*class="[^"]*\b(?:quiz|ccq)-panel\b[^"]*"[^>]*>', re.I
)
DIV_START = re.compile(r"<div\b", re.I)
QITEM_START = re.compile(r'<div class="qitem">')
QOPTS = re.compile(r'(<div class="qopts">)(.*?)(</div>)', re.S)
OPTION = re.compile(r'<button\b[^>]*\bclass="[^"]*\bqopt\b[^"]*"[^>]*>.*?</button>', re.S | re.I)
PRINT_ANS = re.compile(r'(<span class="pk-ans">)(.*?)(</span>)', re.S)
ATTR = re.compile(r'\b([a-zA-Z][\w-]*)\s*=\s*(["\'])(.*?)\2', re.S)
KEEP_ORDER = re.compile(
    r'all of the above|none of the above|both [ab]|a and b|option [ab]|'
    r'aucune de ces|toutes ces|aucune réponse|toutes les réponses',
    re.I,
)
TAG = re.compile(r'<[^>]+>')


def tag_end(text: str, start: int) -> int:
    quote = None
    index = start + 1
    while index < len(text):
        char = text[index]
        if quote:
            if char == quote:
                quote = None
        elif char in "'\"":
            quote = char
        elif char == ">":
            return index + 1
        index += 1
    return len(text)


def iter_panels(text: str):
    cursor = 0
    for match in DIV_START.finditer(text):
        if match.start() < cursor:
            continue
        end = tag_end(text, match.start())
        tag = text[match.start():end]
        _, klass = attr(tag, "class")
        if klass and re.search(r'\b(?:quiz|ccq)-panel\b', klass, re.I):
            panel_end = div_end(text, match.start())
            yield match.start(), end, panel_end, tag
            cursor = panel_end


def div_end(text: str, start: int) -> int:
    first = tag_end(text, start)
    if first >= len(text):
        return len(text)
    depth = 1
    for match in re.finditer(r"</?div\b[^>]*>", text[first:], re.I):
        if match.group(0).lower().startswith("</div"):
            depth -= 1
        else:
            depth += 1
        if depth == 0:
            return first + match.end()
    return len(text)


def attr(tag: str, name: str):
    for match in ATTR.finditer(tag):
        if match.group(1).lower() == name.lower():
            return match.group(2), match.group(3)
    return None, None


def set_attr(tag: str, name: str, value: str, quote: str = "'") -> str:
    old_quote, _ = attr(tag, name)
    encoded = html.escape(value, quote=(quote == '"'))
    if old_quote:
        pattern = re.compile(
            r'(\b' + re.escape(name) + r'\s*=\s*)' + re.escape(old_quote) +
            r'.*?' + re.escape(old_quote),
            re.S,
        )
        return pattern.sub(lambda m: m.group(1) + old_quote + encoded + old_quote, tag, count=1)
    return tag[:-1] + f" {name}={quote}{encoded}{quote}>"


def plain(fragment: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(TAG.sub(" ", fragment))).strip()


def parse_quiz(raw: str):
    try:
        value = json.loads(html.unescape(raw))
    except Exception:
        return None
    return value if isinstance(value, list) else None


def parse_options(inner: str):
    matches = list(OPTION.finditer(inner))
    if not matches:
        return [], "", "", []
    options = [match.group(0) for match in matches]
    separators = [
        inner[matches[i].end():matches[i + 1].start()]
        for i in range(len(matches) - 1)
    ]
    prefix = inner[:matches[0].start()]
    suffix = inner[matches[-1].end():]
    return options, prefix, suffix, separators


def join_options(ordered, prefix, suffix, separators):
    if not ordered:
        return ""
    parts = [prefix, ordered[0]["html"]]
    for index, item in enumerate(ordered[1:]):
        parts.append(separators[index] if index < len(separators) else "")
        parts.append(item["html"])
    parts.append(suffix)
    return "".join(parts)


def strip_data_correct(option: str) -> str:
    return re.sub(r'\s+data-correct\s*=\s*(["\']).*?\1', "", option, flags=re.I | re.S)


def process_panel(relpath: str, tag: str, body: str, stats: dict):
    qitems = list(QITEM_START.finditer(body))
    if not qitems:
        stats["empty_panels"] += 1
        return tag, body, []

    correct_values = []
    quote, raw_quiz = attr(tag, "data-quiz")
    if raw_quiz is not None:
        parsed = parse_quiz(raw_quiz)
        if parsed is None:
            stats["unparseable"] += 1
            return tag, body, []
        correct_values = [entry.get("correct") if isinstance(entry, dict) else None for entry in parsed]
        if len(correct_values) != len(qitems):
            stats["length_mismatch"] += 1
    else:
        stats["derived_from_data_correct"] += 1

    replacements = []
    new_values = []
    skipped = False
    for qi, match in enumerate(qitems):
        qend = div_end(body, match.start())
        qhtml = body[match.start():qend]
        opts_match = QOPTS.search(qhtml)
        if not opts_match:
            stats["missing_qopts"] += 1
            skipped = True
            break
        options, prefix, suffix, separators = parse_options(opts_match.group(2))
        if len(options) < 2:
            stats["too_few_options"] += 1
            skipped = True
            break

        correct = correct_values[qi] if qi < len(correct_values) else None
        if not isinstance(correct, int) or not (0 <= correct < len(options)):
            correct = next(
                (i for i, option in enumerate(options) if re.search(r'data-correct\s*=\s*(["\'])true\1', option, re.I)),
                None,
            )
        if correct is None:
            stats["missing_correct"] += 1
            skipped = True
            break

        text = plain(re.search(r'<div class="qtext">(.*?)</div>', qhtml, re.S).group(1)) \
            if re.search(r'<div class="qtext">(.*?)</div>', qhtml, re.S) else f"q{qi + 1}"
        items = []
        for i, option in enumerate(options):
            items.append({
                "html": strip_data_correct(option),
                "correct": i == correct,
                "text": plain(option),
            })
        if not any(item["correct"] for item in items):
            stats["missing_correct"] += 1
            skipped = True
            break
        if sum(1 for item in items if item["correct"]) > 1:
            stats["multiple_correct"] += 1
            skipped = True
            break

        if KEEP_ORDER.search(text):
            stats["kept_order"] += 1
            ordered = items
        else:
            seed_text = relpath + "|" + str(qi) + "|" + text + "|" + "|".join(sorted(item["text"] for item in items))
            seed = int(hashlib.sha256(seed_text.encode("utf-8")).hexdigest()[:16], 16)
            ordered = sorted(items, key=lambda item: (item["text"], item["html"]))
            random.Random(seed).shuffle(ordered)

        new_correct = next(i for i, item in enumerate(ordered) if item["correct"])
        new_values.append(new_correct)
        stats["questions"] += 1

        new_opts = opts_match.group(1) + join_options(ordered, prefix, suffix, separators) + opts_match.group(3)
        replacements.append((match.start() + opts_match.start(), match.start() + opts_match.end(), new_opts))

    if skipped or len(new_values) != len(qitems):
        return tag, body, []

    for start, end, replacement in sorted(replacements, reverse=True):
        body = body[:start] + replacement + body[end:]

    values = [{"correct": value} for value in new_values]
    tag = set_attr(tag, "data-quiz", json.dumps(values), quote or "'")

    if len(qitems) < 3:
        stats["short_panels"] += 1

    letters = "abcdefghijklmnopqrstuvwxyz"
    answer = "&#10003; " + " ".join(
        f"{i + 1}&middot;{letters[value]}" for i, value in enumerate(new_values)
        if 0 <= value < len(letters)
    )
    body = PRINT_ANS.sub(lambda m: m.group(1) + answer + m.group(3), body, count=1)
    short = [{"questions": len(qitems)}] if len(qitems) < 3 else []
    return tag, body, short


def process_file(path: Path, stats: dict, apply: bool):
    relpath = path.relative_to(ROOT).as_posix()
    source = path.read_text(encoding="utf-8", errors="replace")
    cursor = 0
    out = []
    short_rows = []
    panel_index = 0
    for start, tag_end_pos, end, tag in iter_panels(source):
        if start < cursor:
            continue
        body = source[tag_end_pos:end]
        new_tag, new_body, short = process_panel(relpath, tag, body, stats)
        out.append(source[cursor:start])
        out.append(new_tag + new_body)
        cursor = end
        panel_index += 1
        for row in short:
            short_rows.append({"path": relpath, "panel": panel_index, **row})
    out.append(source[cursor:])
    new_source = "".join(out)
    if new_source != source:
        stats["changed_files"] += 1
        stats.setdefault("changed_paths", []).append(relpath)
        if apply:
            path.write_text(new_source, encoding="utf-8")
    return short_rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="write changes")
    parser.add_argument("--check", action="store_true", help="exit non-zero if changes are needed")
    parser.add_argument("--report", action="store_true", help="write the short-quiz queue")
    args = parser.parse_args()

    stats = {
        "files": 0, "changed_files": 0, "questions": 0, "short_panels": 0,
        "short_questions": 0, "empty_panels": 0, "unparseable": 0,
        "length_mismatch": 0, "derived_from_data_correct": 0,
        "missing_qopts": 0, "too_few_options": 0, "missing_correct": 0,
        "multiple_correct": 0, "kept_order": 0,
    }
    short_rows = []
    for path in sorted(MANUALS.rglob("*.html")):
        rel = path.relative_to(ROOT).as_posix()
        if "/print/" in rel:
            continue
        stats["files"] += 1
        short_rows.extend(process_file(path, stats, args.apply))

    print(json.dumps(stats, indent=2, sort_keys=True))
    if args.check and stats.get("changed_paths"):
        print("changed:", *stats["changed_paths"][:20], sep="\n  ")
    if args.report:
        QUEUE_PATH.parent.mkdir(parents=True, exist_ok=True)
        QUEUE_PATH.write_text(json.dumps({"generated_by": "scripts/shuffle_quiz_keys.py", "panels": short_rows}, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {QUEUE_PATH.relative_to(ROOT)} ({len(short_rows)} questions)")

    if args.check and stats["changed_files"]:
        raise SystemExit(f"{stats['changed_files']} files need quiz-key changes")


if __name__ == "__main__":
    main()
