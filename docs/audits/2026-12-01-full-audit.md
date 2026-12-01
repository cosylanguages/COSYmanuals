# COSYmanuals — Full Repository and Website Audit

**Date:** 1 December 2026  
**Scope:** the public `cosylanguages/COSYmanuals` repository at `c655091` and its GitHub Pages site (`https://cosylanguages.github.io/COSYmanuals/`).  
**Audit type:** static, read-only analysis of the repository plus targeted HTTP checks of external links.  
**Prepared by:** OpenHands, on behalf of the COSYlanguages team.

---

## 0. Executive summary

COSYmanuals is already a remarkable thing: **4,763 HTML files**, **3,012 topic pages (2,998 real lessons)**, **14 languages**, a complete French library, a complete Greek grammar library, an English reference library, print PDFs, and a working catalog. It is open, requires no login, carries no analytics, and the strongest pages are genuinely well made: examples first, rule second, comprehension checks, common mistakes, pronunciation, objectives, and a closing question. That shape is the product. It should be protected.

The audit also found a set of problems that undermine the trust and usefulness of that work. The most serious are not cosmetic:

1. **35 pages carry a wrong or missing `lang` attribute, 33 of them learner-facing track manuals.** Tatar, Bashkir, Armenian and Georgian `general/` pages mix target-language headings with Russian or English lesson bodies. Another **50 pages leak English template text**. This is the single most damaging content defect in the repository.
2. **Quiz answer keys are predictable and many quizzes are too short.** Of 2,974 quiz panels on non-print pages, **2,397 put the first question’s correct answer at index 0**, **1,537 put every answer at index 0**, and **1,086 have fewer than three questions**. A learner can pass without reading.
3. **508 pages link to dead product routes.** `practice/`, `rosetta-wall/` and `hybrid/` return 404 both locally and on the live COSYlanguages site. That is one page in ten, and it includes many of the most prominent calls to action.
4. **4,208 pages execute JavaScript from another repository.** `ecosystem-strip.js` and its CSS are loaded from `cosylanguages.github.io/COSYlanguages` on almost every manual page, without SRI. A bad deploy in the other repository executes on every manual.
5. **A known critical Supabase security review is still open.** The repository documents broad `anon` table grants and two `SECURITY DEFINER` note functions that lack caller checks. A later product decision says possession of the room key is the intended bearer invitation, so the review and the decision must be reconciled before remediation. Whether production has been remediated must be verified, not assumed.
6. **The catalog was 557 pages behind the filesystem.** It has been regenerated during this audit, but CI does not guard catalog freshness.
7. **The front door is too thin.** The homepage is 158 words and links to only six internal destinations, four of them pronunciation bootcamps. Language home pages are 15–17 words. 3,822 pages have an empty navigation container.
8. **169 of 2,138 profile-scored grammar pages still fail the page contract.** Breton fails 22 of 22; German 24 of 32; Russian 39 of 301; Spanish and Portuguese 15 each.
9. **The site is hard to discover and hard to cite.** There is no `sitemap.xml`, no `robots.txt`, no favicon, 2,591 pages without a meta description, 1,413 pages with no brand in the title, and only 26 canonical links.
10. **The project has no licence, no privacy notice, and no accessibility statement**, despite being public, commercial in intent, aimed partly at teenagers, and loading assets from other origins.

The good news is that most of this is repairable in a focused month. The library does not need to be rebuilt. It needs to be **quarantined, linked, labelled, and finished**.

### Scorecard

| Dimension | Score | One-line judgement |
|---|---:|---|
| D1 Structure and inventory | 5/10 | Broad and coherent, but shallow hubs, dead product branches, and unfinished surfaces. |
| D2 Content quality | 5/10 | Excellent where complete; wrong-language pages and predictable quizzes are trust-breakers. |
| D3 Code health | 4/10 | Duplicated assets, cross-repo runtime dependency, red local tests, dead generators. |
| D4 Link, catalog, orphan and duplicate integrity | 4/10 | 254 broken local references, 508 pages with dead CTAs, catalog drift, orphans. |
| D5 Security, privacy and access | 3/10 | Open review items, public “private” portals, external script execution, missing policies. |

### If you do only five things this month

1. **Quarantine and repair the 33 learner-facing language-mismatch pages and the 50 English-leak pages**, and add a visible “content under review” state until each is rewritten.
2. **Fix the 508 pages that link to the retired `practice` / `rosetta-wall` / `hybrid` routes**, and the 254 broken local references.
3. **Rebalance every quiz key** and add a test that fails when one position exceeds 40% of correct answers.
4. **Verify the Supabase grants and note RPCs in production**, then remove the public anon-key/auth code from pages that do not need it.
5. **Rebuild the homepage and the 14 language home pages** around a clear journey: choose a language, choose a level, start a lesson, print a booklet, find a club.

---

## 1. Method and evidence

The audit used the repository as the source of truth and checked the live site only where a static check could not answer the question.

Commands and checks used:

```bash
python3 scripts/build_catalog.py
python3 scripts/audit_renderer.py --gaps
node scripts/check-internal-links.mjs manuals
node --test
python3 scripts/check_accent_contrast.py
python3 scripts/check_css_links.py
```

Additional static analysis was done with Python for:

- HTML file counts and catalog row counts;
- `lang` attributes, titles, meta descriptions, canonical links, Open Graph, JSON-LD, favicons;
- duplicate `id` attributes;
- empty navigation containers;
- internal and external link inventories;
- quiz panel shapes and answer-key distributions;
- page sizes, duplicate assets, and repository sizes.

Live HTTP checks were made against:

- `https://cosylanguages.github.io/COSYlanguages/practice/index.html` → **404**
- `https://cosylanguages.github.io/COSYlanguages/rosetta-wall/index.html` → **404**
- `https://cosylanguages.github.io/COSYlanguages/hybrid/index.html` → **404**
- `https://cosyplatform.com/courses/...` sample links → **404**
- `https://cosylanguages.github.io/COSYlanguages/index.html` → **200**

### What this audit did not do

- It did not log into Supabase or inspect production grants. The security findings below are therefore a **verification request**, not a claim that production is currently exploitable.
- It did not run a native-speaker review of 2,998 real lessons. Content-quality judgements are structural and sampled.
- It did not run Lighthouse, a full axe crawl, or a screen-reader pass. Accessibility findings are based on markup, CSS, and the existing browser-smoke test.
- It did not rewrite pages. It did regenerate the catalog so the inventory numbers are current.

### A note on the catalog

`catalog/pages.json` was **557 pages behind** the filesystem when the audit began: 4,166 catalogued pages against 4,723 filesystem pages. `python3 scripts/build_catalog.py` was run and the three generated files (`catalog/pages.json`, `catalog/summary.json`, `catalog/COVERAGE.md`) are modified in the working tree. They are not committed. Review and commit them, or revert them, before the next content batch.

---

## 2. D1 — Structure and inventory

### 2.1 What exists

| Measure | Count |
|---|---:|
| HTML files under `manuals/` | 4,763 |
| Catalogued pages after regeneration | 4,723 |
| Real content pages | 4,697 |
| Redirect pages | 26 |
| Topic pages | 3,012 (2,998 real + 14 redirect) |
| Curriculum units | 1,080 |
| Hub pages | 304 |
| Track manuals (`general`, `exam`, `professional`, `spoken`, `travelling`, `relocation`) | 285 |
| Print pages | 28 |
| Teacher-access pages | 14 |
| Languages | 14 |
| Top-level modules | grammar, vocabulary, communication, exam, general, plus track folders |

The 40-file gap between “HTML files” and “catalog rows” is exactly the `_out_of_scope/` trees under Greek and Italian: `manuals/el/general/_out_of_scope/` and `manuals/it/general/_out_of_scope/`, five levels (A2–C2) × four pages × two languages. The catalog walker skips any directory beginning with `_`, so these pages are neither catalogued nor counted, yet they deploy to Pages and are publicly reachable by direct URL. The catalog is the better inventory for navigation; the raw HTML count is the better measure of deploy size.

### 2.2 Language coverage

| Language | Levels | Grammar topics | Vocabulary topics | Communication topics | Total topics | Total pages |
|---|---|---|---:|---:|---:|---:|---:|
| English (`en`) | A1–C2 | 269 | 185 | 114 | 568 | 1,118 |
| French (`fr`) | A1–C2 | 1,102 | 106 | 60 | 1,268 | 1,577 |
| Russian (`ru`) | A1–C2 | 301 | 67 | 62 | 430 | 719 |
| Italian (`it`) | A1–B1 | 106 | 29 | 17 | 152 | 294 |
| Greek (`el`) | A1–A2 | 101 | 27 | 17 | 145 | 247 |
| Spanish (`es`) | A1–A2 | 37 | 29 | 0 | 66 | 114 |
| Portuguese (`pt`) | A1–A2 | 35 | 29 | 0 | 64 | 112 |
| German (`de`) | A1–A2 | 32 | 30 | 0 | 62 | 109 |
| Tatar (`tt`) | A1–A2 | 26 | 27 | 0 | 53 | 85 |
| Breton (`br`) | A1–A2 | 22 | 23 | 0 | 45 | 79 |
| Armenian (`hy`) | A1–A2 | 27 | 13 | 0 | 40 | 69 |
| Bashkir (`ba`) | A1–A2 | 26 | 13 | 0 | 39 | 68 |
| Georgian (`ka`) | A1–A2 | 26 | 13 | 0 | 39 | 68 |
| Chuvash (`cv`) | A1–A2 | 28 | 13 | 0 | 41 | 62 |

Topic totals include 14 redirect stubs; the other 2,998 topic pages are real lessons. “Total pages” includes every catalogued page kind for the language.

Three languages — English, French and Russian — account for **3,414 of 4,763 pages (71.7%)**. That concentration is not inherently wrong: those are the languages with the deepest curricula. But it changes the story the site tells. A visitor sees “14 languages” and reasonably expects comparable depth. The site needs to say, plainly, which languages are **full libraries**, which are **A1–A2 introductions**, and which are **experimental or community-maintained**.

The “Levels” column is the level at which a language has real topics. Nine languages also carry **64 empty upper-level shells** (B1/B2/C1 hubs and track manuals with no topics behind them): German, Spanish and Portuguese 12 each, Breton 8, and Bashkir, Greek, Armenian, Georgian and Tatar 4 each. They are reachable, they look like courses, and they contain no lessons. Hide them until the level has content, or label them “planned”.

