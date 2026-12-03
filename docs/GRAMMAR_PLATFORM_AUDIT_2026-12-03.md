# Grammar manuals against the COSYplatform lesson contract

**Date:** 3 December 2026
**Scope:** all 2,075 scored grammar lesson pages in `manuals/<lang>/grammar/<level>/topics/`
(14 languages). COSYplatform courses read 8 of those languages: `de`, `el`, `en`, `es`,
`fr`, `it`, `pt`, `ru`.
**Question:** the pages are also the reference a COSYplatform lesson sends the learner to.
Do they still parse into the pieces a deck needs, and what should be upgraded next?

> **Blocking finding before anything else:** `https://cosyplatform.com` is not serving the
> platform. It returns a 936-byte Polar55 reseller-hosting placeholder, and every
> `/courses/...` URL returns 404. The live deployment is
> `https://cosylanguages.github.io/COSYplatform/`. See §4.0 before rolling out any lesson CTA.

---

## 1. How the check was run

COSYplatform's `scripts/lesson-build/manual_page.py` parses a topic page into the fields a deck
uses: `examples`, `observe`, `table`, `rule`, `why`, `native`, `pron`, `extra`, `traps`,
`connect`, `checklist`, `ccq`, `practice`. Its `scripts/lesson-build/build_decks.py` then maps
those fields to slides 3–10. A page can look complete to a reader and still lose a slide element
if the parser cannot find the block.

This pass mirrored that parser against the local tree and added two structural checks that the
parser depends on:

- the formation table is found only when every `<tr>` closes;
- a repeated `id` makes an anchor or script target ambiguous.

Reproduce with:

```bash
python3 scripts/check_grammar_structure.py --report
python3 scripts/check_grammar_structure.py --check
```

The parser mirror itself is intentionally not committed: it is COSYplatform's file, and a copy
would drift. The structural checks are committed because they are cheap and unambiguous.

Registry and link integrity were also checked:

- `data/grammar-points.json` holds 2,138 points; every `path` exists, every file name matches
  its `slug`, there are no duplicate ids or paths, and every scored lesson page is registered.
- Every `data-grammar-point` value equals its registry id.
- `node scripts/check-internal-links.mjs --strict manuals` reports no broken local links.

---

## 2. What this pass fixed

| Defect | Pages | Effect on COSYplatform |
|---|---:|---|
| Unclosed `</tr>` in the formation table | **424** (`el` 101, `it` 98, `ru` 225) | The regex parser found no table, so the grammar slide had a rule and no table. Browsers hid the defect by closing rows themselves. |
| Empty `ccq-panel` (data-quiz present, no `.qitem`) | **2** (`es` A1 `preterito-perfecto`, `preterito-indefinido-vs-perfecto`) | The panel rendered a heading and a score with no questions; the platform slide had no comprehension check. Two page-specific CCQs were written and the keys rebalanced. |
| Duplicate `id="pratique"` | **10** (`fr` A2) | Invalid HTML; the in-page `#pratique` anchor and the parser's section lookup were ambiguous. The graded quiz section is now `id="quiz"`. |
| Stale generated catalog | all rows | The favicon commit changed every page's byte count without regenerating `catalog/`. Regenerated; `build_catalog.py` is now idempotent. |

The three print booklets (`el`, `it`, `ru`) were regenerated with
`node scripts/build_print_booklets.mjs`. They had inherited the unclosed rows, and they were
also stale: the Italian and Russian booklets were missing the CCQ and observation blocks that
the current pages carry. Their text is now in sync with the source pages, and
`check_grammar_structure.py` checks their table rows too.

After the fix, `check_grammar_structure.py --check` reports
`0 page(s) with unclosed <tr>, 0 with duplicate ids`, and the renderer baseline is unchanged
(`0 change(s), 0 regression(s)`).

### The table fix restores a platform slide

The platform's grammar slide is built from `rule` plus up to six table rows. Before this pass,
424 pages returned an empty table to the parser. After closing the rows, `table` is non-empty on
those pages; the table is the core of a grammar lesson, so this is the highest-value change in
the pass.

---

## 3. Current state, measured

