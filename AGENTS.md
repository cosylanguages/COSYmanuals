# COSYmanuals — repository notes

## Current review
- `docs/SITE_IMPROVEMENT_AUDIT_2026-12-01.md` is the current whole-site/product review. It
  records the fixed quiz-engine bugs, the remaining 169 profile failures, the 33 quarantined
  track pages, the 3,824 empty nav containers, and the product decisions still open.
- `package.json` + `package-lock.json` pin Playwright; CI uses `npm ci`. Run
  `node tests/test_quiz_data.js` after touching an `app.js`; it fails if a module ships a
  panel type its engine does not bind.
- `scripts/check-internal-links.mjs` now validates `#fragment` targets, not just file paths.
- `scripts/add_breadcrumbs.py` replaces every empty `<nav id="cosy-nav">` with a static
  Home → language → module → level → page breadcrumb; CI runs `--check`.
- `scripts/add_topic_pagers.py` adds previous/next links from the level-index order; it leaves
  hand-written pagers alone and CI runs `--check`.
- `scripts/build_language_hubs.py` generates all 14 `manuals/<lang>/index.html` pages from the
  catalog. CI runs `--check`; do not hand-edit those hubs.

## Cross-level grammar progression
- `scripts/check_grammar_progression.py` groups grammar pages by normalised `<h1>` within one
  language and compares the lower and higher page on examples, sections and content overlap.
  20 cross-level families; all 20 add examples. `catalog/grammar_progression.json` is the
  machine-readable queue. `--check` fails only when a higher-level page has no new example and
  is at least 10% shorter than the lower-level page; it does not fail on the duplicate list.
- Three A2/B1 pages were thin and were expanded: German A2 `komparativ-und-superlativ`
  (irregular forms, `so … wie`), German A2 `perfekt-mit-haben-und-sein` (reflexive verbs,
  `-ieren`, `bleiben/passieren`) and English B1 `present-simple-vs-present-continuous`
  (arrangements, timetables, `always` + continuous). Each got new examples and two quiz items;
  lower and higher pages now link to each other.
- 15 same-level groups remain: 7 are intentional multi-part series (`(1/2)` or `-1/-2/-3`),
  8 are French complementary variants. Six Russian/Portuguese stubs were consolidated by merging
  their vocabulary theme and table detail into the canonical page and redirecting the old URL:
  `voprositelnye-slova`, `mnozhestvennoe-chislo`, `povelitelnoe-naklonenie`,
  `osobyy-glagol-khotet`, `poryadkovye-chislitelnye`, `ser-vs-estar`. The 8 French groups are
  not duplicates: each page carries a different table or angle, so they now link to each other
  with `Voir aussi` instead of being redirected. Do not redirect them without a content merge.
  The English `part-4-pronouns` chapter overview is excluded as a non-lesson page.

## Layout
- `manuals/<lang>/grammar/<level>/topics/*.html` — one grammar topic per file, 202 topics per level.
- `scripts/build_catalog.py` — regenerates `catalog/pages.json` (columns + rows). Run after any file change.
- `catalog/pages.json` — `{"columns": [...], "rows": [[...]]}`; `lang`, `kind`, `path` are the useful columns.

## Conventions
- Every topic page follows one shape: examples, rule, two comprehension checks (CCQ), formation table,
  register note, "why it matters", native-usage note, pronunciation, three inflected forms, two frequent
  mistakes, two internal links, three objectives, one final question.
- Boilerplate pages contain the literal string `Voici un exemple clair`. It is the reliable detector for
  unwritten topics.

- `node --test` auto-discovers only `*.test.js` / `*.test.mjs`. Files named `tests/test_*.js` are
  plain harnesses and must be invoked explicitly (see `quality.yml`, `studio-tests.yml`).

## Checks worth running after a batch
```bash
python3 scripts/build_catalog.py
python3 - <<'EOF'
import glob, os, re
bad = [(f, h) for f in glob.glob('manuals/**/*.html', recursive=True)
       for h in re.findall(r'href="([^"#:]+\.html)"', open(f, encoding='utf-8', errors='replace').read())
       if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(f), h)))]
print('broken links:', len(bad), bad[:5])
EOF
```

## Page gotchas
- Non-lesson pages live in `config/nonlesson_topics.json`; `audit_renderer.load_topics()` filters them and
  reports `profile_scoring.excluded_nonlessons`. Keep the list explicit rather than inferring from filename.