**Communication is the thinnest track.** It exists only for English (114 topics), French (60), Russian (62), Greek (17) and Italian (17): **270 topics across five languages**. Nine languages have no communication lessons at all. For a project whose public promise is speaking and community, that is a significant gap.

**Exam and specialist tracks are similarly uneven.** `exam/` exists for English, French and Greek. `professional/`, `spoken/`, `travelling/` and `relocation/` are concentrated in English, French and Russian. A learner in Spanish or German sees a grammar-and-vocabulary library, not the full product.

### 2.3 The front door

The homepage is the weakest page in the library relative to its importance.

- **158 words.**
- **Six internal destinations:** Library, Founder Portal, a pronunciation-bootcamp index, and three language bootcamp pages.
- No link to `manuals/index.html`.
- No language grid.
- No “start here” or placement path.
- No speaking clubs, magazine, teacher resources, or community.
- The Founder Portal is one of the six internal links.

The Library page is much better: 1,226 words and a generated catalog with search and filters. It is effectively the real homepage. That is a UX accident, not a design decision. The homepage should either become the Library or hand over to it with a clear, warm explanation of what COSYmanuals is.

Language home pages are barely pages:

| Page | Words | Links |
|---|---:|---:|
| `manuals/index.html` | 187 | 19 |
| `manuals/fr/index.html` | 17 | 13 |
| `manuals/ru/index.html` | 15 | 12 |

A French learner arriving at `manuals/fr/` sees “French manuals · Grammar · Vocabulaire · Communication · Examens DELF/DALF · Level hub: A0–A1 · Level hub: A2” and nothing else. There is no explanation of the level system, no “start here”, no count of lessons, no path to B1–C2, and no human voice. The rich level hubs exist — `manuals/fr/grammar/b1/index.html` is 8,485 words and 261 links — but the language page does not surface them properly.

### 2.4 Navigation and wayfinding

- **3,822 pages contain a `cosy-nav` container.**
- **All 3,822 `cosy-nav` containers are statically empty** (`<nav id="cosy-nav" aria-label="Navigation principale"></nav>`). The global navigation is injected at runtime by the external strip, so the HTML itself provides no wayfinding.
- Many topic pages have no breadcrumb, no previous/next lesson, and no “back to level” link.
- The only global navigation is injected by the external `ecosystem-strip.js`.
- The Library has search and filters; individual lessons do not.

This is the difference between a collection of files and a course. A learner who lands on a topic from a search engine has no obvious way to see the level, the previous lesson, the next lesson, or the track it belongs to.

### 2.5 Product surfaces

The repository contains several product surfaces that are either unfinished or invisible:

| Surface | State | Problem |
|---|---|---|
| `marathons/` | 7 directories, 3.5 MB | No marathon hub. Pronunciation bootcamp exists in four variants (`pronunciation-bootcamp`, `-en`, `-ru`, `-el`) with different engines. `vocabulary-marathon-500-words/` contains **one file**. |
| `teacher-guides/` | 322-word index, one lesson-plan template, four `.gitkeep` directories | Promises teacher resources that do not exist. |
| `student-workbooks/` | JSON data for eight languages at A1, no HTML | No learner-facing workbook. `workbook_data.js` is explicitly marked deprecated. |
| `curriculums/` | 144 files, 5.4 MB | Source data for general pages; overlaps with COSYplatform. |
| `speaking clubs` | Not present | Mentioned in README as COSYevents-only; not linked from the site. |
| `COSYmagazine` | Not present | No cross-link or shared navigation. |

The repository is therefore **manuals plus several half-built satellites**. That is normal for a young project, but the public site should not present the satellites as finished products.

### 2.6 Repository topology and weight

| Path | Size | Notes |
|---|---:|---|
| `manuals/` | 134 MB | The product. Includes the 19 MB French print PDF. |
| `.git/` | 49 MB | Full history, including large PDFs. |
| `curriculums/` | 5.4 MB | Source JSON and some HTML. |
| `scripts/` | 5.8 MB | **222 files**, including one-off rewrite scripts and committed `__pycache__`. |
| `marathons/` | 3.5 MB | Seven products, one empty. |
| `tools/` | 3.0 MB | **52 files** of legacy generators. |
| `data/` | 2.2 MB | Grammar reference pages, workbook JSON, unused course JSON. |
| `templates/` | 88 KB | **Unused.** No script references it. |
| `shared/templates/` | 32 KB | **Also unused.** |
| Repository total | 206 MB | Large for a static site. |

### 2.7 D1 findings

| # | Severity | Finding | Evidence |
|---|---|---|---|
| D1-1 | High | Homepage is too thin to function as a front door. | 158 words, six internal destinations, no language grid. |
| D1-2 | High | Language home pages are 15–17 words and hide the rich level hubs. | `manuals/fr/index.html`, `manuals/ru/index.html`. |
| D1-3 | High | 3,822 empty navigation containers. | `<nav id="cosy-nav"></nav>` count. |
| D1-4 | Medium | 14 languages are presented as equal, but depth ranges from 62 to 1,577 pages. | Coverage table. |
| D1-5 | Medium | Communication track exists in only five languages. | 270 topics. |
| D1-6 | Medium | Marathons, teacher guides and workbooks are unfinished or invisible. | Empty directories, one-file marathon, no workbook HTML. |
| D1-7 | Medium | 222 scripts and 52 legacy tools are unclassified. | `scripts/`, `tools/`. |
| D1-8 | Low | Two unused template directories. | No references to `templates/` or `shared/templates/`. |
| D1-9 | Low | 40 `_out_of_scope` pages deploy but are absent from the catalog and coverage. | Greek and Italian `_out_of_scope/` trees; 4,763 raw files vs 4,723 rows. |
| D1-10 | Medium | 64 empty upper-level shells (B1/B2/C1) for nine languages. | German, Spanish, Portuguese 12 each; Breton 8; four each for ba/el/hy/ka/tt. |

---

## 3. D2 — Content quality

### 3.1 The page shape is the strongest asset

Where a page is complete, the shape is consistent and pedagogically sound:

1. examples in the target language;
2. the rule;
3. two comprehension checks (CCQ);
4. a formation table;
5. a register note;
6. “why it matters”;
7. a native-usage note;
8. a memory trick;
9. pronunciation;
10. three inflected forms;
11. two frequent mistakes;
12. two internal links;
13. three objectives;
14. one final question.

The French library is the reference: **1,101 of 1,102 grammar pages meet the full profile**. Greek is also clean: **101 of 101**. English is structurally strong: **246 of 269**, with the 23 exceptions being redirect stubs and chapter-overview pages that are not lessons. This is not a project that needs a content philosophy. It has one. It needs enforcement.

### 3.2 Wrong-language and mixed-language pages: the most serious content defect

The catalog’s `lang_ok` check flags **35 pages** with a missing or incorrect `lang` attribute:

| Language | Pages | Pages affected |
|---|---:|---|
| Tatar (`tt`) | 9 | `general/a1/*`, `general/b2/*`, `tt/index.html` |
| Bashkir (`ba`) | 8 | `general/a1/*`, `general/b2/*` |
| Armenian (`hy`) | 8 | `general/a1/*`, `general/c1/*` |
| Georgian (`ka`) | 8 | `general/a1/*`, `general/c1/*` |
| No language | 2 | `manuals/index.html`, `manuals/founder-portal.html` |

All 33 language-specific pages are **learner-facing track manuals and hubs**, not topic lessons. They are not malformed metadata on an otherwise correct page; sampling shows that the body is mixed or wrong:

- `manuals/ba/general/a1/grammar.html` declares `lang="en"` and mixes Bashkir unit headings with Russian curriculum codes (`RU-001`), Russian grammar explanations, and Russian “I can” statements.
- `manuals/tt/general/a1/grammar.html` does the same with Tatar headings and Russian lesson content.
- `manuals/hy/general/a1/grammar.html` and `manuals/ka/general/a1/grammar.html` declare `lang="en"` and then teach the **English** alphabet, “Hello & Welcome”, and “Verb to be” under an Armenian or Georgian unit title.
- The affected hubs (`general/a1/index.html`, `general/b2/index.html`, `general/c1/index.html`) repeat the pattern.

This is worse than a typo. A learner who trusts the label and cannot yet read the language will believe they are studying Armenian while reading English, or Bashkir while reading Russian. For a project built on trust and human warmth, this is the defect that can end the relationship. **Quarantine first, rewrite second.** Add a visible banner and `noindex` to every affected page until a native speaker signs it off.

Two related findings should not be conflated with this one:

- **Chuvash is not flagged by `lang_ok`**, but three Chuvash pages contain English template leaks (see 3.3).
- **Fifty pages carry English template text** even where the `lang` attribute is correct. The leak detector is separate from the language-attribute check.

### 3.3 English template leakage

Fifty pages still carry English template text:

| Language | Pages with English leaks |
|---|---:|
| Tatar | 14 |
| Bashkir | 11 |
| Armenian | 11 |
| Georgian | 11 |
| Chuvash | 3 |

Typical leaks are “Hello & Welcome”, “Verb to be”, “The English Alphabet”, and generic English instructions. These are not translations with an English gloss; they are the English source left in place. They overlap heavily with the wrong-language pages above, but not completely: a page can have the right `lang` attribute and still contain English template copy.

### 3.4 Profile completeness: 169 of 2,138 grammar pages fail

`python3 scripts/audit_renderer.py --gaps` gives the authoritative backlog:

| Language | Scored | Meets | Fails | Main gaps |
|---|---:|---:|---:|---|
| Breton (`br`) | 22 | 0 | **22** | `observe` 22, `rule` 20, `quiz` below 19 |
| German (`de`) | 32 | 8 | **24** | `ccq` 16, `connects` 16, `quiz` below 15, `checklist` 11 |
| English (`en`) | 269 | 246 | **23** | non-lesson overview/redirect pages; all sections missing |
| Russian (`ru`) | 301 | 262 | **39** | `observe` 36, `think-like` 27, `quiz` below 18, `ccq` 18, `mistakes` 18 |
| Spanish (`es`) | 37 | 22 | **15** | `ccq` 12, `connects` 12, `quiz` below 10, `mistakes` 6 |
| Portuguese (`pt`) | 35 | 20 | **15** | `ccq` 14, `connects` 14, `quiz` below 11, `mistakes` 7 |
| Italian (`it`) | 106 | 100 | **6** | `observe` 6, `think-like` 6 |
| Georgian (`ka`) | 26 | 20 | **6** | `checklist` 4 below, `mistakes` 2, `observe` 2 |
| Bashkir (`ba`) | 26 | 21 | **5** | `checklist` 3 below, `checklist` 2 missing, `mistakes` 2 |
| Armenian (`hy`) | 27 | 22 | **5** | same pattern as Bashkir |
| Chuvash (`cv`) | 28 | 24 | **4** | `checklist` 2 below, `mistakes` 2, `observe` 2 |
| Tatar (`tt`) | 26 | 22 | **4** | same pattern as Chuvash |
| French (`fr`) | 1,102 | 1,101 | **1** | `ccq` 1, `connects` 1 |
| Greek (`el`) | 101 | 101 | 0 | — |

