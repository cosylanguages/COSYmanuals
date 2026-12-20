#!/usr/bin/env python3
"""Turn a page's formation table into a fill-in table the learner can work with.

The reference screenshots show the same thing three ways: a banded paradigm (gender, article,
example) where one column is the answer. A manual page already has that table, but reading a table
is not the same as rebuilding it. This script masks one column of the page's own table, adds the
words it removed as a bank, and makes every hole reveal its answer on click -- no JavaScript, works
in print, works on a phone.

The masked column is chosen, not configured: the column with the shortest cells that is not the
first (the first column is the prompt). If no column looks like a paradigm, the page is left alone
and reported.

    python3 scripts/add_gap_tables.py --list          # what it would do
    python3 scripts/add_gap_tables.py --apply
    python3 scripts/add_gap_tables.py --check         # CI
"""
from __future__ import annotations

import argparse
import html
import random
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

START = '<!-- gap-table:start -->'
END = '<!-- gap-table:end -->'

LABELS = {
    'fr': dict(title='À vous : complétez le tableau',
               lead='Écrivez la forme qui manque, puis cliquez sur un trou pour vérifier.',
               bank='Banque de mots', reveal='Voir la réponse', empty='—'),
    'en': dict(title='Your turn: fill in the table',
               lead='Write the missing form, then click a gap to check it.',
               bank='Word bank', reveal='Show the answer', empty='—'),
    'it': dict(title='Tocca a te: completa la tabella',
               lead='Scrivi la forma che manca, poi clicca uno spazio per controllare.',
               bank='Parole utili', reveal='Mostra la risposta', empty='—'),
    'ru': dict(title='Ваша очередь: заполните таблицу',
               lead='Напишите пропущенную форму, затем нажмите на пропуск, чтобы проверить.',
               bank='Слова для вставки', reveal='Показать ответ', empty='—'),
    'el': dict(title='Η σειρά σας: συμπληρώστε τον πίνακα',
               lead='Γράψτε τη μορφή που λείπει και μετά πατήστε το κενό για έλεγχο.',
               bank='Λέξεις', reveal='Δείξε την απάντηση', empty='—'),
}
LABELS.setdefault('en', LABELS['en'])

# Pages whose table is a rule summary rather than a paradigm: written by hand, same block.
# ('gap', answer) is a hole. Everything else is printed as written.
CURATED = {
    ('fr', 'pluriel-des-noms'): {
        'head': ['Règle', 'Singulier', 'Pluriel'],
        'rows': [
            ['la plupart des noms', 'livre', ('gap', 'livres')],
            ['noms en -s, -x, -z : pas de changement', 'prix', ('gap', 'prix')],
            ['noms en -al → -aux', 'animal', ('gap', 'animaux')],
            ['noms en -eau, -eu → + x', 'bateau', ('gap', 'bateaux')],
            ['noms en -ou : + s (sauf bijou, caillou, chou, genou, hibou, joujou, pou)', 'bijou', ('gap', 'bijoux')],
        ],
    },
}

# The pages the week-1 lessons link to (scripts/lesson-build/week_decks). One table each.
TARGETS = {
    'en': ['en-have', 'possessive-adjectives', 'en-plurals', 'much-many', 'adjectives',
           'like-love-hate', 'to-be', 'present-simple'],
    'fr': ['avoir-pour-exprimer-la-possession-et-les-liens-familiaux', 'adjectifs-possessifs',
           'pluriel-des-noms', 'les-nombres-jusqua-100-interrogatifs', 'accord-des-adjectifs',
           'adjectifs-position', 'aimer-adorer-detester', 'aimer-ne-pas-aimer-nom',
           'prepositions-pays-villes', 'venir-de-etre-de-pays-ou-ville'],
    'it': ['essere-avere', 'pronomi-possessivi', 'singolare-plurale', 'numeri-ora-tempo',
           'aggettivi-qualificativi', 'presente-regolare', 'pronomi-personali',
           'preposizioni-articolate', 'preposizioni-luogo'],
    'ru': ['u-menya-est', 'prityazhatelnye-mestoimeniya', 'mnozhestvennoe-chislo-sushchestvitelnykh',
           'kolichestvennye-chislitelnye-1-100', 'prilagatelnye', 'soglasovanie-prilagatelnykh',
           'tvoritelnyy-padezh-professii', 'voprositelnye-slova-kto-chto-gde-kuda'],
    'el': ['to-rima-echo', 'tinos-i-ktitiki-ptosi', 'plithyntikos-arithmos', 'arithmoi-meres-kai-mines',
           'epitheta-kai-symfonia', 'mou-aresei-na', 'to-rima-eimai', 'protheseis-topou'],
}