- Direct links inside `.topbar-inner` must inherit the topbar colour; `manual-look.css` sets
  `.topbar-inner > a { color: inherit; }`. Hard-coding a light colour made the links invisible on the white
  German topbar, while leaving the default link colour made them unreadable on the dark Russian topbar.
- German A2 pages that use `gv-*` blocks must link `shared/styles/visuals.css`; without it `.gv-lookup` is
  inline and long URLs overflow a 390 px viewport. `manual-look.css` now wraps long headings with
  `overflow-wrap: break-word` (German compounds were forcing horizontal scroll).
- `data-quiz` appears on **both** the CCQ panel and the quiz panel. A first-match replace hits the CCQ
  panel; scope any quiz edit to the substring starting at `<div class="quiz-panel"`.
- Slicing a quiz panel at the bare string `celebration-msg` cuts the `<p class="` tag in half. Slice at
  `<p class="celebration-msg"` instead, and assert `'<p class="' not in panel` afterwards.
- A grammar page needs **quiz >= 3, CCQ >= 2, mistakes >= 2, checklist >= 2** to meet the profile.
  A page can have every section and still fail on counts alone.

## COSYplatform lesson contract
- Grammar pages are also the reference COSYplatform lessons send learners to. The platform
  parses them with `COSYplatform/scripts/lesson-build/manual_page.py`; a page that renders
  perfectly can still lose a slide element if the parser cannot find the block.
- **`cosyplatform.com` is parked.** On 2026-12-03 the root served a 936-byte Polar55 reseller
  placeholder and every `/courses/...` URL returned 404. The live app is
  `https://cosylanguages.github.io/COSYplatform/`, which routes with
  `index.html?lang=&level=&course=&lesson=` and sends anonymous visitors to `login.html`.
  Do not roll out the P0 #2 lesson CTA to more pages until the 11 existing dead links are
  re-pointed; generate each CTA from `curriculums/<lang>/general/<LEVEL>.json`, never from the
  manual slug (`bestimmter-unbestimmter-artikel` → lesson `artikel`).
- **An unclosed `</tr>` breaks the platform, not the browser.** 424 pages (`el` 101, `it` 98,
  `ru` 225) shipped rows without `</tr>`; the parser's regex then found no formation table, so
  the grammar slide had a rule and no table. `scripts/check_grammar_structure.py --fix-tr`
  closed them and `--check` now guards CI. Only `<tr>` was unbalanced; `<td>`/`<th>` were fine.
- `check_grammar_structure.py --check` also fails on duplicate `id`s. Ten French A2 pages had
  two `<section id="pratique">`; the graded quiz section is now `id="quiz"`.
- Two Spanish A1 CCQ panels carried `data-quiz` with two entries but no `.qitem`, so the panel
  rendered a heading and no questions. When adding `data-quiz`, add the matching `.qitem` blocks.
- The platform parser's observation labels cover FR/EN/IT plus RU/DE/ES/PT explanation labels,
  but **not Greek**. All 101 Greek pages reach a deck with `observe` and `extra` empty; the fix
  belongs in `manual_page.py` (add `Τι παρατηρείς;`, `Παρατήρηση`, `Προσοχή`), not in the pages.
- `grammar-compact` (de/es/pt/tt/ba/cv/hy/ka/br A1) allows no CCQ, so 57 platform-language A1
  pages give the platform's comprehension slide nothing. Upgrading them is content authoring,
  not a regex pass, and the profile must be re-measured after inserting sections.
- Full audit: `docs/GRAMMAR_PLATFORM_AUDIT_2026-12-03.md`. It records 1,775 of 2,105 pages
  core-ready, 278 with `ccq < 2`, 211 with `practice < 3`, and 859 with no extra example bank.
- **Print booklets are generated, and they go stale.** `node scripts/build_print_booklets.mjs <lang>`
  copies each topic page's `<main>` into `manuals/<lang>/print/full.html`. After a content batch,
  regenerate the affected languages and run `python3 scripts/add_page_metadata.py --apply` (the
  generator does not add the canonical or favicon tags). `check_grammar_structure.py` now checks
  their table-row balance as well; the `el`, `it` and `ru` booklets were stale and had inherited
  the unclosed rows before this pass.

## Cross-level links
A link from an A1 page to an A2 page must be written `../../a2/topics/<slug>.html`, not bare `<slug>.html`.
Seven such links were repaired during the A1 completion; check new pages for the same mistake.