**Total: 169 failures out of 2,138 scored pages (7.9%).**

Three important qualifications:

- **The 23 English “failures” are not lessons.** They are eleven redirect stubs, eleven chapter-overview pages and the A1 hub. They should be excluded from the lesson contract, not rewritten as lessons.
- **Breton is not a backlog; it is an unfinished library.** Every one of its 22 grammar pages fails, and 20 lack a rule table. This is the highest-priority language gap by percentage.
- **German is the largest genuine gap by proportion.** 24 of 32 pages fail, mostly because CCQ panels, connect boxes and quiz panels were never added. German is a major European language and a likely learner entry point; leaving three quarters of its grammar library below profile is costly.

The audit does not score vocabulary or communication pages. That means the **874 vocabulary and communication topics are outside the quality gate** (604 vocabulary, 270 communication). They may be excellent; they are not measured. Add a lighter vocabulary/communication profile and measure them.

### 3.5 Quizzes: 2,974 panels, 2,397 with the first answer first

The quiz system is the clearest example of a content defect that is cheap to fix and expensive to ignore.

- **2,974 quiz panels** carry `data-quiz` on non-print pages. Print compilations repeat another 2,091 panels.
- **2,397 panels (80.6%) put the first question’s correct answer at index 0.**
- **1,537 panels (51.7%) put every answer at index 0.**
- Across 7,864 questions, the correct index is 0 for **5,487 (69.8%)**, 1 for **1,665 (21.2%)**, and 2 for **712 (9.1%)**.
- **679 panels (22.8%) have only one question and 407 (13.7%) only two**, so **1,086 panels (36.5%) are below the three-question minimum** in the full profile.
- **74 panels** still use legacy per-option `data-correct` markup instead of `data-quiz`; they are invisible to automated key-balance checks.
- **42 French A1 vocabulary pages** use `<section class="quiz-panel">` rather than `<div class="quiz-panel">`; any scanner that assumes `div` silently misses them.
- No panel has a malformed or out-of-range `correct` index. The problem is distribution, not corruption.
- Quiz data is stored in `data-quiz='[...]'` and is entity-escaped; it must be read with `manual-core.parseQuizData`, not raw `JSON.parse`.

The consequence is simple: on four out of five panels, the first question can be answered by clicking option A. On half, every question can. This is not a theoretical risk; it is the default path through most of the library.

The fix is mechanical:

1. Parse each panel’s options and correct index.
2. Deterministically shuffle options with a seed derived from the page slug and question index.
3. Rewrite the option order and the `correct` index together.
4. Add a CI test that computes the distribution of correct positions across all panels and fails if any position exceeds 40%.
5. Add a test that every panel has at least one incorrect option and exactly one correct answer.

Do not hand-edit 2,974 panels. Write the transformer once, run it, and test the output.

### 3.6 Assessment quality beyond the key

Even with balanced keys, the assessment is thin:

- **1,086 panels (36.5%) have fewer than three questions**: 679 have one and 407 have two. The remaining 1,888 mostly have three or four.
- Most panels have **no explanation of why an answer is wrong**. A learner who guesses correctly learns nothing; a learner who guesses wrong gets a red mark and no repair.
- CCQ panels and quiz panels both use `data-quiz`, which makes accidental first-match edits dangerous. Any batch edit must be scoped to the quiz panel substring.
- There is no item bank, no difficulty rating, no discrimination statistic, and no review date.

A modest upgrade would be:

- three questions per panel;
- one “why” line per distractor, shown after answering;
- a “show me the rule” link back to the formation table;
- a per-page “last reviewed” date and reviewer initials.

### 3.7 Objectives and boilerplate

- **40 pages** use the generic objective “communicate confidently in everyday situations” instead of a topic-specific can-do statement.
- **110 Markdown files under `manuals/`** expose raw `hw:` prefixes.
- **164 Markdown files under `manuals/`** contain raw `Notes:` labels.
- **17 pages** render a grammar focus list as one `<li>` per character (e.g. “V”, “o”, “i”, “x”), because a string was iterated instead of split.
- **0 pages** contain the old `Voici un exemple clair` boilerplate. The detector is clean. That is a real achievement and should be celebrated in the contributor docs.

These are small fixes, but they are the kind of small fix that makes a library feel cared for. A learner notices a list of single letters immediately.

### 3.8 Track manuals and Markdown drift

The `general`, `exam`, `professional`, `spoken`, `travelling` and `relocation` pages are **track manuals**, not topic lessons. They summarise a track and link to units. They are useful, but they are counted in the same catalog as lessons and are not held to the lesson contract.

There is also a representation drift:

- `manuals/fr/general/c1/grammar.md` is an auto-derived stub that says “Do not hand-edit”.
- The corresponding HTML is rich and interactive.

Two representations of the same content will diverge. Either generate the Markdown from the HTML as a build artifact and never commit it, or treat the Markdown as the source and generate the HTML. Do not keep both as hand-maintained peers.

### 3.9 The monolingual philosophy

The pages are genuinely monolingual: explanations, examples, instructions and feedback are in the target language. That is rare and valuable. It is also hard at A1. The current pages mostly handle it well by using short sentences, cognates, and visual structure. The weak points are:

- **No audio.** A monolingual page without audio asks a beginner to infer pronunciation from spelling. This is the largest pedagogical gap in the library.
- **No images.** Zero images or illustrations under `manuals/`. A picture is often the cleanest monolingual gloss.
- **No glossing strategy.** There is no consistent “unknown word” support: no hover gloss, no side note, no simplified paraphrase.
- **No teacher script.** A teacher using the page has no suggested board plan, timing, or elicitation questions.

The philosophy is right. It needs **audio, images, and teacher support** to be usable by a real beginner, not just by a motivated autodidact.

### 3.10 D2 findings

| # | Severity | Finding | Evidence |
|---|---|---|---|
| D2-1 | **Critical** | 35 pages have a wrong/missing `lang`; 33 are learner-facing track pages mixing target-language headings with Russian or English bodies. 50 pages leak English template text. | `lang_ok` 35; leak scan 50. |
| D2-2 | **High** | 2,397 quiz panels put the first answer first; 1,537 put every answer first; 1,086 have fewer than three questions. | Quiz scan. |
| D2-3 | **High** | 169 of 2,138 grammar pages fail the profile. | `audit_renderer.py --gaps`. |
| D2-4 | **High** | Breton has 0 of 22 grammar pages meeting the profile. | Gap report. |
| D2-5 | **High** | 50 pages carry English template text. | Leak scan. |
| D2-6 | Medium | 40 generic objectives, 110 Markdown files with raw `hw:`, 164 Markdown files with raw `Notes:`, 17 character-split lists. | Static scans. |
| D2-7 | Medium | Vocabulary and communication pages are unscored. | Audit scope. |
| D2-8 | Medium | Markdown and HTML are both hand-maintained in places. | `manuals/fr/general/c1/grammar.md`. |
| D2-9 | Medium | No audio and no images anywhere in `manuals/`. | File scan. |
| D2-10 | Low | Track manuals are counted as lessons but are not lessons. | Catalog `kind`. |
| D2-11 | Low | 42 French A1 vocabulary quiz panels use `<section>` instead of `<div>`, escaping div-only scanners. | Tag scan. |

---

## 4. D3 — Code health

### 4.1 Duplication is the defining engineering problem

The library carries **101 copies of `app.js`, of which only 44 are unique**, and **102 copies of `style.css`, of which only 46 are unique**. In practice that means two and a half copies of every script and style file, with small local edits that are invisible until something breaks.

The consequences:

- A bug fix must be applied 44–46 times, or it is applied inconsistently.
- A new accessibility or quiz behaviour cannot be rolled out with confidence.
- The same page can behave differently depending on which copy it loaded.
- Diffs are noisy because generated or copied assets change in every batch.

There are also **two page renderers**:

- the Python `fr_topic_build` / `lang_topic_build` batch scripts that wrote most pages;
- `shared/studio/manual-core.js`, the studio preview renderer.

They can drift. The repository already documents this as a tracked decision. Until they are consolidated, every content change is a chance for the preview and the published page to disagree.

### 4.2 The library depends on another repository at runtime

This is the finding with the widest blast radius:

- **4,206 pages** load CSS from `https://cosylanguages.github.io/COSYlanguages/css/...`.
- **4,208 pages** load `https://cosylanguages.github.io/COSYlanguages/js/ecosystem-strip.js`.
- The script tag has **no `integrity`** and no `crossorigin` attribute.
- There are **16,265 link or asset references** to `cosylanguages.github.io` in total, including **433** to `practice/`, **22** to `rosetta-wall/` and **22** to `hybrid/`.

The two sites are in the same organisation, but they deploy separately. A bad commit, a renamed file, or a compromise in `COSYlanguages` executes on almost every COSYmanuals page. A learner cannot read a French grammar lesson if the other repository is down or has changed its DOM contract.

**Recommendation:** vendor the strip CSS and JS into `shared/` with a pinned copy, or load it with Subresource Integrity and a versioned URL. If the strip is intentionally shared, make it a versioned package with a changelog and a contract test. Do not leave an unversioned cross-repo script on 4,208 pages.

### 4.3 Broken local references: 254

`node scripts/check-internal-links.mjs manuals` reports **254 broken local link or asset references**:

| Language | Broken references |
|---|---:|
| English | 154 |
| Spanish | 37 |
| German | 31 |
| Portuguese | 25 |
| Russian | 7 |

Top broken targets:

| Target | References |
|---|---:|
| `../../../../rosetta-wall/index.html` | 34 |
| `../../../../hybrid/index.html` | 34 |
| `../../../../practice/index.html` | 23 |
| `../../../../../js/data/curriculum_data.js` | 17 |
| `images/logos/cosylanguages.png` | 17 |
| `js/data/languages.js` | 12 |
| `js/core/engine.js` | 12 |
| `js/i18n.js` | 12 |
| `js/ui.js` | 12 |