TAG = re.compile(r'<[^>]+>')
CELL = re.compile(r'<(t[hd])\b([^>]*)>(.*?)</\1>', re.S)
ROW = re.compile(r'<tr\b[^>]*>(.*?)</tr>', re.S)


def text(fragment: str) -> str:
    return html.unescape(TAG.sub(' ', fragment)).replace('\u00a0', ' ').strip()


def first_table(page: str):
    """Return (start, end, header, rows) for the first formation table, or None."""
    m = re.search(r'<div class="table-wrap"', page)
    if not m:
        return None
    start = m.start()
    end = page.find('</table>', start)
    if end < 0:
        return None
    end = page.find('</div>', end)
    if end < 0:
        return None
    end += len('</div>')
    table = page[start:end]
    head_m = re.search(r'<thead\b.*?</thead>', table, re.S)
    if not head_m:
        return None
    header = [text(c[2]) for c in CELL.findall(head_m.group(0))]
    body = table[head_m.end():]
    rows = []
    for r in ROW.findall(body):
        cells = [(c[0], c[1], c[2]) for c in CELL.findall(r)]
        if cells:
            rows.append(cells)
    return start, end, header, rows


def answer_column(header, rows):
    """Pick the paradigm column: shortest cells, never the first, and at least three rows."""
    if len(rows) < 3 or len(header) < 2:
        return None
    best = None
    for j in range(1, len(header)):
        cells = [text(r[j][2]) for r in rows if j < len(r)]
        if len(cells) < 3 or any(not c for c in cells):
            continue
        words = [len(c.split()) for c in cells]
        if statistics.median(words) > 4:
            continue
        if statistics.median(len(c) for c in cells) > 30:
            continue
        if len({c.lower() for c in cells}) < 2:
            continue
        score = (statistics.median(words), statistics.median(len(c) for c in cells))
        if best is None or score < best[0]:
            best = (score, j)
    return best[1] if best else None


def build_curated(lang: str, slug: str, spec) -> str:
    labels = LABELS.get(lang, LABELS['en'])
    rows = spec['rows']
    answers = [c[1] for r in rows for c in r if isinstance(c, tuple)]
    bank = sorted(set(answers), key=lambda w: (len(w), w.lower()))
    random.Random(slug).shuffle(bank)

    out = [START, f'<div class="cosy-gap-table" data-gap-table="{html.escape(slug)}">',
           f'<p class="cosy-gap-table__title">{html.escape(labels["title"])}</p>',
           f'<p class="cosy-gap-table__lead">{html.escape(labels["lead"])}</p>',
           '<div class="table-wrap"><table>', '<thead><tr>']
    out += [f'<th scope="col">{html.escape(h)}</th>' for h in spec['head']]
    out += ['</tr></thead>', '<tbody>']
    for r in rows:
        out.append('<tr>')
        for c in r:
            if isinstance(c, tuple):
                out.append(
                    '<td class="cosy-gap-cell"><details class="cosy-gap">'
                    f'<summary><span class="cosy-gap__answer">{html.escape(c[1])}</span>'
                    f'<span class="cosy-gap__sr">{html.escape(labels["reveal"])}</span></summary></details></td>')
            else:
                out.append(f'<td>{html.escape(c)}</td>')
        out.append('</tr>')
    out += ['</tbody>', '</table></div>']
    chips = ''.join(f'<span class="cosy-gap-chip">{html.escape(w)}</span>' for w in bank)
    out.append(f'<p class="cosy-gap-table__bank"><span class="cosy-gap-table__bank-label">'
               f'{html.escape(labels["bank"])}</span>{chips}</p>')
    out += ['</div>', END]
    return '\n'.join(out)


