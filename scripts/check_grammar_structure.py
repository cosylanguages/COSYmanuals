#!/usr/bin/env python3
"""Check the HTML structure of the grammar topic pages.

Two defects matter because they break more than appearance:

* An unclosed `<tr>` is invisible in a browser, which repairs the row itself, but the
  COSYplatform lesson builder parses the formation table with a regex that needs `</tr>`.
  Without it the grammar slide loses the whole table.
* A duplicate `id` is invalid HTML and makes an in-page anchor or a script target ambiguous.

Usage:
  python3 scripts/check_grammar_structure.py --check     # exit 1 on either defect
  python3 scripts/check_grammar_structure.py --fix-tr    # close missing `</tr>` tags
  python3 scripts/check_grammar_structure.py --report    # per-language counts
"""
import argparse
import collections
import fnmatch
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLE = re.compile(r'<table\b.*?</table>', re.S)
TR = re.compile(r'<tr\b[^>]*>')
BOUNDARY = re.compile(r'</tr>|<tr\b|</tbody>|</table>|</thead>')
ID = re.compile(r'\bid="([^"]+)"')


def pages():
    cfg = json.load(open(os.path.join(ROOT, 'config/nonlesson_topics.json'), encoding='utf-8'))
    excludes = [e['glob'] for e in cfg.get('exclude', [])]
    patterns = [
        os.path.join(ROOT, 'manuals', '*', 'grammar', '*', 'topics', '*.html'),
        os.path.join(ROOT, 'manuals', '*', 'print', 'full.html'),
    ]
    for pattern in patterns:
        for path in sorted(glob.glob(pattern)):
            rel = os.path.relpath(path, ROOT)
            if any(fnmatch.fnmatch(rel, g) for g in excludes):
                continue
            text = open(path, encoding='utf-8', errors='replace').read()
            if 'http-equiv="refresh"' in text:
                continue
            yield path, rel, text


def fix_table(block):
    out, pos = [], 0
    for m in TR.finditer(block):
        if m.start() < pos:
            continue
        out.append(block[pos:m.start()])
        nxt = BOUNDARY.search(block, m.end())
        if not nxt:
            out.append(m.group(0))
            pos = m.end()
            continue
        content = block[m.end():nxt.start()]
        if nxt.group(0) == '</tr>':
            out.append(m.group(0) + content)
        else:
            out.append(m.group(0) + content.rstrip() + '</tr>')
        pos = nxt.start()
    out.append(block[pos:])
    return ''.join(out)


def fix_html(text):
    return TABLE.sub(lambda m: fix_table(m.group(0)), text)


def defects(text, rel):
    # A print booklet concatenates pages, so repeated section ids are expected there.
    dup = [] if rel.endswith('/print/full.html') else [
        k for k, v in collections.Counter(ID.findall(text)).items() if v > 1]
    return dup, text.count('<tr') != text.count('</tr>')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--fix-tr', action='store_true')
    ap.add_argument('--report', action='store_true')
    a = ap.parse_args()
    if not (a.check or a.fix_tr or a.report):
        ap.error('choose --check, --fix-tr or --report')

    fixed = 0
    dup_pages = []
    tr_pages = []
    for path, rel, text in pages():
        dup, tr = defects(text, rel)
        if dup:
            dup_pages.append((rel, dup))
        if tr:
            tr_pages.append(rel)
            if a.fix_tr:
                open(path, 'w', encoding='utf-8').write(fix_html(text))
                fixed += 1

    if a.fix_tr:
        print(f'closed table rows on {fixed} page(s)')
        return 0

    if a.report:
        by_lang = collections.Counter(r.split('/')[1] for r in tr_pages)
        print(f'unclosed <tr>: {len(tr_pages)} page(s)')
        for lang, n in sorted(by_lang.items()):
            print(f'  {lang}: {n}')
        print(f'duplicate id: {len(dup_pages)} page(s)')
        for rel, dup in dup_pages[:20]:
            print(f'  {rel}: {dup}')

    if a.check:
        for rel in tr_pages:
            print(f'unclosed <tr>: {rel}')
        for rel, dup in dup_pages:
            print(f'duplicate id {dup}: {rel}')
        print(f'{len(tr_pages)} page(s) with unclosed <tr>, {len(dup_pages)} with duplicate ids')
        return 1 if (tr_pages or dup_pages) else 0
    return 0


if __name__ == '__main__':
    sys.exit(main())