Two distinct problems are mixed together here:

1. **Dead product routes.** `practice`, `rosetta-wall` and `hybrid` do not exist locally and return 404 on the live COSYlanguages site. These are not “legacy links to clean up later”; they are the main calls to action on **508 pages**.
2. **Retired engine files.** Seventeen legacy A1 pages still load `js/core/engine.js`, `js/data/curriculum_data.js`, `js/data/languages.js`, `js/i18n.js` and `js/ui.js`. Those files are gone. The pages render as static text with broken interactivity.

A third, smaller group is asset drift: the logo path is wrong on 17 pages.

### 4.4 HTML validity and page mechanics

- **28 pages contain duplicate `id` attributes**, for **6,074 duplicate occurrences** in total. Almost all of it is in the print compilations, which concatenate every topic and reuse section IDs: `manuals/fr/print/full.html` alone has 4,160 duplicate occurrences (four IDs repeated 1,041 times each), `manuals/ru/print/full.html` 672, `manuals/en/print/full.html` 454, `manuals/el/print/full.html` 300, and `manuals/it/print/full.html` 291. Outside print, ten French A2 grammar pages each duplicate `id="pratique"` once, and ten vocabulary pages reuse entry IDs (worst: Russian C2 `adjectives.html` 65, French C2 `adjectives.html` 49). Duplicate IDs break anchor links and `aria-labelledby`; in print they make internal links ambiguous.
- **3,822 empty `cosy-nav` containers** (2,392 plain `<nav id="cosy-nav"></nav>`, 1,430 with an `aria-label`). Every one is statically empty; the external strip fills them at runtime, so navigation disappears if that script fails.
- **6 pages** open `target="_blank"` links without `rel="noopener"` or `rel="noreferrer"`.
- **17 pages** reference a favicon that does not exist; **4,746 pages** have no favicon at all.
- **2,591 pages** have no meta description.
- **1,413 pages** have a title with neither “COSYmanuals” nor “COSYlanguages”; **3,272** still say “COSYlanguages”; only **78** say “COSYmanuals”.
- **26 pages** have a canonical link; **1 page** has Open Graph metadata; **0 pages** have JSON-LD.
- **0 pages** reference a sitemap or robots file, because neither exists.

The site is therefore invisible to a large part of the discovery layer: search snippets are generic, social previews are missing, and canonicalisation is absent. For a free educational resource, that is a self-inflicted distribution problem.

### 4.5 Tests and dependencies

`node --test` currently fails **two test files**:

- `tests/cms-sanitize.test.mjs`
- `tests/grammar-embed.test.mjs`

Both fail with:

```
Error [ERR_MODULE_NOT_FOUND]: Cannot find package 'playwright'
```

The repository has **no `package.json` and no lockfile**. CI works around this with:

```bash
npm install --no-save playwright@1.64.1 @axe-core/playwright@4.14.0
npx playwright install --with-deps chromium
```

That means:

- a fresh clone cannot run the test suite without an undocumented manual install;
- dependency versions are partly pinned in YAML, not in a manifest;
- transitive dependencies are unpinned;
- `npm install --no-save` mutates `node_modules` without a reproducible lock;
- two tests fail for every contributor who runs the documented command.

Add a `package.json` with `devDependencies` and a lockfile, or make browser tests skip cleanly when Playwright is absent. Do not leave the default test command red.

The Python side is better: `tests/test_audit_profiles.py`, `test_topic_contract.js`, `test_quiz_data.js`, `test_density_profile.js` and `test_labels.js` exist and are run explicitly in CI. The contrast checker passes: `python3 scripts/check_accent_contrast.py` reports **all accents ≥ 4.5:1**. The earlier `#0abbb5` contrast concern is stale; that colour is no longer used.

### 4.6 CI coverage

`.github/workflows/quality.yml` is thoughtful. It checks:

- generated library freshness;
- library links with `--strict`;
- generated topic contract freshness;
- renderer audit against baseline (report-only);
- catalog validation;
- `node --test`;
- renderer contract tests;
- one English lesson link (report-only);
- browser smoke tests for keyboard, responsive layout, axe WCAG 2.1 A/AA, and A4 PDF output;
- a disposable PostgreSQL security proposal and rollback.

The gaps are equally clear:

- **Manual links are not checked strictly.** Only `library` is strict; one English page is report-only.
- **Catalog freshness is not checked.** `build_library.py` is checked, but `build_catalog.py` is not. That is how a 557-page drift happened.
- **The renderer audit is report-only.** 169 failures are allowed to persist.
- **HTML validity is not checked.** Duplicate IDs, malformed attributes, and broken nesting pass.
- **Quiz key distribution is not checked.**
- **Metadata is not checked.** Titles, descriptions, canonical, favicon and sitemap can regress silently.
- **Accessibility is sampled, not crawled.** Browser smoke covers English and French samples, not all page shapes or all 14 languages.
- **Workflow actions are pinned to tags, not commit SHAs.** For a public repo with deploy credentials, pin to SHAs and let Dependabot update them.

### 4.7 Performance and weight

- The French print PDF is **19 MB**; the Italian PDF is 5.1 MB, Russian 4.3 MB, English 3.0 MB.
- `manuals/fr/print/full.html` is **9.6 MB**.
- The repository is **206 MB**, with **49 MB in `.git`**.
- 4,208 pages load an external script; 4,206 load external CSS.
- Google Fonts is referenced in **143 files** (63 HTML, 80 CSS), so many pages make a third-party font request.
- There is no image optimisation problem because there are no images, but there is also no visual support.

Large PDFs are legitimate deliverables. They should not live in the main git history indefinitely. Move generated PDFs to GitHub Releases or Git LFS, keep a small preview, and link the downloadable artifact.

### 4.8 Accessibility: good bones, missing finishing

Positive:

- `.mflip` cards have `tabindex="0"`, `role="button"`, and Enter/Space handlers.
- Print CSS exists and is tested.
- Accent contrast passes WCAG AA.
- Dark-mode tokens exist.
- The browser-smoke test runs axe on sample pages.

Missing:

- **No skip link** on topic pages.
- **No `aria-live` region** for quiz feedback in most pages (one file has one).
- **No theme toggle** outside the Library.
- **No font-size or reading-width controls.**
- **No reduced-motion coverage** beyond one stylesheet.
- **No focus-visible audit** across all page types.
- **Icon-only controls are not consistently labelled.** `aria-label` appears on 4,222 pages, but the icon buttons in quizzes, print controls and language switchers need a focused audit.
- **No accessibility statement.**

### 4.9 D3 findings

| # | Severity | Finding | Evidence |
|---|---|---|---|
| D3-1 | **High** | 4,208 pages execute an unversioned external script; 4,206 load external CSS. | `ecosystem-strip.js`, no SRI. |
| D3-2 | **High** | 254 broken local references, including 147 to retired product routes; 508 pages carry a dead product CTA in local or external form. | Link checker. |
| D3-3 | **High** | 101 `app.js` copies (44 unique) and 102 `style.css` copies (46 unique). | Asset scan. |
| D3-4 | **High** | `node --test` fails out of the box; no `package.json` or lockfile. | Playwright `ERR_MODULE_NOT_FOUND`. |
| D3-5 | Medium | 28 pages with duplicate IDs; 6,074 duplicate occurrences, concentrated in print compilations. | ID scan. |
| D3-6 | Medium | 3,822 empty navigation containers. | `cosy-nav` scan. |
| D3-7 | Medium | 17 legacy pages load a retired engine. | `js/core/engine.js`. |
| D3-8 | Medium | Catalog freshness, HTML validity, metadata and quiz keys are not CI-gated. | Workflow review. |
| D3-9 | Medium | 19 MB PDF and 9.6 MB HTML in git. | File sizes. |
| D3-10 | Low | 12 `target="_blank"` links on 6 pages without `rel`. | Markup scan. |

---

## 5. D4 — Link, catalog, orphan and duplicate integrity

### 5.1 The catalog is the backbone, and it was drifting

`catalog/pages.json` is a `{"columns": [...], "rows": [...]}` table with `lang`, `kind`, `path`, `title`, `level`, `module`, `access`, `wrong_lang` and other columns. It powers the Library, the search and the coverage report.

At audit start it contained **4,166 rows**. The filesystem contained **4,723 pages**. That is a **557-page drift (13.4%)**. The catalog was regenerated; it now has 4,723 rows. But the build is manual:

- no CI step runs `build_catalog.py` and fails on `git diff`;
- no pre-commit hook checks it;
- no test asserts that every HTML file has a row.

A catalog that silently lags is worse than no catalog: search results omit new lessons, the Library undercounts languages, and coverage reports lie. Add a freshness check exactly like the one already used for `library` and `topic-contract.js`.

### 5.2 Broken links: local and external

| Type | Count | Notes |
|---|---:|---|
| Broken local link or asset references | **254** | `check-internal-links.mjs manuals` |
| Pages with at least one dead product CTA | **508** | `practice`, `rosetta-wall`, `hybrid` |
| Dead `practice/` references | **433** | External `cosylanguages.github.io` links |
| Dead `rosetta-wall/` references | **22** | External |
| Dead `hybrid/` references | **22** | External |
| Broken local product-route references | **147** | 94 base-route refs plus 53 query-string variants |
| Dead `cosyplatform.com/courses/...` sample links | **5/5 sampled** | All 404 |
| Broken logo references | **17** | `images/logos/cosylanguages.png` |
| Pages loading a retired engine | **17** | `js/core/engine.js` |

The 508-page number is the one to act on. One page in ten offers a “practice” or “explore” call to action that leads nowhere, and those pages are often the most prominent. A learner who clicks it concludes the site is abandoned.

### 5.3 Orphans

- **36 HTML pages** under `data/grammar/reference/` form an orphan cluster: **no page outside that directory links to any of them**. The cluster’s own `en/en.html` links 32 of the 36; the other 4 have no inbound link even there. Reachable only by direct URL, they are effectively invisible. Either wire the index into the grammar embed and the catalog, or delete the tree.
- `library/index.html` is reachable from the homepage but is not part of the manual catalog; it is a standalone hub. That is fine, but it should be catalogued as a hub so search and coverage include it.
- `manuals/founder-portal.html` is linked from the homepage but is not a lesson and should not be public navigation.
- The 26 redirect pages are catalogued as regular topics, hubs and units (14 topics, 11 hubs, 1 unit). The catalog records `status: redirect`, but there is no distinct `kind`, so redirects still inflate topic counts and would enter a sitemap unless filtered.