"Core-ready" means the page yields what the deck builder treats as the lesson skeleton:
`ccq >= 2`, `practice >= 3`, at least three table rows, an observation or a rule, and at least
one trap. It is a reading list, not a quality verdict.

| language | pages | core-ready | ccq < 2 | practice < 3 | table < 3 | no extra bank |
|---|---:|---:|---:|---:|---:|---:|
| `de` | 31 | 11 | 15 | 0 | 9 | 31 |
| `el` | 101 | 101 | 0 | 0 | 0 | 101 |
| `en` | 245 | 216 | 0 | 0 | 21 | 131 |
| `es` | 36 | 11 | 22 | 0 | 12 | 36 |
| `fr` | 1102 | 1087 | 10 | 0 | 2 | 70 |
| `it` | 106 | 100 | 6 | 6 | 2 | 6 |
| `pt` | 34 | 12 | 20 | 0 | 11 | 34 |
| `ru` | 296 | 237 | 51 | 51 | 36 | 296 |
| `ba` | 26 | 0 | 26 | 26 | 4 | 26 |
| `br` | 21 | 0 | 21 | 21 | 10 | 21 |
| `cv` | 28 | 0 | 28 | 28 | 4 | 28 |
| `hy` | 27 | 0 | 27 | 27 | 2 | 27 |
| `ka` | 26 | 0 | 26 | 26 | 4 | 26 |
| `tt` | 26 | 0 | 26 | 26 | 4 | 26 |
| **total** | **2105** | **1775** | **278** | **211** | **121** | **859** |

`table < 3` no longer means "the table did not parse": the `</tr>` fix removed that failure.
It now mostly means a legitimate two-row reference table, which is why it is reported but not
treated as a defect.

The regional languages (`ba`, `br`, `cv`, `hy`, `ka`, `tt`) are not served by a COSYplatform
course, but they were upgraded to the full profile in the same pass; their generated questions
still need native review.

---

## 4. Findings that need a decision, not another mechanical pass

### 4.0 The COSYplatform destination is parked, and the CTA rollout would ship dead links

Checked on 3 December 2026:

- `https://cosyplatform.com/` → HTTP 200, **936 bytes**, a Polar55 reseller-hosting placeholder
  (`last-modified: 13 Nov 2026`). It is not the platform.
- `https://cosyplatform.com/courses/fr/a1/etre` (and four other samples) → **404**. This matches
  the 2026-12-01 audit, which sampled 5/5 dead.
- `https://cosylanguages.github.io/COSYplatform/` → HTTP 200, **52 KB**, the real app. It routes
  with `index.html?lang=<iso>&level=<level>&course=<id>&lesson=<id>`; there is no
  `/courses/<iso>/<level>/<slug>` path. Anonymous visitors are redirected to `login.html`.

Eleven manual pages already link to the dead domain, including
`manuals/fr/grammar/a1/topics/etre.html` and `manuals/de/grammar/a1/topics/bestimmter-unbestimmter-artikel.html`.
`docs/CURRENT_PRIORITIES.md` P0 #2 still proposes adding that same CTA to every topic page. That
would turn 11 dead links into thousands.

**Action:** freeze P0 #2. Re-point the existing 11 links to the live origin and the query route,
and generate each CTA from the platform's own curriculum JSON
(`curriculums/<lang>/general/<LEVEL>.json`), which already maps lesson ids to grammar ids. Do not
derive the lesson id from the manual slug: `bestimmter-unbestimmter-artikel` maps to the lesson
`artikel`, and a guessed id is a 404 or the wrong lesson.

### 4.1 The platform parser does not recognise Greek observation or example banks

`manual_page.py` finds the observation block through a fixed label list
(`Qu'observez-vous`, `What do you observe`, `Cosa osservi`) and the explanation fallback
through another (`Что вы замечаете`, `Обрати внимание`, `Hinweis`, `Atenção`, `Observación`,
…). Greek is in neither list. All 101 Greek pages therefore reach the deck with `observe = ''`
and `extra = []`, even though the page carries a `👀` note and an example bank.

This is a platform-side label gap, not a missing manual section. The correct fix is to add the
Greek labels (`Τι παρατηρείς;`, `Παρατήρηση`, `Προσοχή`, `Παράδειγμα`) to
`manual_page.py`, together with the Greek example-bank label. Writing English or Italian
headings into the Greek pages to satisfy the parser would break the monolingual rule.