## Library architecture (pending decisions)
- Proposal + decision record: `docs/LIBRARY_ARCHITECTURE.md`. Read it before any
  "one shell / many manuals" work.
- Do **not** re-root content to `manuals/<skill>/...`: URLs, relative asset depth and
  COSYplatform deep links depend on language-first `manuals/<lang>/<kind>/<level>/`.
- Accent colour is burgundy `#6b202b` in `shared/css/tokens.css`; `#0abbb5` is absent and
  fails WCAG AA as text (2.39:1). Recolouring is an ecosystem rebrand, not a token edit.
- Two page renderers exist (Python `fr_topic_build` batch scripts, and
  `shared/studio/manual-core.js`); they can drift. Consolidation is a tracked decision.

## Deploy recovery
- If a Pages run ends `pages build and deployment → deploy failure` while the build job succeeded, the
  log says `Fetching artifact metadata failed`. That is a GitHub-side transient fault, not a repo fault.
- The automation token cannot re-run jobs or request a Pages rebuild (both return
  `403 Resource not accessible by integration`), and the git credential helper authenticates as a
  read-only identity. The working recovery is an empty commit on `main`:
  `git commit --allow-empty -m "Retrigger Pages deployment"` then push with the user's PAT via an
  askpass helper (`git -c credential.helper= push` with `GIT_ASKPASS`).

## Status (last update)
- French A1: 202/202 written. French A2: 202/202 written.
- **French: no page is boilerplate.** The `Voici un exemple clair` detector finds nothing in `manuals/fr`; the "B2 200 / C1 129 / C2 121 boilerplate" note was wrong. All French pages are written lessons.
- **French is a one-block campaign.** 1,041 of 1,093 French failures are a single missing memory trick. Adding one `box mint` "Astuce mémotechnique" per page converts 1:1. **French B1 is complete — 263 of 263 topic pages** (batches seventeen to twenty, French meets 174 → 420). B1 communication (10) and vocabulary (7) already passed and were never part of the failures: the level was 246 grammar pages, not 263.
**French C2 is complete — 137 of 137 topic pages** (batches twenty-one and twenty-two). French closed levels: B1 (263), C2 (137).
**French C1 is complete — 144 of 144 topic pages** (batches twenty-three and twenty-four). French closed levels: **B1 (263), C1 (144), C2 (137) — 544 of 1,101 pages.**
**French B2 is complete — 225 of 225 topic pages** (batches twenty-five to twenty-eight). French closed levels: **B1 (263), B2 (225), C1 (144), C2 (137) — 769 of 1,101 pages.**
- **French is complete: 1,102 of 1,102 meet, zero failures** (batch forty-two, A1 last twenty pages).
  French is the second complete language after English and the first with the full eleven-section shape
  enforced throughout.
- **The `rule` section is detected by `class="table-wrap"` or `<table`, not by the "Règle :" paragraph.**
  A page can state its rule in prose and still count as missing the section; what it needs is the
  formation table. Seven A1 pages were fixed that way.
- **Adding sections can raise the bar:** a page missing `examples`/`ccq` may sit in a lighter density
  profile; once the blocks land it can move to `grammar-full`, which then demands `mistakes >= 2` etc.
  Always re-measure the profile *after* inserting, not before.
- **CCQ panels are inserted as `<section id="ccq">` + `<div class="ccq-panel" data-quiz='[...]'>`** before
  the rule box (or before `mistakes` when there is no rule box). Proven in batch forty on 11 pages.
- French grammar topic totals (authoritative, from `--gaps`): A1 194, A2 202, B1 246, B2 209, C1 129,
  C2 121 = 1,101. Earlier notes claiming "A2 224" and "A1 274" were wrong.
- **Section-detection trap:** `observe` is matched by a literal `👀` in the file, so the HTML entity
  `&#128064;` fails the check even though the page renders. `memory-trick` is matched on the *decoded*
  heading text, so `&#128161;` works there. Use literal emoji for `observe`.
- **A2 needs tricks AND quiz items**: every A2 page had 1 exercise item against a minimum of 3, so each
  page takes 1 trick + 2 items. 10 of them also lack `observe`/`connects`/quiz panels entirely.