### 5.4 Duplicates

**Content duplication is low, and there is no cross-language copying.** A scan of 6,969 paragraphs on the 2,998 real topic pages found **0 paragraphs shared across languages**. That is the good result: the libraries are genuinely localized, not machine-copied. Same-language repeats do occur: 12 groups of identical paragraphs of 120+ characters, mostly English pronunciation boilerplate reused across related grammar pages and a French communication level-introduction sentence reused on 10 pages per level. These are template reuse, not duplicate lessons.

**Asset duplication is high.** 101 `app.js` copies (44 unique) and 102 `style.css` copies (46 unique). The four pronunciation bootcamps also duplicate a page engine. The two template directories are unused duplicates.

**Curriculum duplication with COSYplatform** is documented as exact duplicate JSON. That is a single-source problem, not a manual problem. Decide which repository owns the JSON and make the other consume it.

### 5.5 Redirects and canonicalisation

- 26 redirect pages exist and are recorded as `status: redirect`, but they are still counted as topics, hubs and units.
- Only 26 pages have `<link rel="canonical">`.
- There is no `sitemap.xml`, so search engines must discover 4,723 pages by crawling.
- There is no `robots.txt`, so there is no crawl policy, no sitemap declaration, and no way to exclude the founder portal or redirect stubs.
- 1,413 pages have no brand in the title, which weakens every search result.

### 5.6 D4 findings

| # | Severity | Finding | Evidence |
|---|---|---|---|
| D4-1 | **Critical** | 508 pages link to dead product routes. | `practice`, `rosetta-wall`, `hybrid` 404. |
| D4-2 | **High** | 254 broken local references. | Link checker. |
| D4-3 | **High** | Catalog was 557 pages stale; no freshness gate. | 4,166 vs 4,723. |
| D4-4 | **High** | No sitemap, robots, canonical coverage or favicon. | 26 canonical, 0 sitemap, 0 robots. |
| D4-5 | Medium | 36 grammar-reference pages form an orphan cluster with no inbound link from outside it. | Inbound scan. |
| D4-6 | Medium | 26 redirects are counted among topics, hubs and units. | `status: redirect`, no `kind: redirect`. |
| D4-7 | Medium | 101/102 asset copies; 4 pronunciation engines; 2 unused template dirs. | Asset scan. |
| D4-8 | Low | 0 cross-language duplicate paragraphs; 12 same-language template-reuse groups. | Paragraph scan. |
| D4-9 | Low | 40 `_out_of_scope` pages deploy but are skipped by the catalog walker and coverage counts. | Greek and Italian `_out_of_scope/` trees. |

---

## 6. D5 — Security, privacy and access

### 6.1 The access model is genuinely open, and that is a strength

- 4,499 catalog rows have no access flag.
- 153 rows are marked `paid-intended`.
- 71 rows are marked `free-intended`.
- No page requires a login.
- No locked stubs were found; all manual text is in git.

The README is right: **the manuals are open to everyone for now**. That is a good default for a community language project. The problem is that the site still contains artefacts from an earlier paywall model, and they contradict the open model.

### 6.2 The known Supabase findings must be verified, not assumed

`SECURITY_REVIEW.md` documents a live audit from 22 October 2026. It is unusually candid and should be read in full. The headline findings:

- **Critical:** `public.manual_content`, `public.lesson_content` and `public.student_lesson_content` grant `anon` SELECT, TRUNCATE, REFERENCES, TRIGGER and MAINTAIN. RLS does not protect against table-level TRUNCATE.
- **Critical:** default privileges for tables created by `postgres` grant broad rights to `anon`, `authenticated` and `service_role`.
- **High:** `join_lesson_note(room_key, lesson_id)` and `save_lesson_note(note_id, content, base_version)` are `SECURITY DEFINER` functions that do not check `auth.uid()` or participant membership inside the function. They are executable by `authenticated`. The review later records a product decision that a valid room key **is** the bearer invitation and that a separate roster check should not be added, so the finding and the decision conflict and must be resolved explicitly.
- **High:** three `SECURITY DEFINER` functions are callable by `anon`: `is_founder()`, `is_lesson_author()` and `redeem_session_access_link(text, text)`.
- **Medium:** RLS enabled with no policies on `public.session_access_links`.
- **Performance:** 16 unindexed foreign keys and 19 RLS policies with per-row auth calls.

The repository includes `docs/security-remediation-proposal.sql`, a disposable PostgreSQL fixture, and CI that applies the proposal and asserts the rollback. That is excellent engineering. But **CI testing a proposal is not the same as applying it to production**. The audit could not verify production. The action is:

1. Run the read-only verification queries in `SECURITY_REVIEW.md` against production.
2. Record the output with the change review.
3. Apply the remediation in staging, run the assertion suite, then production.
4. Remove `TRUNCATE`, `REFERENCES`, `TRIGGER` and `MAINTAIN` from client roles.
5. Add `auth.uid()` checks and a fixed `search_path` to both note RPCs. If the key-as-invitation decision stands, do **not** add a roster check; instead document key distribution, expiry, rotation, rate limiting and audit logging. If it does not stand, add participant checks and update the decision record.
6. Add tests for unauthenticated callers, unrelated authenticated users, missing identity, legitimate key holders, conflict responses and writes.

Until step 1 is done, treat this as an **open critical risk**, not a historical note.

### 6.3 The anon key is public, as designed, but the surface is larger than it needs to be

`shared/js/auth-sso.js` and `shared/js/cms-editor.js` contain the same Supabase anon JWT. An anon key is designed to be public; it is not a service-role secret. But:

- it is hardcoded twice;
- it is loaded only on `manuals/founder-portal.html`;
- that page is publicly linked from the homepage;
- the page describes itself as a “Founder Private Master Dashboard” but has no authentication gate;
- the same page links to all 14 “Teacher Access Portals”, which are also ungated.

If the Supabase project is no longer needed for the open manuals, remove the auth/CMS code from the public site. If it is still needed, put it behind a real login and remove it from public navigation. A public page that says “private” is worse than no page.

### 6.4 Access-control theatre

- `manuals/founder-portal.html` has `noindex, nofollow` (good) but is linked from the homepage (bad).
- The 14 `teacher-access.html` pages say “Teacher Access Portal” and use a lock icon, but anyone can open them.
- The pages talk about “contracted students” and “send the student manual URL directly to your student”, which is paywall language in an open library.
- 153 pages are marked `paid-intended` while being fully public.

This is not a data breach; it is a trust problem. A teacher who sees “private” and “access portal” expects a gate. When there is none, the brand looks confused. Either build the gate or rename the surface honestly:

- “Founder dashboard” → remove from public site.
- “Teacher Access Portal” → “Teacher link directory” or “Teacher planning page”.
- Remove the lock icon and the “private” language.
- Normalise the `access` field to `open` for every public page, or add a real entitlement check.

### 6.5 Privacy

The site has no analytics and no cookies of its own, which is a strong starting point. But:

- Google Fonts is referenced in 143 files (63 HTML, 80 CSS), which means a third-party font request on many pages and sends the visitor’s IP and user agent to Google.
- 4,208 pages load `ecosystem-strip.js` from the `COSYlanguages` repository; it is the same GitHub Pages origin but a different repository, so a failure or change there affects every manual page.
- `founder-portal.html` loads Supabase auth code.
- There is **no privacy notice**, no cookie notice, and no explanation of what happens if a learner uses a speaking club or creates an account.
- The project is aimed partly at **teenagers**, which raises the stakes for consent, safeguarding and data minimisation.

Minimum viable privacy package:

- a one-page privacy notice in plain language;
- a statement that the manuals are static and set no cookies;
- a list of third-party origins (Google Fonts, GitHub Pages, Supabase if used);
- self-host fonts to remove the Google dependency;
- a data-retention and deletion policy for any club/account feature;
- a safeguarding contact for teen-facing community spaces.

### 6.6 Supply chain and CI security

- `ecosystem-strip.js` is unversioned and has no SRI.
- GitHub Actions are pinned to tags (`actions/checkout@v4`, `setup-node@v4`, `setup-python@v5`), not commit SHAs.
- `npm install --no-save` installs from the public registry without a lockfile.
- `publish-content.yml` uses a `SUPABASE_SERVICE_ROLE_KEY` secret in a manual-dispatch workflow. That is appropriate if the workflow is protected, but the workflow file is public and should be reviewed for environment protection and least privilege.
- No Dependabot, CodeQL, secret scanning configuration, or `SECURITY.md` is present.

### 6.7 Security headers

GitHub Pages does not let you set arbitrary response headers. The site therefore has no Content-Security-Policy, no `X-Content-Type-Options`, no `Referrer-Policy`, and no `Permissions-Policy` beyond platform defaults. If the project moves to Cloudflare Pages or a custom domain, add:

```
Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self' https://<supabase>; frame-ancestors 'none'
Referrer-Policy: strict-origin-when-cross-origin
X-Content-Type-Options: nosniff
Permissions-Policy: camera=(), microphone=(), geolocation=()
```

A CSP is also the cleanest way to catch the cross-repo script dependency: it will fail loudly instead of silently loading.

### 6.8 D5 findings

| # | Severity | Finding | Evidence |
|---|---|---|---|
| D5-1 | **Critical** | Supabase grants and note RPCs are documented as unsafe; production status unverified. | `SECURITY_REVIEW.md`. |
| D5-2 | **High** | “Founder Private Master Dashboard” is public and linked from the homepage. | `founder-portal.html`, homepage. |
| D5-3 | **High** | 14 “Teacher Access Portals” have no access control. | `teacher-access.html`. |
| D5-4 | **High** | 4,208 pages execute an unversioned cross-repo script without SRI. | `ecosystem-strip.js`. |
| D5-5 | Medium | 153 pages marked `paid-intended` while public. | Catalog `access`. |
| D5-6 | Medium | No privacy notice, cookie notice, or teen safeguarding policy. | Repository. |
| D5-7 | Medium | Google Fonts referenced in 143 files (63 HTML, 80 CSS); no self-hosting. | `fonts.googleapis.com`. |
| D5-8 | Medium | No security headers/CSP. | GitHub Pages default. |
| D5-9 | Low | Anon JWT hardcoded twice. | `auth-sso.js`, `cms-editor.js`. |