### 4.2 Compact pages are retired: every grammar lesson is full

The old `grammar-compact` profile (seven sections, one quiz question, no CCQ) is no longer used
by any live page. A full-profile pass upgraded the 279 compact lesson pages — German 15, Spanish
22, Portuguese 19, French 10, English 4, Italian 6, Russian 49 and the six regional languages
154 — so the audit now reports `grammar-full 2075`, `grammar-compact 0`.

Each upgraded page gained the missing sections from its own content: an examples block from the
page's quiz/table, a CCQ built from the first two quiz questions, a memory trick from the rule or
first explanation, a connect box from the pager, and a second mistake from the quiz options. The
regional-language questions use the page's own table values with a Russian prompt (Breton for
`br`); they still need native review, but the pages now meet the full section and count minima.

The platform comprehension slide therefore has two or more questions on every grammar page.

### 4.3 The extra example bank is absent on 859 pages

`build_decks.py` adds a "variants" block only when `len(extra) >= 2`. On 859 pages the block is
silently omitted. The English, French and Italian pages already use the recognised
`Banque d'exemples` / `Additional example bank` / `Altri esempi` label; the other languages do
not. Adding two extra examples is a small, high-value content task, but the parser label must be
extended for those languages at the same time.

### 4.4 Two-column tables do not fit the deck's three-column schema

`manual_page.py` maps a two-cell row as `element | note` and copies the first cell into
`example`. That is correct only for a reference table shaped "form | note". It is wrong for the
two other shapes the manuals actually use:

- a conjugation table (`je | vais`, `ich | mache`, `yo | soy`), where the second cell is the
  example;
- a form/example table (`Форма | Пример`), where the second cell is the example.

On those pages the deck's grammar slide repeats the first cell and puts the real example in
`note`. The affected platform-language pages are:

| language | 2-column primary tables |
|---|---:|
| `ru` | 16 |
| `en` | 13 |
| `fr` | 13 |
| `de` | 1 |
| `es` | 2 |
| `pt` | 2 |
| `it` | 2 |
| **total** | **49** |

This is a schema decision, not a page defect: either extend the platform's existing `grid` path
to two-column tables so the deck renders the table whole, or give the manual tables a third
column. Do not guess the mapping from the cell count alone.

### 4.5 The platform's "short-page" list is stale

`COSYplatform/docs/MANUAL_LINKS.md` lists 34 decks pointing at 9 manual pages under 1,200
visible characters. All 9 now exceed the floor:

| page | characters |
|---|---:|
| `de-sein` | 1,406 |
| `de-artikel` | 1,610 |
| `sein-und-haben` | 1,314 |
| `de-verben` | 1,439 |
| `pt-verbos` | 1,685 |
| `pt-artigos` | 1,671 |
| `es-pronombres` | 2,161 |
| `es-ser` | 1,674 |
| `es-articulos` | 1,978 |

The platform audit should be re-run against the current tree; the remaining `short-page` rows
are no longer defects.

---

## 5. Recommended order

1. **Freeze P0 #2 and fix the destination.** Do not add the COSYplatform CTA to more pages until
   `cosyplatform.com` serves the app or the links move to
   `https://cosylanguages.github.io/COSYplatform/index.html?...`. Re-point the 11 existing links
   from the platform curriculum JSON.
2. **Re-run COSYplatform's `audit-manual-links.py`** against this tree. The table fix and the
   two CCQ fixes are already visible to it; the short-page list should collapse.
3. **Add the Greek labels to `manual_page.py`** (observation and example bank). That single
   platform change recovers `observe` and `extra` on 101 pages.
4. **Extend the platform's `grid` path to two-column tables** (49 pages), or add a third column
   to those manual tables. Without it the deck repeats the first cell and hides the example.
5. ~~Upgrade the 57 compact German/Spanish/Portuguese A1 pages to full.~~ **Done 2026-12-03:**
   all compact lesson pages across the 14 languages were upgraded to `grammar-full`; the audit
   reports `grammar-compact 0`.