def build(lang: str, slug: str, header, rows, col) -> str:
    labels = LABELS.get(lang, LABELS['en'])
    answers = [text(r[col][2]) for r in rows]
    bank = sorted(set(answers), key=lambda w: (len(w), w.lower()))
    random.Random(slug).shuffle(bank)

    out = [START, f'<div class="cosy-gap-table" data-gap-table="{html.escape(slug)}">',
           f'<p class="cosy-gap-table__title">{html.escape(labels["title"])}</p>',
           f'<p class="cosy-gap-table__lead">{html.escape(labels["lead"])}</p>',
           '<div class="table-wrap"><table>', '<thead><tr>']
    out += [f'<th scope="col">{html.escape(h)}</th>' for h in header]
    out += ['</tr></thead>', '<tbody>']
    for r in rows:
        out.append('<tr>')
        for j, (_tag, _attrs, inner) in enumerate(r):
            if j == col:
                ans = text(inner)
                out.append(
                    '<td class="cosy-gap-cell"><details class="cosy-gap">'
                    f'<summary><span class="cosy-gap__answer">{html.escape(ans)}</span>'
                    f'<span class="cosy-gap__sr">{html.escape(labels["reveal"])}</span></summary></details></td>')
            else:
                out.append(f'<td>{inner.strip()}</td>')
        out.append('</tr>')
    out += ['</tbody>', '</table></div>']
    chips = ''.join(f'<span class="cosy-gap-chip">{html.escape(w)}</span>' for w in bank)
    out.append(f'<p class="cosy-gap-table__bank"><span class="cosy-gap-table__bank-label">'
               f'{html.escape(labels["bank"])}</span>{chips}</p>')
    out += ['</div>', END]
    return '\n'.join(out)


def render(page: str, lang: str, slug: str):
    """Return the page with a fresh gap table, or None when the table does not qualify."""
    curated = CURATED.get((lang, slug))
    if curated:
        block = build_curated(lang, slug, curated)
        if START in page:
            a = page.index(START)
            b = page.index(END) + len(END)
            return page[:a] + block + page[b:]
        found = first_table(page)
        if found:
            return page[:found[1]] + '\n' + block + page[found[1]:]
        return page.replace('</main>', block + '\n</main>', 1)

    found = first_table(page)
    if not found:
        return None
    start, end, header, rows = found
    col = answer_column(header, rows)
    if col is None:
        return None
    block = build(lang, slug, header, rows, col)

    if START in page:
        a = page.index(START)
        b = page.index(END) + len(END)
        return page[:a] + block + page[b:]
    return page[:end] + '\n' + block + page[end:]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--list', action='store_true')
    args = ap.parse_args()

    changed, skipped, missing = [], [], []
    for lang, slugs in TARGETS.items():
        for slug in slugs:
            path = ROOT / 'manuals' / lang / 'grammar' / 'a1' / 'topics' / f'{slug}.html'
            if not path.exists():
                missing.append(f'{lang}/{slug}')
                continue
            page = path.read_text(encoding='utf-8')
            new = render(page, lang, slug)
            if new is None:
                skipped.append(f'{lang}/{slug}')
                continue
            if new != page:
                changed.append(f'{lang}/{slug}')
                if args.apply:
                    path.write_text(new, encoding='utf-8')

    for line in missing:
        print('missing page:', line)
    for line in skipped:
        print('no paradigm column:', line)
    for line in changed:
        print(('applied: ' if args.apply else 'would change: ') + line)
    print(f'{len(changed)} page(s), {len(skipped)} skipped, {len(missing)} missing')
    if args.check and changed:
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