---

## 7. Product and community brainstorm

This section steps back from defects and asks what the project could become, given its stated philosophy: human, cosy, non-discriminative, monolingual, adult-and-teen friendly, built by language lovers for language lovers, with three products — manuals/teaching, speaking clubs, and COSYmagazine.

### 7.1 The learning journey

Right now the journey is: land on a page, read, click a quiz, leave. There is no before, no after, and no return. A cosy learning journey needs five moments:

1. **Arrive.** “What do you want to do today?” — learn grammar, build vocabulary, practise speaking, read a magazine, print a booklet.
2. **Place.** A 10–15 minute placement check that recommends a level without creating an account.
3. **Learn.** A lesson with examples, audio, a tiny practice set, and a “you can now…” statement.
4. **Return.** Local progress, a spaced-review queue of mistakes, and a gentle streak — stored in `localStorage`, exportable as JSON, never sent to a server.
5. **Connect.** A speaking club, a magazine article, a contributor invitation, or a teacher.

Nothing in that journey requires accounts. That is the privacy-friendly superpower of a static library. Build the journey on `localStorage` first; add accounts only for clubs and community, where they are genuinely needed.

Concrete additions:

- **“Start here” page per language** with a 20-second explanation of the level system and three suggested first lessons.
- **Previous / next lesson** links on every topic page, derived from the catalog.
- **“You can now…”** completion statement at the end of each lesson.
- **Local progress**: a checklist that persists in the browser, with “export my progress” and “import” buttons.
- **Mistake journal**: every wrong quiz answer is stored with a link back to the rule; a weekly review page resurfaces them.
- **Printable certificate** generated client-side when a level checklist is complete. No login, no server.
- **Placement test** assembled from existing quiz items, with a recommendation, not a grade.

### 7.2 Speaking clubs

Speaking clubs are the most human product and the least represented in the repository. The manuals can support them without hosting them:

- **A club page per language** that explains formats, levels, etiquette, and how to join.
- **A facilitator kit** for each club: a 60-minute plan, warm-up questions, a role-play, a debate frame, and a cool-down. Reuse the communication lessons.
- **Level-matched conversation cards** generated from vocabulary and communication topics. A “print cards” button is a natural extension of the existing print system.
- **A “find a club” CTA** on every communication lesson: “Practise this topic with a real person.”
- **A club recap template** that turns a session into a short magazine piece or a manual note.
- **Safety and inclusion**: a code of conduct, a host checklist, a reporting route, and a clear statement that beginners are welcome and silence is allowed.
- **No public leaderboard.** Language learners are vulnerable; competition can be cosy or cruel. Prefer “we met, we spoke, we laughed” over rankings.

The repository does not need to become COSYevents. It needs to be the **handbook for COSYevents**: the place where a host learns how to run a kind club and a learner knows what to expect.

### 7.3 COSYmagazine

A language-learning magazine is a natural companion to a manual library. The integration should be light:

- **“Read more”** links from manual topics to magazine articles, and from articles back to the relevant lesson.
- **A shared taxonomy**: language, level, topic, and a human theme (travel, food, work, identity, humour).
- **A “story behind the rule”** column: why a language says it this way, told by a teacher or a learner.
- **Learner voices**: short interviews with people who moved country, fell in love with a script, or returned to a heritage language.
- **A print-friendly “cosy reading” layout** that reuses the manual print CSS.
- **A contributor pipeline**: magazine pitches become manual examples; manual examples become magazine stories. One editorial calendar, two outputs.

Do not duplicate the magazine inside COSYmanuals. Link to it, mirror its taxonomy, and let the manual be the reference while the magazine is the invitation.

### 7.4 A community of language nerds

The project says it is for language lovers and language nerds. The website currently has no visible community. Low-effort, high-warmth additions:

- **“Improve this page”** link on every lesson, opening a pre-filled GitHub issue with the page path, language, level and a place to describe the problem. This is the single highest-leverage community feature you can add.
- **“Review this page”** metadata: `reviewed_by`, `reviewed_on`, `review_status` (`draft`, `native-checked`, `learner-tested`). Show it in the footer.
- **A contributors page** with names, languages, and what they did — with consent. Language work is skilled work; credit it.
- **“Adopt a language”** programme: a volunteer maintainer for each of the 14 languages, responsible for native review and one improvement per month.
- **GitHub Discussions per language** for questions, corrections, and “what should we write next?”. No new infrastructure.
- **A monthly “language nerd” letter** with one surprising fact, one correction, one new lesson, and one club invitation.
- **A public roadmap** generated from `docs/CURRENT_PRIORITIES.md`, so contributors can see where they fit.

The key cultural rule: **correct the page, not the person**. A learner who reports a mistake should be thanked, not quizzed. A teacher who disagrees with a rule should be invited to co-write the note.

### 7.5 Cosy and non-discriminative by design

The visual and interaction design can carry the philosophy:

- **Warm paper, soft edges, generous spacing.** The burgundy palette is a good start; avoid the cold “dashboard” look.
- **No flags as the primary language identity.** Flags are national, not linguistic; they exclude diasporas, stateless languages, and learners who dislike nationalism. Use language names in the language itself, plus a script sample or a small textile pattern. If flags are kept, pair them with the endonym and never use a flag for a language that spans borders.
- **No “native speaker” ideal.** Say “experienced speaker” or “fluent voice”. Many learners are heritage speakers, multilingual, or uncomfortable with the native/non-native binary.
- **Gender-neutral example names and roles.** Avoid defaulting to male doctors and female nurses. Use a mix, including gender-neutral names where the language allows.
- **Disability-aware content.** Captions for audio, transcripts for every listening, alt text for every image, plain-language summaries, dyslexia-friendly spacing, and a reduced-motion mode.
- **Economic inclusion.** Keep the core library free. If paid clubs or certificates exist, say clearly what is free forever.
- **Teen safeguarding.** If clubs include under-18s, publish age rules, parental consent, moderator training, and a reporting route. Do not put teens in unmoderated video rooms.

### 7.6 Keeping the monolingual promise

Monolingual teaching is the project’s distinctive pedagogy. Protect it with a small set of rules:

- **One language on the page.** No English instructions in a French lesson. If a word is unknown, gloss it in the target language with a simpler word, a picture, or an example.
- **Audio is not optional at A1.** A beginner cannot infer sound from spelling. Start with 50–100 core phrases per language, recorded by a real speaker, with a transcript.
- **Pictures are the cheapest gloss.** A photo of a market teaches “marché” without a translation. Add one image per A1 topic, with alt text and a credit.
- **Teacher notes are the exception.** Put them in a separate, clearly marked teacher layer, not in the learner text.
- **Do not over-simplify into unnatural language.** “Same way children learn” does not mean baby talk. It means concrete examples, repetition, and meaning before metalanguage.
- **Test comprehension with a task, not a translation.** “Point to the object”, “choose the picture”, “act it out” — not “what is the English for…”.

### 7.7 Quick wins versus big bets

**Quick wins (days):**

- “Improve this page” GitHub link.
- Previous/next lesson links from the catalog.
- A favicon and a 1200×630 social preview image.
- A `sitemap.xml` and `robots.txt`.
- A “start here” block on each language page.
- A print button on every topic page.
- A theme toggle on every page.
- A “report a mistake” mailto or GitHub issue link.

**Big bets (months):**

- Audio for A1 and A2 core lessons.
- A placement test and local progress system.
- A teacher guide for every level.
- A speaking-club handbook and facilitator kit.
- A magazine with a shared taxonomy.
- A contributor programme with native review and public credit.

---

## 8. Delete, rename, group, migrate

This is the practical “what to do with the clutter” table. It is deliberately opinionated. Each action has a reason, an effort estimate, and a risk.

### 8.1 Delete or archive

| Target | Action | Why | Effort | Risk |
|---|---|---|---|---|
| `student-workbooks/data/workbook_data.js` | Delete | Explicitly superseded by `workbooks/{lang}/{level}.json`; keeping it invites edits to dead data. | 5 min | Low |
| `tools/legacy-generators/` (52 files, 3 MB) | Archive or delete | Not referenced by current build; historical value only. | 30 min | Low |
| `data/courses/courses.json` | Delete or wire up | No HTML or JS references it. | 5 min | Low |
| `data/grammar/reference/` (36 pages) | Wire into grammar embed or delete | Zero inbound links; orphan pages. | 2 h | Medium |
| `templates/` and `shared/templates/` | Keep one, delete the other | Neither is referenced by tooling; two unused template trees confuse contributors. | 30 min | Low |
| `scripts/__pycache__/` | Remove from git, add `.gitignore` | Compiled bytecode should not be versioned; it changes on every run. | 10 min | Low |
| `marathons/vocabulary-marathon-500-words/` | Build or delete | One file; currently an empty promise. | 1 h / 1 day | Low |
| Fourth pronunciation bootcamp variant | Merge into one engine + data | Four copies of the same product with different engines. | 1 day | Medium |
| `manuals/founder-portal.html` from public nav | Remove link; keep file behind auth or delete | “Private” page is public. | 15 min | Low |
| `manuals/*/teacher-access.html` lock language | Rename to “Teacher link directory” | No access control; the lock icon misleads. | 1 h | Low |
| `paid-intended` flags | Normalise to `open` or implement entitlement | 153 public pages claim to be paid. | 1 h | Low |
| 14 redirect topics (26 redirects total) | Give redirects `kind: redirect` or exclude `status: redirect` from lesson counts | They are not lessons and inflate counts. | 30 min | Low |

### 8.2 Rename

| Current | Proposed | Why |
|---|---|---|
| `general` track | `syllabus` or `course-plan` | “General” is vague; the pages are track manuals, not lessons. |
| `teacher-access.html` | `teacher-links.html` | Honest naming; no gate. |
| `founder-portal.html` | Remove from public site | It is an internal dashboard. |
| `full.pdf` | `<lang>-a1-c2-print.pdf` | Self-describing downloads. |
| Titles containing “COSYlanguages” | “COSYmanuals” | Brand consistency across 3,272 pages. |
| `#0abbb5` references in docs | Remove | Stale contrast concern; colour is unused. |
| Vocabulary theme emoji `📱` | A neutral theme icon | A phone is not a vocabulary theme; it reads as a category error. |
| “native speaker” | “experienced speaker” | Inclusive and accurate. |

### 8.3 Group and classify