- French label convention: grammar pages use "Astuce mémotechnique" (51 uses in grammar/a1), communication pages use "Astuce mnémonique" (10 per level). Follow the module's existing label.
- French paths are `manuals/fr/<module>/<level>/topics/`, where module is `grammar`, `vocabulary` or `communication` — not `manuals/fr/<level>/`.; all 131 grammar pages linked from the 65 B1 lessons are written, and the 123 remaining topics are the unlinked extension pages.
- The old boilerplate counts are stale: the documented `Voici un exemple clair` detector matches 0 of 3,011 topic pages (verified 2026-11-29).
- German, Spanish, Italian, Portuguese, Russian, Greek, Bashkir, Chuvash, Armenian, Georgian and Tatar A1 and A2: all written.
- **No profile failures remain: 2,105 of 2,105 lesson pages meet.** Every language library is complete.
  The audit excludes 33 non-lesson pages through `config/nonlesson_topics.json`: level hubs, English,
  Russian and Breton redirect stubs, English and Russian chapter overviews and the English A2 study guide.
  They stay catalogued and on the site.
- **The audit decodes HTML entities before matching sections**, so `&#128064;` counts as 👀. But note
  `&#128065;` is 👁 (one eye), not 👀 — a tip box headed "Обрати внимание" is *not* the observation section.
- English A1 to C2: all written; it is the reference for tone and page shape.
- Full-profile quiz-depth pilot complete: all 65 short `grammar-full` quiz panels across every language now carry three questions (115 added); CCQ panels stay at two. Eight duplicate A2 quiz panels were removed. `shuffle_quiz_keys.py` recognises only `<div class="qitem">` without extra attributes, so keep new qitems attribute-free; `audit_renderer.py` only detects single-quoted `data-quiz`, so normalise rewritten panels to single quotes.
- Renderer/template audit: three densities (full grammar, compact grammar, vocab/communication); `manual-core.js` is a studio-only preview, not the page renderer. See `docs/RENDERER_AUDIT.md`.
- Renderer contract: `config/topic_sections.json` → generated `shared/studio/topic-contract.js` (drift-guarded); baseline `config/topic_baseline.json`; CI runs `scripts/audit_renderer.py --check-baseline` report-only.
- Audit scoring is profile-aware: closest contract density by Jaccard; vocabulary/communication counted but unscored. CCQ floor is 2 (standard allows 2–4).
- `python3 scripts/audit_renderer.py --gaps` prints per-language backlog (`missing:` vs `below:`); baseline stores `gaps_by_lang`.
- Memory trick is section 8: model `memoryTrick`, rendered as `box memory`, label `memoryTitle`; detector uses heading ancestry (💡 outside CCQ/quiz panels). Required in `grammar-full` only.
- Greek memory-trick pilot: complete; 101/101 pages carry `box memory`, 0 gaps.
- Italian is complete: 106 of 106 meet. Six B1 compact pages got topic-specific observe and native-speaker blocks in the December content pass; the other pages already met.
- English memory-trick pass: 185 of 215 `grammar-full` pages done — A1 content, A2, B1, B2 and C1 all complete. Only C2 (19) and the eleven A1 overview pages remain. C1 hints added **zero** meets: every C1 page also lacks `think-like`, `observe` and a quiz panel, and C2 pages lack `think-like` (19), `observe` (13) and `connects` (6). Hints alone cannot close C1/C2.
- **Measure before choosing the next section.** Ask the audit which pages fail on *one* section only; those convert 1:1. Batch ten found 21 A1 pages failing on `think-like` alone and converted all 21. Outside those, **no English page fails on `think-like` alone**, so the remaining 95 cannot be closed one section at a time. Gap counts (`think-like 95`, `observe 83`) are not yield counts.
- English think-like gaps by level: a1 25, a2 22, b1 4, b2 0, c1 25, c2 19.
- **No single-section English batch remains.** As of batch eleven (7 A1 pages given only an examples block, +7 meets), every remaining gap sits on a page missing two or more sections. Further gains need whole-page completion: pick ~10 pages and fill all their missing sections, rather than one section across ~20 pages.
- Whole-page completion works 1:1 — batches twelve to fourteen completed all 25 C1 and all 19 C2 pages and converted all 44. **C1 (26/26) and C2 (20/20) are closed.** English memory-trick coverage is now 1072 (35.6%); the only remaining gaps are the eleven A1 chapter-overview pages, held back because they have no single rule to compress.
- **A2 is closed too (22/22)** — batch fifteen, 211 → 233 meets. **A1 lessons closed in batch sixteen** (233 → 247), together with the four B1 pages that still failed. **No English lesson page fails the full profile.**
- The 22 English pages that still fail are not lessons and should not be written: eleven `en-*` redirect stubs (`<h1>Page Moved</h1>`, 1.7 KB), ten `part-*` chapter overviews that summarise units, and the A1 hub `en.html`. They are catalogued as topics so the audit scores them as lessons. English meets cannot exceed 247 of 269 until the contract distinguishes them — propose this to the user rather than writing 9 sections onto overview pages.
- A2 quiz panels already carry `data-quiz` with two entries and no `data-correct` on options: the scoring JS reads `data-quiz` only. To add a question there, append a third `{"correct": n}` to the attribute and delete the panel's `print-key` before re-running `add_print_key.py`, which skips panels that already have one.
- `grammar-full` requires two `mflip` mistakes. Many A1/A2 pages have only one — check the count before assuming a page needs no `mistakes` work.
- After a batch that makes quizzes visible, always run `python3 scripts/add_print_key.py manuals` — the print-key test fails otherwise.
- **C1/C2 quiz panels exist but are invisible to the audit**: they use `<div class="quiz-panel">` with per-option `data-correct="true"` and only two questions. The audit needs `data-quiz='[{"correct":0},...]'` on the panel and ≥3 entries. Add the attribute, a third question and keep the two in sync (derive the JSON from the options, do not hand-type it). The 11 A1 `part-1`…`part-11` chapter-overview pages are held back: they need a chapter-level summary, not a rule-level hint. English had two
  competing shapes for this block (`box mint` ×5, plain `box` ×5, both `💡 Memory trick`); the pass
  standardises on `box mint` after the mistakes block, before the connect box.
