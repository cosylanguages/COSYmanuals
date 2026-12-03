#!/usr/bin/env python3
"""Move a comprehension check after the explanation it checks.

Some compact pages put the CCQ panel before the formation table. A learner then
meets a quiz before seeing the rule or the examples. This script moves the panel
to just before the mistakes block (or the quiz panel), which is after the table,
examples and rule.

Run:
  python3 scripts/reorder_ccq.py --report
  python3 scripts/reorder_ccq.py --check
  python3 scripts/reorder_ccq.py --apply
"""
import argparse
import glob
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPLANATION = ('<table', 'class="table-wrap"', 'class="box rule-box"',
               'class="examples"', 'gv gv-open')
AFTER = ('<div class="mistakes"', '<div class="quiz-panel"', '</main>')


def match_div(text, start):
    """Return the index just after the </div> that closes the div at start."""
    depth = 0
    i = start
    while i < len(text):
        open_at = text.find('<div', i)
        close_at = text.find('</div>', i)
        if close_at == -1:
            return -1
        if open_at != -1 and open_at < close_at:
            depth += 1
            i = open_at + 4
        else:
            depth -= 1
            i = close_at + 6
            if depth == 0:
                return i
    return -1


def first(text, needles):
    hits = [text.find(n) for n in needles]
    hits = [h for h in hits if h >= 0]
    return min(hits) if hits else -1


def extract(text, marker):
    """Pull one top-level div out of text. Returns (panel, rest)."""
    start = text.find(marker)
    if start < 0:
        return '', text
    end = match_div(text, start)
    if end < 0:
        return '', text
    return text[start:end].strip(), text[:start] + text[end:]


def reorder(text):
    explanation = first(text, EXPLANATION)
    if explanation < 0:
        return text, False

    # A quiz before the explanation is the same defect as a CCQ before it: the
    # learner is asked to answer before seeing the rule. Pull both out, then put
    # the CCQ after the explanation and the graded quiz at the end.
    ccq_at = text.find('<div class="ccq-panel"')
    quiz_at = text.find('<div class="quiz-panel"')
    ccq = quiz = ''
    rest = text
    if 0 <= ccq_at < explanation:
        ccq, rest = extract(rest, '<div class="ccq-panel"')
    if 0 <= quiz_at < explanation:
        quiz, rest = extract(rest, '<div class="quiz-panel"')
    if not ccq and not quiz:
        return text, False

    if ccq:
        insert = first(rest, AFTER)
        if insert < 0:
            insert = rest.rfind('</main>')
        if insert < 0:
            return text, False
        rest = rest[:insert] + ccq + '\n' + rest[insert:]
    if quiz:
        close = rest.rfind('</main>')
        if close < 0:
            return text, False
        rest = rest[:close] + quiz + '\n' + rest[close:]
    return rest, True


def pages():
    cfg = os.path.join(ROOT, 'config', 'nonlesson_topics.json')
    excludes = []
    if os.path.exists(cfg):
        import json
        excludes = [e['glob'] for e in json.load(open(cfg, encoding='utf-8')).get('exclude', [])]
    import fnmatch
    for path in sorted(glob.glob(os.path.join(ROOT, 'manuals', '*', 'grammar', '*', 'topics', '*.html'))):
        rel = os.path.relpath(path, ROOT)
        if any(fnmatch.fnmatch(rel, g) for g in excludes):
            continue
        text = open(path, encoding='utf-8', errors='replace').read()
        if 'http-equiv="refresh"' in text:
            continue
        yield path, rel, text


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--report', action='store_true')
    args = parser.parse_args()

    moved = []
    for path, rel, text in pages():
        new, changed = reorder(text)
        if changed:
            moved.append(rel)
            if args.apply:
                open(path, 'w', encoding='utf-8').write(new)

    print(f'{len(moved)} page(s) put the CCQ before the explanation')
    for rel in moved[:20]:
        print(' ', rel)
    if len(moved) > 20:
        print(f'  ... and {len(moved) - 20} more')
    if args.check and moved:
        sys.exit('CCQ panels must come after the explanation')


if __name__ == '__main__':
    main()