| Group | What goes in | Why |
|---|---|---|
| `docs/architecture/` | `LIBRARY_ARCHITECTURE.md`, `RENDERER_AUDIT.md`, `PLATFORM_CONTENT_OVERLAP.md`, `MANUALS_STUDIO.md` | Architecture decisions in one place. |
| `docs/audits/` | This report, `AUDIT.md`, `manuals/AUDIT.md`, coverage audits | Audits are a genre; give them a shelf. |
| `docs/security/` | `SECURITY_REVIEW.md`, remediation SQL, staging plan | Security work should be easy to find. |
| `docs/product/` | `CURRENT_PRIORITIES.md`, `COURSES_REGISTRY.md`, product briefs | Product decisions separate from engineering. |
| `scripts/build/` | `build_catalog.py`, `build_library.py`, `build_topic_contract_js.py` | Build entry points. |
| `scripts/audit/` | `audit_renderer.py`, `check_*.py`, link checkers | Quality gates. |
| `scripts/migrate/` | One-off migration scripts | Clearly not part of the build. |
| `scripts/archive/` | `ru_*_rewrite_*.py`, `fr_*_build_*.py` | History, not maintenance surface. |
| `data/reference/` | Grammar reference pages | Separate content from runtime data. |
| `data/workbooks/` | Workbook JSON | Already partly done. |

A simple rule: **if a file is not run by CI or by a documented command, it belongs in `archive/` or should be deleted.**

### 8.4 Migrate

| From | To | Why | Effort |
|---|---|---|---|
| Per-level `app.js` / `style.css` copies | `shared/js/manual.js` + `shared/styles/manual.css` | Remove 101/102 copies; one behaviour. | 1–2 weeks |
| `ecosystem-strip.js` / CSS from another repo | Vendored `shared/vendor/ecosystem-strip/` with a version and SRI | Remove cross-repo runtime dependency. | 1 day |
| Google Fonts | Self-hosted `shared/fonts/` | Privacy, performance, offline. | 2 h |
| Catalog JSON loaded whole | Per-language JSON slices + a small index | Faster Library, smaller payloads. | 2–3 days |
| Print PDFs in git | GitHub Releases or Git LFS | Reduce clone size; keep artifacts. | 2 h |
| Supabase auth/CMS on public pages | Remove or gate | Reduce attack surface and confusion. | 1 day |
| Markdown stubs | Generated artifacts or source of truth | Stop dual maintenance. | 1–2 days |
| `curriculums/*.json` duplicate with COSYplatform | Single source + sync | Avoid drift. | Decision + 1 week |

---

## 9. Prioritised roadmap

### P0 — This week (0–7 days)

| # | Action | Owner | Done when |
|---|---|---|---|
| P0-1 | Add a visible “content under review” banner and `noindex` to the 33 language-mismatch pages and 50 English-leak pages; open a native-review ticket per language. | Content | No mixed-language page is indexable or unlabelled. |
| P0-2 | Fix the 508 pages that link to retired `practice` / `rosetta-wall` / `hybrid` routes; add redirects where a valid destination exists. | Engineering | 0 pages link to a 404. |
| P0-3 | Regenerate the catalog and add a CI freshness check. | Engineering | `build_catalog.py` produces no diff in CI. |
| P0-4 | Write and run the quiz-key transformer; add distribution and one-correct-answer tests; queue the 1,086 panels under three questions for content. | Content + Engineering | No correct-position bucket above 40%; every panel has at least three questions. |
| P0-5 | Run the Supabase verification queries; record results; apply remediation or open a dated risk acceptance. | Security | Production status is documented. |
| P0-6 | Remove `founder-portal.html` from the homepage; rename teacher portals; remove lock/private language. | Product | No public “private” surface. |
| P0-7 | Add favicon, `robots.txt`, `sitemap.xml`, and a default meta description template. | Engineering | All three exist and validate. |
| P0-8 | Vendor or SRI-protect `ecosystem-strip.js` and its CSS. | Engineering | No unversioned cross-repo script. |

### P1 — This month (1–4 weeks)

| # | Action | Owner | Done when |
|---|---|---|---|
| P1-1 | Rebuild the homepage and 14 language homes around the journey. | Design + Content | Each language home has a start-here block, level cards, counts, and a human intro. |
| P1-2 | Add navigation: breadcrumbs, previous/next, level hub link, “improve this page”. | Engineering | 0 pages with an empty nav; every topic has prev/next. |

**Implemented 1 Dec:** every empty `<nav id="cosy-nav">` is now a static breadcrumb (Home → language → module → level → page); CI fails on a new empty nav. Previous/next links now cover 1,230 ordered topics; the 27 remaining topic pages are single-topic levels or absent from their level index.
| P1-3 | Close the Breton gap (22 pages) and German gap (24 pages). | Content | Both languages meet the full profile. |
| P1-4 | Close Russian (39), Spanish (15) and Portuguese (15) gaps. | Content | 0 genuine profile failures outside English non-lessons. |
| P1-5 | Fix the 35 wrong `lang` attributes and the 50 English leaks. | Content | `wrong_lang` = 0; leak scan = 0. |
| P1-6 | Fix the 20 non-print duplicate-ID pages (28 including print compilations), 17 char-split lists, 40 generic objectives, 110 `hw:` and 164 `Notes:` files. | Content + Engineering | Scans return 0. |
| P1-7 | Add `package.json`, lockfile, and make `node --test` green locally. | Engineering | Fresh clone: `npm ci && node --test` passes. |
| P1-8 | Add HTML validation, metadata checks, and strict manual link checks to CI. | Engineering | CI fails on new violations. |
| P1-9 | Add `LICENSE` (content + code), `PRIVACY.md`, `ACCESSIBILITY.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`. | Product + Legal | Files exist and are linked in the footer. |
| P1-10 | Consolidate `app.js` / `style.css` copies into shared assets. | Engineering | One canonical file per asset. |
| P1-11 | Delete/archive the dead data, tools, templates, and `__pycache__`. | Engineering | Repo shrinks; no unreferenced directories. |
| P1-12 | Add audio for 50 core A1 phrases in English, French and Russian as a pilot. | Content + Audio | Pilot pages have audio + transcript. |

### P2 — This quarter (1–3 months)

| # | Action | Owner | Done when |
|---|---|---|---|
| P2-1 | Local progress, mistake journal, export/import. | Engineering | Works without accounts. |
| P2-2 | Placement test per language. | Content + Engineering | Recommends a level; no login. |
| P2-3 | Teacher guide for every level. | Content | One guide per level per language, starting with EN/FR/RU. |
| P2-4 | Student workbook pages from existing A1 JSON. | Content + Engineering | Printable worksheets + answer keys. |
| P2-5 | Speaking-club handbook and facilitator kit. | Community | One kit per language, starting with EN/FR/RU. |
| P2-6 | Magazine cross-link and shared taxonomy. | Product | Every manual topic can point to a magazine story and back. |
| P2-7 | Contributor programme with native review and public credit. | Community | Contributor page, review metadata, “adopt a language”. |
| P2-8 | Design system consolidation and visual identity. | Design | One token set, one component library, one print style. |
| P2-9 | Move print PDFs to Releases/LFS. | Engineering | Clone size below 60 MB. |
| P2-10 | Accessibility audit of all page shapes and 14 languages. | Engineering | 0 axe violations on the sample matrix. |

---

## 10. Proposed CI gates

Add these to `quality.yml` or a new `content-quality.yml`. Start report-only for one week, then enforce.

| Gate | Command | Threshold |
|---|---|---|
| Catalog freshness | `python3 scripts/build_catalog.py && git diff --exit-code catalog/` | 0 diff |
| Strict manual links | `node scripts/check-internal-links.mjs --strict manuals` | 0 broken |
| External product links | `node scripts/check-external-links.mjs` (new) | 0 dead `practice`/`rosetta`/`hybrid`/`cosyplatform` |
| HTML validity | `npx html-validate "manuals/**/*.html"` | 0 errors |
| Duplicate IDs | `python3 scripts/check_duplicate_ids.py` | 0 |
| Quiz key balance | `node tests/test_quiz_balance.js` | no bucket > 40% |
| Quiz correctness | `node tests/test_quiz_data.js` | exactly one correct per question |
| Metadata | `python3 scripts/check_metadata.py` | 100% title, description, canonical, favicon |
| Language integrity | `python3 scripts/check_wrong_lang.py` | 0 wrong-language pages |
| English leaks | `python3 scripts/check_language_leaks.py` | 0 |
| Renderer profile | `python3 scripts/audit_renderer.py --strict` | 0 failures, with a documented exception list |
| Accessibility | `node tests/browser-smoke.mjs --all-shapes` | 0 axe A/AA violations |
| Contrast | `python3 scripts/check_accent_contrast.py` | all ≥ 4.5:1 |
| External script integrity | `python3 scripts/check_sri.py` | 0 external scripts without SRI |
| Docs links | `node scripts/check-internal-links.mjs --strict docs` | 0 broken |

A useful policy: **every new content batch must reduce a known number or leave it unchanged.** The audit baseline becomes a ratchet, not a report.

---

## 11. Decisions needed from the team

These are the questions the audit cannot answer. They are strategic, not technical.

1. **Is COSYmanuals a standalone open curriculum or a companion to COSYplatform?**
   The current content is strong enough to stand alone, but `docs/PLATFORM_CONTENT_OVERLAP.md` still describes it as a reference booklet for contracted students. Pick one. It changes the CTAs, the homepage, the print design, and the content depth.

2. **What is the licence?**
   Without a licence, the default is “all rights reserved”, which blocks reuse, translation, and community contribution. A common split is **CC BY-SA 4.0 for content** and **MIT for code**, with attribution to COSYlanguages and contributors. Add a `NOTICE` for third-party fonts and any images.

3. **Which languages are supported, which are experimental, and which are community-maintained?**
   Publish a status table. “14 languages” is true but misleading when depth ranges from 62 to 1,577 pages. Label them honestly and celebrate the community ones.

4. **Do speaking clubs and COSYmagazine live in this repository, or in their own?**
   If they live elsewhere, add a shared ecosystem navigation and a clear “go here to speak / read” path. Do not half-build them here.

5. **Do you want accounts and progress?**
   Local-first progress is private, cheap, and sufficient for most learners. Accounts are only needed for clubs, community, and cross-device sync. If you add them, publish a privacy notice and a teen-safeguarding policy first.