- Russian memory-trick pilot: 240/301 pages done — complete. Every Russian page that requires a memory trick has one; uses the existing Russian `box mint` + `💡 Как запомнить` shape, and the 15 A1 pages that already carried an "👁️ Обрати внимание" mint note now have a second mint block after it. 61 Russian pages still lack the hint but their compact profile does not require it.
- Page profiles: topic `density` selects a contract profile (`grammar-full` 11 sections; `grammar-compact` 7 with 1 quiz/1 mistake/2 checklist); readiness and rendering follow it.
- Page copy: `Contract.labels` (en default + all 13 other studio languages) → `labelsFor(topic)`; topic-level `labels` overrides any string; escape all labels.
- `data-quiz` is entity-escaped by `quizData()`; read it with `manual-core.parseQuizData`, not raw `JSON.parse`.

## Public-surface cleanup (2026-12-01)
- `catalog/pages.json` is now **4,725 pages** (3,012 topics, 4,699 real, 26 redirects). Regenerate
  `catalog/`, `sitemap.xml` and `library/` after any page add/remove.
- `scripts/build_sitemap.py` writes `sitemap.xml`; `robots.txt` points at it. CI checks catalog,
  sitemap and library are current, and runs the link checker in `--strict` mode for `manuals` and
  `library`.
- Local link checker is clean (was 254 broken refs). All `practice` links now go to the working
  `https://cosylanguages.github.io/COSYpractice/`; `rosetta-wall` and `hybrid` links go to local
  holding pages because their old repos 404.
- 50 pages carry `<meta name="robots" content="noindex">`; the 35 learner-facing ones also carry a
  visible `data-review-banner`: the 33 `manuals/{ba,hy,ka,tt}/general/...` English-template track
  pages plus the `tt/index.html` and `tt/grammar/a1/index.html` hubs. Teacher, print and redirect
  pages are noindexed but do not show the lesson banner. `scripts/localize_ui.py` has **no translations** for ba/cv/hy/ka/tt,
  so these need native speakers, not more regex. Do not remove the banner until `leaks == 0`.
- `manuals/{lang}/teacher-access.html` is now a public **Teacher Manual Directory**; the old
  "Private Teacher Access Portal" and lock icon are gone. `manuals/founder-portal.html` is no longer
  linked from the homepage.
- The old `student_course_code` / `COURSES` gating scripts and their dead `js/data|core` imports were
  removed from the 18 legacy A1 shell pages. There is no client-side access control left.
- `scripts/__pycache__` used to be tracked. It is now untracked and ignored via `.gitignore`; do not
  add `.pyc` files back. Set `PYTHONDONTWRITEBYTECODE=1` if you want a clean status while testing.