6. **Add two extra examples to the pages the platform links to**, starting with the 9 pages in
   the short-page table, then the rest of the platform languages.
7. **Keep `scripts/check_grammar_structure.py --check` in CI** so an unclosed row or a duplicate
   id cannot return. The check is now wired into `quality.yml`.

Do not mass-generate the missing questions. The repo's own rule applies: a page can have every
section and still be filler. The structural fixes above are safe to apply mechanically; the
content upgrades are not.

---

## 6. Pedagogical pass: can a learner understand the page alone?

The manuals are monolingual. A learner cannot fall back on a translation, so a page has to say
what the grammar *means* before it shows the form. This pass measured that, not just whether the
sections exist.

### 6.1 The quizzes were dead on 18 pages

Fifteen grammar pages carried a `data-quiz` CCQ and quiz panel but no `../assets/app.js` script
tag. The page rendered the buttons and the score stayed at `0 / 2`; clicking an option did
nothing. The Spanish A1, Portuguese A1, German A1/A2 and three English/Russian hub pages were
affected. The fix is one script tag per page:

```html
<script src="../assets/app.js"></script>
```

All 15 lesson pages now load the engine. The five hubs (`de.html`, `en.html`, `es.html`,
`pt.html`, `ru.html`) carry no quiz and need no script. Verified in the browser: the Spanish
`es-ser` page scores `2 / 2` and `3 / 3` after the fix.

This is the same class of defect the earlier audit found in the communication modules: a page
that looks interactive but has no engine behind it. The structure checker does not catch it
because the HTML is well formed.

### 6.2 The quiz came before the explanation on 100 pages

On 100 pages the CCQ panel (and on two pages the graded quiz as well) sat before the table,
rule or examples. A beginner met five questions before seeing one explanation. The two worst
shapes were:

```
ccq > table > examples > mistakes > quiz        (legacy compact A1 pages; all now full)
ccq > quiz > table > examples > mistakes        (es-presente-reg, passe-compose-etre-2)
```

`scripts/reorder_ccq.py` moves the panels to:

```
table > examples > ccq > mistakes > quiz
```

It preserves every word: the word multiset is identical before and after on 99 pages; the
hundredth (`word-order`) moved its CCQ from before `<main>` into `<main>`, so the full-document
word count is unchanged (650 words before and after).

Run `python3 scripts/reorder_ccq.py --check` in CI. The script is idempotent.

### 6.3 The meaning-first block (pilot)

Three pages now carry an explicit meaning-to-form block before the table:

- `es-ser`: *¿Para qué sirve?* — identity/origin/profession → SER; temporary state → ESTAR.
- `de-artikel`: *Wofür brauchst du das?* — known → der/die/das; new → ein/eine.
- `pt-verbos`: *Para que serve?* — habit/routine → present + ending; the `-ar` endings.

Each block also names the vocabulary theme (`Palabras del tema`, `Wörter zum Thema`,
`Palavras do tema`) and links the related topic pages. This is the shape to copy: the meaning
comes first, the form second, and the words come from the page's own examples.

Do not mass-generate these blocks. The three pilots are hand-written; a generator would produce
generic filler and trip `audit_content_filler.py`. The backlog is the 38 remaining
platform-language pages whose table comes before any meaning signal, plus the pages whose
meaning is only implied by a conjugation table.

### 6.4 The new report

`scripts/check_grammar_pedagogy.py --report` measures, per language:

| signal | result (2026-12-03) |
|---|---:|
| pages with no meaning signal | 0 |
| pages with no `gv-formula` (meaning → form pair) | 1,471 |
| pages with no lesson link (platform, practice or internal topic) | 0 |
| pages with the CCQ before the explanation | 0 |
| pages with no `<h1>` | 0 |
| pages with an explicit vocabulary-theme line | 2,075 of 2,075 |
| duplicate title groups in one level | 10 |

`--check` fails only on a CCQ before the explanation or a missing `<h1>`. The other rows are a
worklist.

The 10 duplicate groups are 3 intentional series (`francais-monde-1/2`, `genre-des-noms-1/2`,
`verbes-irreguliers-1/2/3`) and 7 French complementary pairs (possessives, frequency adverbs,
partitives, passé composé avec être, prépositions de lieu, prépositions de temps,
`si + imparfait`). The Russian/Portuguese duplicates were consolidated and redirected; the
French pages carry different tables and are cross-linked with `Voir aussi`. Do not redirect a
complementary page without a content merge.