6. **How is AI-generated content disclosed and reviewed?**
   If any lesson text, examples, or quizzes were generated with AI, say so and require native review before publishing. A “reviewed by” line is a trust signal.

7. **Flags, codes, or endonyms?**
   Flags are national and can exclude. Endonyms plus a script sample are more inclusive. If flags stay, pair them with the endonym and never use a flag for a language that spans borders.

8. **Where do large PDFs live?**
   Git history is not a CDN. Move generated PDFs to Releases or LFS and keep a small preview.

9. **Is the project monetised?**
   If yes, say what is free forever. If no, remove the `paid-intended` flags and the “contracted student” language.

10. **Custom domain or GitHub Pages?**
    A custom domain makes canonical URLs, CSP headers, and branding easier. GitHub Pages is fine for now, but plan the migration.

---

## Appendix A — Measured numbers

| Metric | Value |
|---|---:|
| HTML files under `manuals/` | 4,763 |
| Catalog rows after rebuild | 4,723 |
| Real content pages | 4,697 |
| Redirect pages | 26 |
| Topic pages | 3,012 (2,998 real + 14 redirect) |
| Curriculum units | 1,080 |
| Hub pages | 304 |
| Track manuals | 285 |
| Print pages | 28 |
| Teacher-access pages | 14 |
| Languages | 14 |
| Grammar topics scored | 2,138 |
| Grammar topics meeting profile | 1,969 |
| Grammar topics failing profile | 169 (7.9%) |
| Quiz panels | 2,974 (non-print) |
| Panels with one question | 679 |
| Panels with two questions | 407 |
| Panels below three questions | 1,086 (36.5%) |
| Panels with correct answer at index 0 | 2,397 first question; 1,537 every question |
| Pages with wrong/missing `lang` | 35 |
| Pages with English template leaks | 50 |
| Pages with duplicate IDs | 28 |
| Duplicate ID occurrences | 6,074 |
| Empty navigation containers | 3,822 |
| Pages with `cosy-nav` | 3,822 |
| Broken local references | 254 |
| Pages linking to dead product routes | 508 |
| External CSS dependencies | 4,206 pages |
| External JS dependencies | 4,208 pages |
| Pages with favicon reference | 17 (all broken) |
| Pages with meta description | 2,172 |
| Pages missing meta description | 2,591 |
| Pages with canonical link | 26 |
| Pages with Open Graph metadata | 1 |
| Pages with JSON-LD | 0 |
| `sitemap.xml` | absent |
| `robots.txt` | absent |
| Images under `manuals/` | 0 |
| Audio under `manuals/` | 0 |
| `app.js` copies / unique | 101 / 44 |
| `style.css` copies / unique | 102 / 46 |
| Scripts | 222 files, 5.8 MB |
| Legacy tools | 52 files, 3.0 MB |
| Repository size | 206 MB |
| `.git` size | 49 MB |
| Largest PDF | 19 MB (French print) |
| Largest HTML | 9.6 MB (French print) |

### Appendix B — Commands used

```bash
python3 scripts/build_catalog.py
python3 scripts/audit_renderer.py --gaps
node scripts/check-internal-links.mjs manuals
node --test
python3 scripts/check_accent_contrast.py
python3 scripts/check_css_links.py
```

Useful follow-ups:

```bash
# Count HTML files and catalog rows
find manuals -name '*.html' | wc -l
python3 - <<'PY'
import json
d = json.load(open('catalog/pages.json'))
print(len(d['rows']))
PY

# Check external product links
for u in \
  https://cosylanguages.github.io/COSYlanguages/practice/index.html \
  https://cosylanguages.github.io/COSYlanguages/rosetta-wall/index.html \
  https://cosylanguages.github.io/COSYlanguages/hybrid/index.html; do
  echo "$u $(curl -s -o /dev/null -w '%{http_code}' -L "$u")"
done
```

### Appendix C — Limitations

- Counts are from the working tree at the time of the audit; the catalog was regenerated, but the site may have changed since.
- The quiz analysis is based on `data-quiz` attributes and option markup. Some panels may be intentionally ordered (for example, a “which is first?” question). The transformer should preserve intentional order where the question depends on it.
- The wrong-language classification combines the catalog’s `wrong_lang` column with manual samples. A native speaker should confirm each page.
- The security findings are based on the repository’s own `SECURITY_REVIEW.md`. Production was not queried.
- External link checks are point-in-time; a 404 today may be a deploy in progress.
- Accessibility is not a one-off audit. It needs a screen-reader user, a keyboard-only user, and a low-vision user in the loop.

---

## Closing note

The strongest thing about COSYmanuals is not the page count. It is the shape of a good page: a real example, a clear rule, a small check, a common mistake, a human note, and a question that invites the learner to speak. That shape is warm, and it works.

The work now is to make that shape **true everywhere**: no page teaching the wrong language, no quiz that can be passed by clicking the first option, no “practice” button that leads to a 404, no “private” page that is public, and no learner arriving at a 17-word language home page and wondering where the library went.

Fix the trust breaks first. Then build the audio, the clubs, the magazine, and the community on top of a library people can rely on.

---

*End of audit.*

---

## Remediation status — 2026-12-01

This section records what changed after the audit. It is not a re-audit.

### Closed
- **Local link integrity:** `node scripts/check-internal-links.mjs --strict manuals` is clean. The
  first pass found 254 broken local references; the fixes were:
  - old `COSYlanguages/practice` references repointed to the working
    `https://cosylanguages.github.io/COSYpractice/` app;
  - all `rosetta-wall` / `hybrid` references repointed to local holding pages because the old repos
    return 404;
  - 142 QR codes regenerated to the new practice URL;
  - dead `js/data|core` imports, a missing logo, and malformed `href="\"` links removed from the 18
    legacy A1 shell pages.
- **CI regression:** `library/` is regenerated and `scripts/build_library.py` now skips duplicate
  generated dictionary hubs (14 languages, 199 books, 2,998 topics).
- **Generated-file drift:** CI now runs `build_catalog.py`, `build_sitemap.py` and
  `build_library.py` and fails if the committed output differs. Manual and library link checks are
  now strict.
- **SEO baseline:** `sitemap.xml` (4,653 indexable pages) and `robots.txt` added; `favicon.svg` linked
  from the homepage, library and language hubs. `build_library.py` now emits the library favicon too.
- **False privacy:** the `student_course_code` / `COURSES` client-side gating was removed from the
  18 legacy A1 shell pages. `teacher-access.html` is now a public **Teacher Manual Directory** with
  no lock icon or “private” wording. The homepage no longer links to `founder-portal.html`.
  The Bashkir, Breton and Tatar directories had a “C1 Student Manual” button pointing at
  `general/b2/`; the label now matches the target, and Breton lists its A2 and B1 levels as well.
- **Trust quarantine:** 50 pages carry `noindex`; the 35 learner-facing ones also show a visible “Content under review”
  banner. These are the 33 `manuals/{ba,hy,ka,tt}/general/...` English-template track pages plus
  the `tt/index.html` and `tt/grammar/a1/index.html` hubs. Teacher, print and redirect pages are
  noindexed without the lesson banner. They are not deleted; native speakers still need to translate them.

### Still open
- The 50 quarantined pages need native translations. `shared/i18n/ui-strings.json` has no ba/cv/hy/ka/tt
  entries, so `scripts/localize_ui.py --apply` cannot fix them.
- **2,885 quiz panels still have fewer than three questions.** The answer *positions* are now balanced
  by `scripts/shuffle_quiz_keys.py --check`, but a short panel still gives a learner a thin check.
  A short panel no longer shows the “completed this topic” celebration, so it reads as practice rather
  than a finished quiz.
- **116 English pages still carry generic template copy**: 371 tracked sentences, concentrated in A1
  (172) and A2 (74). `scripts/audit_content_filler.py --check` now blocks new copy, and
  `docs/CONTENT_QUALITY.md` holds the rewrite queue. This needs a teacher, not a regex.
- Audio, speaking-club pages, the magazine, and teacher community pages are still product proposals,
  not repo pages.
- Cross-repo links to `COSYlanguages` (`ecosystem-strip`, practice, magazine) remain external; they
  cannot be fixed from this repo alone.

### Final remediation pass — metadata, SRI, print and quiz UX

- **Cross-repo runtime dependency removed:** `ecosystem-strip.css/js` are now vendored under
  `shared/vendor/ecosystem-strip/`; all 4,610 pages and the generators point at the local copy.
  The earlier SRI pin broke because the upstream file changed during the audit, which proved the
  point. `scripts/vendor_ecosystem_strip.py --check` fails if a page points back at the cross-repo
  URL. SRI remains on the pinned Supabase SDK, whose hash matches the CDN file.
- **Metadata and canonical URLs:** `scripts/add_page_metadata.py` now injects a canonical URL where
  one was missing. Idempotent; `--check` is clean.
- **Catalog taxonomy:** `build_catalog.py` classifies the two holding pages as `retired` and the
  founder page as `admin` instead of failing the “unknown kind” check. Catalog is current at 4,725
  rows (4,699 real, 26 redirect).
- **Print booklets and PDFs:** rebuilt all 14 booklets and PDFs. The new teacher-answer-key toggle
  is off by default, so the student PDF no longer ships answer keys; a teacher can tick the box
  before printing. The booklet header now says so.
- **Quiz completion:** the celebration message was visible before a learner answered anything. It is
  now hidden until every question in a panel of at least three is answered, and does not fire on
  short practice sets.
- **Library freshness:** `library/index.html` is regenerated from the current catalog, with its
  canonical and SRI tags; the footer date is no longer frozen at 2026-11-29.
- **Generic-copy audit:** `scripts/audit_content_filler.py` writes `catalog/content_filler.json` and
  fails CI if the count rises. This is a ratchet, not a rewrite.
- **CI:** `quality.yml` now checks canonical metadata, SRI, quiz balance, quiz-key shuffle, the
  source-language quarantine, the generic-copy baseline, the renderer baseline, catalog freshness,
  and strict internal links.

### Renderer baseline refresh
`config/topic_baseline.json` was refreshed after the content pass. The old baseline reported two
“regressions” even though section coverage only rose. The cause was a score shift: 35 pages moved
from 8 to 9 detected sections, so `closest_profile()` reclassified them from compact to full. They
now fail the full profile on sections they never claimed to have. No section was lost. The refreshed
baseline makes `audit_renderer.py --check-baseline` report `0 change(s), 0 regression(s)`; the real
backlog is still visible in `--gaps`.