- `config/topic_baseline.json` was refreshed on 2026-12-01. The two "regressions" were a
  reclassification artefact: 35 pages gained a ninth section, so `closest_profile()` moved them from
  compact to full. Section coverage only rose. `audit_renderer.py --check-baseline` now reports
  `0 change(s), 0 regression(s)`; use `--gaps` for the real backlog.

## Stability pass (2026-12-01, later)
- **The ecosystem strip is vendored** at `shared/vendor/ecosystem-strip/`. Do not point live pages
  back at `https://cosylanguages.github.io/COSYlanguages/...`; that cross-repo script is unversioned.
  `python3 scripts/vendor_ecosystem_strip.py --check` enforces this, and `--update` refreshes the copy.
- **SRI on a moving cross-repo file is a trap.** The first pass pinned `ecosystem-strip.js`; the
  upstream file changed during the audit and every page would have blocked the script. SRI now covers
  only the version-pinned Supabase SDK. Verify hashes against the live URL before trusting them.
- Print booklets hide `.print-key` by default, including in print media. `?answers=1` or the
  “Teacher answer key” checkbox adds `body.teacher-edition`; PDFs are built without that class.
- `.celebration-msg` is hidden until every question in a panel of **three or more** is answered.
  Short practice panels deliberately do not celebrate.
- `scripts/shuffle_quiz_keys.py --check` keeps answer positions balanced;
  `catalog/quiz_shortages.json` is the queue of 2,885 panels with fewer than three questions.
- `scripts/audit_content_filler.py --check` is a ratchet over `catalog/content_filler.json`
  (371 generic sentences on 116 English pages). Rewrite with a teacher; do not raise the baseline.
- `scripts/build_library.py` uses a fixed `GENERATED_AT` date, so the generated library is
  deterministic and CI can check it.
- **The CCQ panels were dead on most levels.** Their buttons only worked on the seven scripts that
  selected `.ccq-panel[data-quiz]`; the other 41 `assets/app.js` files initialised `.quiz-panel` only.
  A second engine in the eight C1/C2 scripts (EN vocabulary and EN/FR/RU grammar) ignored
  `data-quiz` entirely and treated option 0 as correct, so its Quick check could also score the
  wrong answer. All now use the `data-quiz` engine. Test both panels after touching a level script.
- **Every quiz engine must bind both panels.** 38 language scripts still initialised only
  `.quiz-panel`, so their CCQ panels were dead. All engines now use
  `.quiz-panel[data-quiz], .ccq-panel[data-quiz]`. Some engines reveal explanations with
  `classList.add('show')`; `shared/styles/components.css` now defines `.qexplain.show` so the
  explanation actually becomes visible (Greek and Italian were silently not showing it).
- **Three communication A1 modules had no quiz logic at all.** `el/communication/a1`,
  `en/communication/a1` and `it/communication/a1` loaded checklist/search code only, so every
  `quiz-panel` was inert. They now carry the data-quiz engine. When adding a module, grep its
  `app.js` for `data-quiz`; a checklist script does not imply a quiz script.
- **Content-filler backlog is zero.** 116 pages / 371 hits → 0 / 0. A2 and C2 closed first,
  then C1, then the ten A1 `part-*` chapter overviews. The overview pages now carry chapter-level
  review checks instead of rule-level lesson copy. Keep the audit in CI; a generator change can
  reintroduce the templates.
- **The `word-order` A1 page is structurally unusual:** its CCQ panel sits *before* `<main>`, so a
  next-section slice removes the page head and every following section. Slice at `</div>\n\n<main`.

## Pedagogical pass (2026-12-03, later)
- **18 grammar pages had a `data-quiz` panel but no `../assets/app.js`.** The buttons rendered and
  the score stayed at `0 / 2`. Fifteen lesson pages were fixed with one script tag; the five hubs
  (`de.html`, `en.html`, `es.html`, `pt.html`, `ru.html`) carry no quiz. Verified in the browser:
  `es-ser` scores `2 / 2` and `3 / 3`. Grep every new topic for `app.js` before trusting a quiz.
- **`scripts/reorder_ccq.py`** moves a CCQ (and a quiz that also came early) after the explanation.
  It fixed 100 pages where a beginner met the quiz before the table. It preserves every word;
  `--check` is wired into CI. The two worst shapes were `ccq > table` and `ccq > quiz > table`.
- **Meaning-first pilot** on `es-ser`, `de-artikel`, `pt-verbos`: a `box meaning` block before the
  table with a meaning → form pair, a vocabulary-theme line and related-topic links. Copy this
  shape by hand; a generator would trip `audit_content_filler.py`.
