"""Generate the Greek B1 grammar shelf.

Each page follows the A2 house frame: outcome banner, guided-discovery lines, examples, observation,
CCQs, a form table and rule box, why/native/pronunciation notes, extra examples, traps, checklist and
practice. The deck builder reads the same sections, so a page is both a learner page and a deck source.

    python3 scripts/build_el_b1_topics.py
"""
import html
import json
import os
from string import Template

from el_b1_topics_data import TOPICS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'manuals/el/grammar/b1')
LEVEL = 'B1'

PAGE = Template('''<!doctype html>
<html lang="el" data-lang-theme="el">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>$title · Ελληνική Γραμματική B1</title>
<meta name="description" content="$title: $subtitle">
<link rel="stylesheet" href="../../../../../shared/styles/lang-accents.css">
<link rel="stylesheet" href="../../../../../shared/styles/tokens.css">
<link rel="stylesheet" href="../../../../../shared/styles/base.css">
<link rel="stylesheet" href="../../../../../shared/styles/components.css">
<link rel="stylesheet" href="../../../../../shared/styles/layout.css">
<link rel="stylesheet" href="../assets/style.css">
<link rel="stylesheet" href="../../../../../shared/styles/manual-look.css">
<link rel="stylesheet" href="../../../../../shared/vendor/ecosystem-strip/ecosystem-strip.css?v=20261202-3">
<link rel="canonical" href="https://cosylanguages.github.io/COSYManuals/manuals/el/grammar/b1/topics/$slug.html">
<link rel="icon" href="../../../../../favicon.svg" type="image/svg+xml">
</head>
<body>
<div data-ecosystem-strip data-self="manuals"></div>
<nav id="cosy-nav" aria-label="Breadcrumb">
  <ol class="breadcrumb">
    <li><a href="../../../../../index.html">COSYManuals</a></li>
    <li><a href="../../../index.html">Ελληνικά</a></li>
    <li><a href="../../index.html">Γραμματική</a></li>
    <li><a href="../index.html">B1</a></li>
    <li><span aria-current="page">$title</span></li>
  </ol>
</nav>
<header class="sd-sticky-header">
  <div class="sd-header-inner">
    <nav class="sd-jump-links" aria-label="In-page section navigation">
      <a class="sd-jump-link" href="../index.html">← B1</a>
      <a class="sd-jump-link" href="../../index.html">Γραμματική</a>
      <a class="sd-jump-link" href="../../../index.html">Ελληνικά</a>
    </nav>
  </div>
</header>
<main data-level="B1" class="container" id="el-b1-$slug" data-grammar-point="el-b1-$slug">
  <div class="page-head">
    <span class="eyebrow">$eyebrow</span>
    <h1>$title</h1>
    <p class="subtitle">$subtitle</p>
    <hr class="rule">
  </div>
  <div class="outcome-banner">🎯 <strong>Επικοινωνιακός στόχος:</strong> $outcome</div>
  <section class="gv gv-open">
    <ul class="gv-lines">$gv_lines</ul>
    <p class="gv-formula"><span class="gv-rule">$formula</span></p>
  </section>
  <section class="examples"><span class="label">Παραδείγματα σε χρήση</span><ul>$examples</ul></section>
  <div class="box mint"><h3>👀 Τι παρατηρείτε;</h3><p>$observe</p></div>
  <section id="ccq">$ccq</section>
  <section id="regola">
    <div class="table-wrap" tabindex="0" role="region" aria-label="$title">
      <table><thead><tr><th scope="col">Δομή</th><th scope="col">Λειτουργία στα ελληνικά</th><th scope="col">Παράδειγμα</th></tr></thead>
      <tbody>$rows</tbody></table>
    </div>
    <div class="box rule-box"><p><strong>Κανόνας:</strong> $rule</p></div>
  </section>
  <div class="box why"><h3>★ Γιατί έχει σημασία</h3><p>$why</p></div>
  <div class="box native"><h3>💭 Σκεφτείτε σαν φυσικός ομιλητής</h3><p>$native</p></div>
  <div class="pron-callout"><h3>🗣️ Σημείωση προφοράς</h3><p>$pron</p></div>
  <div class="examples"><span class="label">Περισσότερα παραδείγματα</span><ul>$extra</ul></div>
  <div class="mistakes"><div class="m-title">⚠️ Συχνά λάθη</div>$traps</div>
  <div class="box memory"><h3>💡 Μνημονικός κανόνας</h3><p>$memory</p></div>
  <div class="box connect"><h3>🔗 Συνδέσεις</h3><p>$connect</p></div>
  <div class="checklist" data-key="$slug"><h3>🎯 Μπορείτε ήδη να το χρησιμοποιήσετε;</h3>$checklist<div class="check-progress"></div></div>
  <section id="pratica">$practice</section>
  <p class="pager"><a class="prev" href="../index.html">← Πίσω στο εγχειρίδιο</a></p>
</main>
<footer class="site"><div class="container"><div>COSYlanguages · Ελληνική Γραμματική B1</div></div></footer>
<script src="../assets/app.js"></script>
<script src="../../../../../shared/vendor/ecosystem-strip/ecosystem-strip.js?v=20261202-3" defer></script>
</body>
</html>
''')