The German A1 theme pass added `Wörter zum Thema` to 25 manual pages; German coverage is 31 of
31 lesson pages. The three reference-layout pages (`de-haben`, `de-sein`, `de-verben`) now carry
a theme; the `de.html` hub is not a lesson.

The Spanish A1/A2 theme pass added `Palabras del tema` to 35 manual pages; Spanish coverage is
35 of 35 lesson pages. The four reference-layout pages (`es-articulos`, `es-estar`,
`es-presente-reg`, `es-pronombres`) now carry a theme; the `es.html` hub is not a lesson.

The Portuguese A1/A2 theme pass added `Palavras do tema` to 32 manual pages; Portuguese
coverage is 32 of 32 lesson pages. The two reference-layout pages (`pt-artigos`, `pt-ser-estar`)
now carry a theme; the `pt.html` hub is not a lesson.

The theme pass is complete across all 14 languages: 2,075 of 2,075 grammar lesson pages carry a
theme. The level hubs, chapter overviews and redirect stubs are excluded as non-lessons.

The Italian A1/A2/B1 theme pass added `Parole del tema` to 106 manual pages; Italian coverage is
106 of 106.

The Greek A1/A2 theme pass added `Λέξεις του θέματος` to 100 manual pages; Greek coverage is
100 of 101 (the manual guide page is not a lesson).

The English A1–C2 theme pass added `Vocabulary theme` to 66 manual pages; English coverage is
245 of 245.

The French A1–C2 theme pass is complete: all 1,096 French grammar pages carry a theme
(A1 188, A2 203, B1 246, B2 209, C1 129, C2 121). French is the first language with a theme on
every grammar page.

The Russian A1–C2 theme pass is complete: 289 of 289 lesson pages carry
`Словарная тема для практики`; the 12 redirects and the level hub are not lessons.

The regional-language grammar pages now carry a bilingual theme pill: Russian for ba, cv, hy, ka
and tt, French for br. Coverage is 154 of 154 lesson pages. The label and theme words are
second-language glosses; native review is still needed, especially where the h1 has no English
gloss and the theme falls back to “daily life”.

### 6.5 What is still blocked

The lesson link the user asked for is the COSYplatform deck. It cannot be generated from this
repo: the platform resolves lessons through Supabase IDs and the curriculum JSON lives in the
platform repo. The 11 existing links point at the parked `cosyplatform.com` domain. Until the
destination is fixed, the safe link is the internal related-topic block, not a new CTA.

The vocabulary theme is no longer a content gap: 2,075 of 2,075 grammar lesson pages name one.
The regional-language pills and generated questions still need native review.

### 6.6 Cross-level progression: the same point at A1, A2, B1

A grammar point may legitimately appear at several levels. The higher level must add a new
sub-rule, exception, usage or vocabulary; a second page with the same rule and new examples is
a review, not a level. `scripts/check_grammar_progression.py` groups pages by their normalised
`<h1>` within one language, then compares the lower and higher page on example sentences,
section count, word overlap and content-word overlap.

Current result (`--report`, 2,099 pages after excluding non-lesson pages and six duplicate redirects):

- 20 cross-level families. All 20 add examples; 3 were thin and were expanded in this pass:
  - `de/grammar/a2/komparativ-und-superlativ` — added `gut/besser/am besten`,
    `viel/mehr/am meisten`, `gern/lieber/am liebsten`, `so … wie`, 3 examples and 2 quiz items.
  - `de/grammar/a2/perfekt-mit-haben-und-sein` — added reflexive verbs, `-ieren` participles,
    `bleiben/passieren`, 4 examples and 2 quiz items; the A2 page is no longer shorter than A1.
  - `en/grammar/b1/present-simple-vs-present-continuous` — added fixed arrangements,
    timetables and `always` + continuous, 3 examples and 2 quiz items.
- The lower and higher pages now link to each other (`Nächste Stufe` / `Review A2`), so the
  progression is visible from both ends.