- **`scripts/check_grammar_pedagogy.py --report`** is the worklist. Current: 0 pages without a
  meaning signal, 1,471 without a `gv-formula`, 0 without an internal lesson link, 0 with the CCQ
  first, 791 of 2,099 with an explicit vocabulary theme, 10 duplicate title groups.
- **Same-level duplicate state:** 3 intentional series (`francais-monde-1/2`, `genre-des-noms-1/2`,
  `verbes-irreguliers-1/2/3`) and 7 French complementary pairs. The Russian/Portuguese stubs were
  consolidated and redirected; the French pages carry different tables and are cross-linked with
  `Voir aussi`. Do not redirect a French page without a content merge.
- **German A1 theme pass:** 25 manual pages now carry `Wörter zum Thema` (Alltag, Familie, Stadt,
  Termine…); German coverage is 31 of 31 lesson pages. The three reference-layout pages
  (`de-haben`, `de-sein`, `de-verben`) now carry a theme; the `de.html` hub is not a lesson.
- **Spanish A1/A2 theme pass:** 35 manual pages now carry `Palabras del tema` (rutina, ciudad,
  viajes, planes…); Spanish coverage is 35 of 35 lesson pages. The four reference-layout pages
  (`es-articulos`, `es-estar`, `es-presente-reg`, `es-pronombres`) now carry a theme; the
  `es.html` hub is not a lesson.
- **Portuguese A1/A2 theme pass:** 32 manual pages now carry `Palavras do tema` (rotina, cidade,
  viagens, planos…); Portuguese coverage is 32 of 32 lesson pages. The two reference-layout pages
  (`pt-artigos`, `pt-ser-estar`) now carry a theme; the `pt.html` hub is not a lesson.
- **Italian A1/A2/B1 theme pass:** 106 manual pages now carry `Parole del tema` (descrizioni,
  routine, viaggi, lavoro…); Italian coverage is 106 of 106.
- **Greek A1/A2 theme pass:** 100 manual pages now carry `Λέξεις του θέματος` (σχολείο, οικογένεια,
  καιρός, ταξίδια…); Greek coverage is 100 of 101 (the manual guide page is not a lesson).
- **English A1–C2 theme pass:** 66 manual pages now carry `Vocabulary theme` (routines, work,
  argument, register…); English coverage is 245 of 245.
- **French A1–C2 theme pass: complete.** All 1,096 French grammar pages carry a theme
  (A1 188, A2 203, B1 246, B2 209, C1 129, C2 121); French is the first language with a theme on
  every grammar page.
- **Russian A1–C2 theme pass: complete.** 289 of 289 Russian lesson pages carry
  `Словарная тема для практики`; the 12 redirects and the level hub are not lessons.
- **Regional theme pills:** 154 of 154 regional grammar lesson pages carry a bilingual
  theme pill — Russian for ba/cv/hy/ka/tt, French for br. The label and theme words are
  second-language glosses and still need native review; where the h1 has no English gloss the
  theme falls back to “daily life”. Do not treat the pill text as vetted native copy.
- **Theme pass complete across all 14 languages:** 2,080 of 2,105 grammar pages name a theme; the
  25 without one are 5 language hubs, the Greek guide, 12 English chapter overviews/study guide
  and 7 redirects — none is a lesson.
- **Grammar vs vocabulary/communication boundary (2026-12-03):** the grammar tree is
  self-contained — 20,880 internal links point to grammar, 38 to vocabulary (19 Breton pages with
  the intentional `Levr Gerioù` companion link), and no grammar topic is linked only from a
  vocabulary/communication hub. A corrected link-graph check (unit and part pages count as hubs)
  found 127 orphan vocabulary/communication topics, not 738; a "More topics at this level" section
  on nine level indexes links all of them, so the orphan count is 0. Nineteen grammar pages that
  taught a vocabulary/communication theme were physically moved into the matching manual (old URLs
  redirect; a new `it/communication/a2` level was created). Russian `dni-nedeli-i-mesyatsy` stays
  in grammar with a cross-link because the vocabulary page already owns the slug.
- **The COSYplatform lesson link is still the blocker.** The app resolves lessons through Supabase
  IDs and the curriculum JSON lives in the platform repo; `cosyplatform.com` is parked. The safe
  link today is the internal related-topic block, not a new CTA.