INDEX = Template('''<!doctype html>
<html lang="el" data-lang-theme="el">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Γραμματική Ελληνικών Επίπεδο Β1 · COSYlanguages</title>
<meta name="description" content="Διαδραστικό εγχειρίδιο ελληνικής γραμματικής για το επίπεδο Β1.">
<link rel="stylesheet" href="../../../../shared/styles/lang-accents.css">
<link rel="stylesheet" href="../../../../shared/styles/tokens.css">
<link rel="stylesheet" href="../../../../shared/styles/base.css">
<link rel="stylesheet" href="../../../../shared/styles/components.css">
<link rel="stylesheet" href="../../../../shared/styles/layout.css">
<link rel="stylesheet" href="assets/style.css">
<link rel="stylesheet" href="../../../../shared/styles/manual-look.css">
<link rel="canonical" href="https://cosylanguages.github.io/COSYManuals/manuals/el/grammar/b1/">
<link rel="icon" href="../../../../favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="../../../../shared/vendor/ecosystem-strip/ecosystem-strip.css?v=20261202-3">
</head>
<body>
<div data-ecosystem-strip data-self="manuals"></div>
<nav id="cosy-nav" aria-label="Breadcrumb">
  <ol class="breadcrumb">
    <li><a href="../../../../index.html">COSYManuals</a></li>
    <li><a href="../../index.html">Ελληνικά</a></li>
    <li><a href="../index.html">Γραμματική</a></li>
    <li><span aria-current="page">B1</span></li>
  </ol>
</nav>
<main data-level="B1" class="container">
  <div class="page-head">
    <span class="eyebrow">COSYlanguages · Επίπεδο Β1</span>
    <h1>Γραμματική Ελληνικών (Β1)</h1>
    <p class="subtitle">Γνώμη, σκοπός, υποθετικοί λόγοι, παθητική φωνή, πλάγιος λόγος, μετοχές και σύνδεση ιδεών.</p>
    <hr class="rule">
  </div>
  <section class="all-pages">
    <h2>Όλες οι σελίδες αυτού του επιπέδου</h2>
    <ul class="all-pages-list">$items</ul>
  </section>
</main>
<footer class="site"><div class="container"><div>COSYlanguages · Εγχειρίδιο Ελληνικής Γραμματικής (Β1) · Διαδικτυακή Έκδοση</div></div></footer>
<script src="../../../../shared/vendor/ecosystem-strip/ecosystem-strip.js?v=20261202-3" defer></script>
</body>
</html>
''')


def esc(value):
    return html.escape(str(value), quote=True)


def quiz(items, panel):
    correct = [{'correct': item[2]} for item in items]
    out = [f'<div class="{panel}" data-quiz=\'{json.dumps(correct)}\'>',
           '<div class="quiz-head"><h2>Έλεγχος κατανόησης</h2><span class="quiz-score">Βαθμοί: 0 / %d</span></div>' % len(items)]
    for i, (question, options, correct_index, explain) in enumerate(items, 1):
        opts = ''.join(f'<button type="button" class="qopt">{esc(o)}</button>' for o in options)
        out.append(f'<div class="qitem"><div class="qtext">{i}. {esc(question)}</div>'
                   f'<div class="qopts">{opts}</div><div class="qexplain">{esc(explain)}</div></div>')
    out.append('</div>')
    return ''.join(out)


def render_topic(t, by_slug):
    rows = ''.join(f'<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>' for a, b, c in t['table'])
    gv = ''.join(f'<li>{esc(x)}</li>' for x in t['examples'])
    examples = ''.join(f'<li>{esc(x)}</li>' for x in t['examples'])
    extra = ''.join(f'<li>{esc(x)}</li>' for x in t['extra'])
    traps = ''.join(
        f'<div class="mflip"><div class="wrong-line">❌ <span class="wrong-text">{esc(w)}</span></div>'
        f'<div class="right-line">✅ <span>{esc(r)}</span></div></div>' for w, r in t['traps'])
    checklist = ''.join(
        f'<label class="check-item"><input type="checkbox"><span>{esc(x)}</span></label>' for x in t['checklist'])
    links = ' · '.join(f'<a href="{s}.html">{esc(by_slug[s]["title"])}</a>' for s in t['connect'])
    body = PAGE.substitute(
        slug=t['slug'], title=esc(t['title']), subtitle=esc(t['subtitle']), eyebrow=esc(t['eyebrow']),
        outcome=esc(t['outcome']), gv_lines=gv, formula=esc(t['formula']), examples=examples,
        observe=esc(t['observe']), ccq=quiz(t['ccq'], 'ccq-panel'), rows=rows, rule=esc(t['rule']),
        why=esc(t['why']), native=esc(t['native']), pron=esc(t['pron']), extra=extra, traps=traps,
        memory=esc(t['memory']), connect=links, checklist=checklist,
        practice=quiz(t['practice'], 'quiz-panel'))
    path = os.path.join(OUT, 'topics', t['slug'] + '.html')
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(body)


def main():
    os.makedirs(os.path.join(OUT, 'topics'), exist_ok=True)
    by_slug = {t['slug']: t for t in TOPICS}
    for t in TOPICS:
        for s in t['connect']:
            if s not in by_slug:
                raise SystemExit(f'{t["slug"]}: unknown connect target {s}')
        render_topic(t, by_slug)
    items = ''.join(
        f'<li><a href="topics/{t["slug"]}.html">{esc(t["title"])}</a></li>'
        for t in sorted(TOPICS, key=lambda x: x['title']))
    with open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8') as fh:
        fh.write(INDEX.substitute(items=items))
    print(f'wrote {len(TOPICS)} topics and index to {OUT}')


if __name__ == '__main__':
    main()