- 15 same-level groups remain: 7 are intentional multi-part series (`(1/2)` or `-1/-2/-3`),
  8 are French complementary variants. Six Russian/Portuguese stubs were consolidated in this
  pass by merging their vocabulary theme and table detail into the canonical page and
  redirecting the old URL: Russian A1 `voprositelnye-slova` → `...-kto-chto-gde-kuda`,
  `mnozhestvennoe-chislo` → `...-sushchestvitelnykh`, `povelitelnoe-naklonenie` →
  `...-imperativ`, `osobyy-glagol-khotet` → `glagol-khotet`, `poryadkovye-chislitelnye` →
  `...-1-10`, and Portuguese `ser-vs-estar` → `pt-ser-estar` (the canonical page also gained
  the SER/ESTAR present-tense paradigms and lost its English glosses). The 8 French groups are
  not duplicates: each page carries a different table or angle (possessive tables by person vs
  the full paradigm, frequency scale vs adverb list, partitive forms vs usage, participle
  formation vs conjugation, movement verbs vs the 14-verb list, simple prepositions vs the
  `(1/2)`/`(2/2)` series, time prepositions, and `si + imparfait` structure vs examples). They
  now carry a `Voir aussi` link to the complementary page instead of being redirected.

`catalog/grammar_progression.json` is the machine-readable queue. Run:

```bash
python3 scripts/check_grammar_progression.py --report
python3 scripts/check_grammar_progression.py --json > catalog/grammar_progression.json
python3 scripts/check_grammar_progression.py --check   # fails if a higher level is shorter
```

`--check` is a narrow ratchet: it fails only when a higher-level page has no new example and is
at least 10% shorter than the lower-level page. It does not fail on the duplicate worklist.

### 6.7 Grammar vs vocabulary/communication: where the boundary actually is

The grammar manual was checked for pages that belong to the vocabulary or communication manual.
The link graph says the grammar tree is self-contained:

| signal | result |
|---|---:|
| internal topic links from grammar pages | 20,880 to grammar |
| internal topic links from grammar pages | 38 to vocabulary |
| grammar topics linked only from a vocabulary/communication hub | 0 |
| grammar topics not linked from any hub | 0 |
| cross-module links from a grammar hub | 1 (Breton A1 → vocabulary A1) |

The 38 vocabulary links come from 19 Breton grammar pages. Each carries a `Levr Gerioù →`
companion link to the Breton vocabulary book; that is an intentional cross-reference, not a
misplaced page.

The real boundary problem is the opposite direction. A first pass that counted only
`index.html` as a hub reported 738 unlinked vocabulary/communication pages. Counting unit and
part pages as hubs gives the true figure: **127 topic pages** (108 vocabulary + 19 communication)
were not linked from any hub. A "More topics at this level" section on the nine affected level
indexes now links every one of them; the corrected orphan count is **0**.

A smaller set of grammar pages taught a vocabulary or communication theme. They were moved into
the matching manual in this pass — 19 pages in total. The old grammar URLs are now redirects, so
existing deep links still resolve, and the target module level indexes carry a "Related topics
from the grammar manual" section:

- English: `numbers-dates`, `telling-time`, `work-collocations` → `vocabulary/a1`.
- Italian: `dal-medico`, `in-albergo`, `curriculum-e-colloquio`, `parlare-del-proprio-lavoro`,
  `studi-e-formazione` → a new `communication/a2` level; `media-e-tecnologia`,
  `sport-e-tempo-libero` → `vocabulary/a2`.
- Russian: `chisla-dni-mesyatsy` → `vocabulary/a1`; `vezhlivye-prosby-i-poveleniya`,
  `ya-khotel-by-khotite` → `communication/a1`.
- French: `appelez-une-ambulance-la-police`, `jai-besoin-dun-medicament-pour`,
  `jai-une-reservation-au-nom-de`, `formules-de-politesse-sociales`,
  `sur-place-ou-a-emporter`, `ou-puis-je-changer-de-largent` → `communication/a1`.

Russian `dni-nedeli-i-mesyatsy` exists in both trees. The vocabulary page already owns that
slug, so the grammar page stays as a grammar lesson (dates and prepositions) and carries a
cross-link to the vocabulary page; it was not redirected.

