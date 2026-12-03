#!/usr/bin/env python3
"""Report the pedagogical gaps that stop a grammar page standing on its own.

The manuals are monolingual: a learner cannot fall back on a translation, so a
page has to say what the grammar *means* before it shows the form. This check
reports, per language:

  no meaning   no observation/outcome sentence and no meaning-to-form pair
  no formula   no `gv-formula` "meaning -> form" block
  no lesson    no COSYplatform or COSYpractice link
  ccq first    the comprehension check comes before the explanation
  duplicate    two pages in one level share the same title

`--check` fails only on the structural faults (a CCQ before the explanation, a
missing <h1>). The content gaps are a worklist, not a regression gate.
"""
import argparse
import collections
import fnmatch
import glob
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPLANATION = ('<table', 'class="table-wrap"', 'class="box rule-box"',
               'class="examples"', 'gv gv-open')
MEANING = {
    'en': r'\b(we use|is used|are used|expresses?|means|to talk about|used for|refers to)\b',
    'de': r'\b(verwendet|benutzt|drückt|bedeutet|wird .{0,20}verwendet|dient|bezeichnet)\b',
    'es': r'\b(usamos|se usa|se utilizan?|sirve para|expresa|indica|se refiere)\b',
    'pt': r'\b(usamos|usa-se|utiliza-se|serve para|expressa|indica|refere-se)\b',
    'fr': r'\b(on utilise|s.utilise|sert à|exprime|indique|désigne|employé)\b',
    'it': r'\b(si usa|usiamo|si utilizza|esprime|indica|serve a|si riferisce)\b',
    'ru': r'\b(используется|употребляется|выражает|означает|обозначает|служит)\b',
    'el': r'\b(χρησιμοποιείται|εκφράζει|σημαίνει|δηλώνει)\b',
}
TITLE_SPLIT = re.compile(r'\s*\(\d+/\d+\)\s*$')
OBSERVE = re.compile(r'👀|Что вы замечаете|What do you observe|Qu.observez-vous|'
                     r'Was beobachten|Qué observas|O que observa|Cosa osservi', re.I)
MEANING_HEADER = re.compile(r'<th[^>]*>\s*(?:значение|meaning|significado|bedeutung|sens|significato|'
                            r'значення|मतलब)\s*</th>', re.I)
THEME = re.compile(r'gv-theme|Словарная тема|Vocabulary theme|Thème lexical|Tema de vocabulario|'
                   r'Tema lexicale|Thema|Vocabulário|Palabras del tema|Palavras do tema|'
                   r'Wörter zum Thema|Parole del tema|Λέξεις του θέματος', re.I)
CONNECT = re.compile(r'Связь тем|Connects to|Enlaza con|Lien avec|Collegamenti|'
                     r'href="[^"]*topics/[^"]+\.html"', re.I)


def body(text):
    m = re.search(r'<main\b.*?</main>', text, re.S)
    t = m.group(0) if m else text
    t = re.sub(r'<(script|style)\b.*?</\1>', '', t, flags=re.S | re.I)
    t = re.sub(r'<[^>]+>', ' ', t)
    return html.unescape(t)


def first(text, needles):
    hits = [text.find(n) for n in needles]
    hits = [h for h in hits if h >= 0]
    return min(hits) if hits else -1


def title_of(text):
    m = re.search(r'<h1[^>]*>(.*?)</h1>', text, re.S)
    return html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip() if m else ''


def pages():
    cfg = os.path.join(ROOT, 'config', 'nonlesson_topics.json')
    excludes = []
    if os.path.exists(cfg):
        excludes = [e['glob'] for e in json.load(open(cfg, encoding='utf-8')).get('exclude', [])]
    for path in sorted(glob.glob(os.path.join(ROOT, 'manuals', '*', 'grammar', '*', 'topics', '*.html'))):
        rel = os.path.relpath(path, ROOT)
        if any(fnmatch.fnmatch(rel, g) for g in excludes):
            continue
        text = open(path, encoding='utf-8', errors='replace').read()
        if 'http-equiv="refresh"' in text:
            continue
        yield path, rel, text


def audit():
    stats = collections.defaultdict(collections.Counter)
    titles = collections.defaultdict(list)
    rows = []
    for path, rel, text in pages():
        lang = rel.split('/')[1]
        level = rel.split('/')[3]
        b = body(text)
        has_meaning = bool(re.search(MEANING.get(lang, r'$^'), b, re.I))
        has_meaning = (has_meaning or 'gv-formula' in text or 'outcome-banner' in text
                       or bool(OBSERVE.search(b)) or bool(MEANING_HEADER.search(text))
                       or bool(THEME.search(b)))
        has_formula = 'gv-formula' in text
        has_lesson = ('cosyplatform' in text or 'btn-practice-link' in text
                      or 'COSYpractice' in text or bool(CONNECT.search(text)))
        ccq = text.find('<div class="ccq-panel"')
        explanation = first(text, EXPLANATION)
        ccq_first = ccq >= 0 and explanation >= 0 and ccq < explanation
        has_h1 = '<h1' in text
        t = TITLE_SPLIT.sub('', title_of(text)).strip().lower()
        if t and not rel.split('/')[-1].startswith(('part-', 'en.html', 'de.html', 'es.html',
                                                    'pt.html', 'ru.html', 'fr.html', 'it.html',
                                                    'el.html', 'ba.html', 'br.html', 'cv.html',
                                                    'hy.html', 'ka.html', 'tt.html')):
            titles[(lang, level, t)].append(rel)

        c = stats[lang]
        c['pages'] += 1
        c['no_meaning'] += 0 if has_meaning else 1
        c['no_formula'] += 0 if has_formula else 1
        c['no_lesson'] += 0 if has_lesson else 1
        c['ccq_first'] += 1 if ccq_first else 0
        c['no_h1'] += 0 if has_h1 else 1
        rows.append({'lang': lang, 'level': level, 'path': rel, 'meaning': has_meaning,
                     'formula': has_formula, 'lesson': has_lesson, 'ccq_first': ccq_first,
                     'h1': has_h1})

    duplicates = [{'lang': k[0], 'level': k[1], 'title': k[2], 'paths': v}
                  for k, v in titles.items() if len(v) > 1]
    return stats, duplicates, rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--report', action='store_true')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args()

    stats, duplicates, rows = audit()
    if args.json:
        print(json.dumps({'stats': stats, 'duplicates': duplicates}, indent=2, ensure_ascii=False))
        return

    fields = ['pages', 'no_meaning', 'no_formula', 'no_lesson', 'ccq_first', 'no_h1']
    print('lang ' + ' '.join(fields))
    for lang in sorted(stats):
        print(lang, ' '.join(str(stats[lang][f]) for f in fields))
    print('TOTAL', ' '.join(str(sum(stats[l][f] for l in stats)) for f in fields))
    print(f'\n{len(duplicates)} duplicate title group(s) in the same level')
    for d in duplicates[:20]:
        print(' ', d['lang'], d['level'], '|', d['title'])
        for p in d['paths']:
            print('     ', p)

    if args.check:
        bad = [(r['path'], 'CCQ before explanation') for r in rows if r['ccq_first']]
        bad += [(r['path'], 'no <h1>') for r in rows if not r['h1']]
        if bad:
            for path, why in bad[:10]:
                print('FAIL', path, why)
            sys.exit(f'{len(bad)} structural pedagogical fault(s)')


if __name__ == '__main__':
    main()
