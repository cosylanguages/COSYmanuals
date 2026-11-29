# Renderer audit — Phase 3a (read-only)

**Date:** 2026-11-29
**Status:** investigation only. No page under `manuals/**` was read-modified or written.
**Question:** can the Python page builders and `shared/studio/manual-core.js` be unified
into one renderer, and in what order?

**Answer up front:** not by making `manual-core.js` canonical. It is a stricter, English-only
authoring preview that would reject **99.8%** of the published pages. The safe path is
contract-first: freeze the shipped page shape, add a machine-readable section contract, align
the studio renderer to it, and gate new pages with the audit — without re-rendering existing pages.

Reproduce: `python3 scripts/audit_renderer.py` (or `--json`).

---

## 1. What actually renders what

| Artifact | Role | Scope |
|---|---|---|
| `scripts/lang_topic_build.py`, `fr_topic_build.py`, `en_topic_build.py`, `fr_page_build.py`, `*_hubs.py` | Offline Python builders that wrote the committed HTML | 2,137 grammar + 874 vocab/comm topic pages |
| `shared/studio/manual-core.js` (391 lines) | Browser authoring/preview renderer used only by `shared/studio/studio.html` | 1 page references it |
| `manuals/**/*.html` | Committed static output | 3,011 topic pages (catalog `kind=topic`) |

`manual-core.js` is **not** in the published-page path. It shares the component vocabulary
(`ccq-panel`, `quiz-panel`, `mflip`, `checklist`, `table-wrap`, `box why/native/connect`,
`pron-callout`) but not the section set, the copy language, or the minimums.

The catalog does not record which Python builder produced a given page, so the audit
classifies pages by their emitted markers instead of by generator.

## 2. Scope of the data

Catalog `kind=topic`: **3,011** pages.

| module | pages | median section score (0–11) | 11/11 |
|---|---:|---:|---:|
| grammar | 2,137 | 11 | 1,161 |
| communication | 270 | 6 | 0 |
| vocabulary | 604 | 3 | 0 |

Vocabulary and communication pages follow their own standards
(`manuals/en/communication/a1/COMMUNICATION_STANDARD.md`; vocabulary uses `vocab-word` /
`vocab-def` / `vocab-ex` widgets). They are out of scope for an 11-section grammar renderer and
are included above only to show that "topic" is not one shape.

## 3. Three densities in the grammar pages

1. **Full grammar** — French (1,101 pages, median 11/11), plus Greek, Italian, Russian higher
   levels, and part of English. Has `page-head`, `gv-open`, `section.examples`, `ccq-panel`,
   `table-wrap` + `rule-box`, `box why`, `box native`, `pron-callout`, a second examples block,
   `mistakes` (2×`mflip`), `box connect`, `checklist`, `quiz-panel`.
2. **Compact grammar** — German A1, Spanish, Portuguese, Turkic languages. Has `page-head`,
   `table-wrap`, `box mint` (👀), `box native` (sometimes carrying 💡 as the memory trick),
   1×`mflip`, 2×`check-item`, 1-question `quiz-panel`, `pager`. No CCQ, `why`, `pron`, `connect`,
   `outcome-banner` or second examples block.
3. **Vocabulary / communication widgets** — different component sets and standards.

Chrome is already shared: the same design tokens and component classes appear in every density.
The divergence is the **section set and copy**, not the visual system.

## 4. Spec vs the two renderers

Spec = `CONTENT_ARCHITECTURE.md` §3 / `manuals/en/grammar/a1/GRAMMAR_STANDARD.md`.

| # | Section | Full Python | Compact Python | `manual-core.js` |
|---:|---|---|---|---|
| 1 | Thematic anchor | ✅ `eyebrow` | ✅ `eyebrow` | ✅ `eyebrow` |
| 2 | Situational examples | ✅ `gv-open` + `examples` | ⬜ (examples inside table) | ⬜ (uses a "Formula & Key Examples" box) |
| 3 | Guided observation 👀 | ✅ `box mint` | ✅ `box mint` | ✅ `box mint` |
| 4 | CCQ | ✅ `ccq-panel` (usually 2) | ⬜ none | ✅ `ccq-panel`, **min 2** |
| 5 | Rule / formula | ✅ `table-wrap` + `rule-box` | ✅ `table-wrap` only | ✅ table + `rule-box` |
| 6 | Think like a native | ✅ `box why` + `box native` | ✅ `box native` | ✅ `box why` + `box native` |
| 7 | Common mistakes | ✅ `mistakes`, 2×`mflip` | ✅ `mistakes`, 1×`mflip` | ✅ `mistakes`, **min 2** |
| 8 | Memory trick 💡 | ⬜ no component | ◐ 💡 inside `box native` | ✅ `box memory` (§17) |
| 9 | Connects to… | ✅ `box connect` | ⬜ none | ✅ `box connect` |
| 10 | Checklist | ✅ 3×`check-item` | ✅ 2×`check-item` | ✅ **min 2** |
| 11 | Diagnostic quiz | ✅ `quiz-panel` (1–4 Qs) | ✅ 1 Q | ✅ `quiz-panel`, **min 3** |

Extras only in the full Python template: `outcome-banner`, `pron-callout`, second examples block.
Extras only in the studio renderer: a `platform-link` box (still a `TODO`) and a top
"⚡ Formula & Key Examples" box. **The studio renderer implements spec item 8 since §17**
(`box memory`); the Python renderers still have no dedicated component.

## 5. Measured conformance (3,011 topic pages)

Component coverage (detectors accept localized ids and alternate classes):

| Section | pages | share |
|---|---:|---:|
| theme | 2,979 | 98.9% |
| examples | 1,940 | 64.4% |
| observe | 2,081 | 69.1% |
| ccq | 1,732 | 57.5% |
| rule | 2,274 | 75.5% |
| think-like | 2,140 | 71.1% |
| mistakes | 2,258 | 75.0% |
| memory trick | 429 | 14.2% |
| connects | 1,821 | 60.5% |
| checklist | 2,866 | 95.2% |
| quiz | 2,887 | 95.9% |

Structure score (0–11 components present): median **10**; 1,161 pages at **11/11** (38.6%);
1,713 at **≥9** (56.9%).

Grammar by language:

| lang | n | median | 11/11 | ≥9 | thin (≤5) |
|---|---:|---:|---:|---:|---:|
| fr | 1,101 | 11 | 1,031 | 1,042 | 1 |
| en | 269 | 10 | 130 | 238 | 22 |
| ru | 301 | 10 | 0 | 227 | 19 |
| el | 101 | 10 | 0 | 101 | 0 |
| it | 106 | 10 | 0 | 98 | 8 |
| de | 32 | 8 | 0 | 0 | 11 |
| es | 37 | 8 | 0 | 0 | 6 |
| pt | 35 | 8 | 0 | 0 | 4 |
| ba / cv / hy / ka / tt | 26–28 each | 8 | 0 | 0 | 2 each |
| br | 22 | 6 | 0 | 0 | 3 |

**84 grammar pages score ≤5** (German 11, English 22, Russian 19, Italian 8, others fewer);
`de/a2` has 5 pages at median 2. These are content gaps, not renderer differences — unifying the
renderer will not fix them.

### Studio minimums would reject almost everything

`manual-core.js` enforces `ccqs >= 3, quiz >= 3, mistakes >= 2, checklist >= 2`:

- pages meeting **all**: **6 of 3,011 (0.2%)**
- failing at least one: **3,005 (99.8%)**
  - CCQ below 3: 2,995
  - quiz below 3: 1,595
  - mistakes below 2: 1,227
  - checklist below 2: 211

Why: the shipped standard is **2 CCQs**, while the studio demands 3.

- CCQ items/page: 2 → **1,711 pages**, 3 → 16, none → 1,282
- Quiz items/page: 1 → **929**, 2 → 419, 3 → 711, 4 → 703, none → 247 (the 60 values once reported as invalid were entity-escaped, not corrupt)

## 6. Findings

- **F1.** There is no single template to unify: three densities exist, and two of them are
  intentional (grammar vs vocabulary/communication standards).
- **F2.** `manual-core.js` cannot become canonical without either rewriting thousands of pages or
  relaxing its minimums. It is an authoring preview, not the page renderer.
- **F3.** Spec item 8 (memory trick) is now implemented in the studio (§17); compact pages still
  overload `box native` with 💡. The Python renderers remain unimplemented.
- **F4.** The shared layer that already works is the component/class vocabulary and tokens. That is
  the right contract boundary.
- **F5.** The 60 `data-quiz` values once flagged as invalid are `&quot;`-escaped — the intended
  `quizData()` encoding, valid after HTML-entity decoding. `parseQuizData` now decodes and validates
  them, and a full-repo test proves every shipped attribute parses.
- **F6.** The `AGENTS.md` "still boilerplate" status is stale: the documented detector
  (`Voici un exemple clair`) matches **0 of 3,011** pages. Do not plan work around stale counts.

## 7. Recommendation

**Do not** make `manual-core.js` the single renderer and regenerate pages. **Do** adopt a
contract-first consolidation:

1. **Freeze pages.** No re-render; no section edits.
2. **Write the contract** as machine-readable `config/topic_sections.json` (11 sections, allowed
   encodings per density: full / compact / vocab / communication) plus a short human doc.
3. **Add the audit to CI** in report-only mode first, with a baseline snapshot so a new page cannot
   silently drop sections; later make regressions fail.
4. **Align `manual-core.js` to the contract**: configurable minimums (not hardcoded 3/3/2/2),
   localized copy (not English-only), support the compact density, resolve or remove the
   `platform-link` TODO, and validate `data-quiz` JSON.
5. **Only then** decide whether pages should be generated from structured data (a much larger
   project). The audit shows the prerequisite — a single contract — is missing today.

Migration order is deliberately bottom-up: contract → studio alignment → CI guard → optional
regeneration. Nothing in this order touches `manuals/**`.

## 8. Non-goals

- No page rewrites, no section additions/removals, no re-rendering.
- No colour/token changes.
- No manual re-rooting or path moves.
- No deletion of the existing Python builders.
- No claim that the studio minimums are wrong — only that they are a different standard from the
  pages that shipped.

## 9. Caveats

The audit is heuristic. Detectors accept localized section ids (`contexte`/`regle`/`pratique`,
`contesto`/`regola`/`pratica`, …) and alternate classes. Before §17 the memory-trick detector was
the bare string `💡`, so section 8 coverage was mostly CCQ headings; it now requires a 💡 heading
outside `ccq-panel`/`quiz-panel`, or `class="box memory"`. `data-quiz` counts are parsed
from the `ccq-panel` / `quiz-panel` attributes after HTML-entity decoding (the shipped encoding),
and are `None` when the panel is absent.

## 10. Phase 3b step 1 (implemented)

- **`config/topic_sections.json`** — the machine-readable contract: 11 ordered sections with
  accepted detectors, extras, the four densities, panel definitions, and the studio minimums.
  The audit reads the contract, so changing what "a section is" means editing JSON, not the script.
- **`config/topic_baseline.json`** — snapshot of the current metrics (3,011 topics, 0 boilerplate),
  written with `python3 scripts/audit_renderer.py --write-baseline`.
- **CI**: `quality.yml` runs `python3 scripts/audit_renderer.py --check-baseline` on every push
  and PR. It is **report-only**: it prints coverage and median drift and never fails the job.
  `--strict-baseline` exits non-zero on regressions and is reserved for a later phase once the
  current drift is understood.
- Refactoring proof: the contract-aware audit reproduces the pre-refactor report exactly, apart
  from one added `contract:` line.
- Updating the baseline is deliberate: change the pages, run `--write-baseline`, and commit the
  baseline diff together with the content change that justifies it.

## 11. Phase 3b step 2 (implemented)

- **`shared/studio/topic-contract.js`** is generated from `config/topic_sections.json` by
  `scripts/build_topic_contract_js.py` (deterministic; reruns are byte-identical). It is UMD, so
  the browser gets `CosyTopicContract` and Node gets `require()`.
- **`manual-core.js` reads the contract**: `MIN` is derived from `studio_minimums` instead of
  hardcoded, the module throws a clear error if the contract script is missing, and the contract
  is re-exported as `CONTRACT`. `studio.html` loads `topic-contract.js` before `manual-core.js`.
- **CI drift guard**: `quality.yml` regenerates the contract and fails if
  `shared/studio/topic-contract.js` changes — the same pattern as the library check.
- **Test**: `tests/test_topic_contract.js` asserts the generated module deep-equals the JSON, the
  11 sections are in order, and `manual-core.MIN` derives from `studio_minimums`. It runs explicitly
  in `quality.yml` and `studio-tests.yml`, because `node --test` does not auto-discover
  `tests/test_*.js`.
- **Not done yet** (step 3): localized copy, compact-density profile, `data-quiz` validation, and
  the `platform-link` TODO. Minimums are now configuration, but their *values* are unchanged, so
  the audit baseline is untouched.

## 12. Phase 3b step 3a: data-quiz validation (implemented)

- **Root cause:** the 60 values flagged as invalid JSON were `&quot;`-escaped
  (`[{&quot;correct&quot;: 1}]`) on French C1 communication pages. That is exactly what
  `quizData()` emits so the key survives a double-quoted attribute; browsers entity-decode it.
  The audit was parsing raw source without decoding.
- **Shared parser:** `manual-core.parseQuizData(raw)` decodes entities, parses, requires an array of
  `{correct: <number>}` entries, and throws a contextual `Invalid data-quiz JSON` error.
  `quizData` is now exported too, so the round-trip is testable.
- **Audit fix:** `scripts/audit_renderer.py` HTML-unescapes `data-quiz` before parsing. The only
  baseline change is the expected one: quiz buckets move 60 values from `-1` (invalid) to `2`.
- **Tests:** `tests/test_quiz_data.js` covers plain/escaped/round-trip/invalid cases and scans every
  `data-quiz` attribute under `manuals/` (thousands) asserting they all parse. Both suites run
  explicitly in `quality.yml` and `studio-tests.yml`, because `node --test` does not auto-discover
  `tests/test_*.js`.
- No page was edited; the encoding is correct and unchanged.

## 13. Phase 3b step 3b: page profiles (implemented)

- **Per-profile minimums.** `grammar-full` keeps 2 CCQs / 3 quiz / 2 mistakes / 2 checklist
  (the CCQ floor was lowered from 3 in §16).
  `grammar-compact` requires the 7 shipped sections and only 1 quiz / 1 mistake / 2 checklist,
  measured across 259 compact grammar pages (235 have 1 quiz, 198 have 1 mistake, 201 have 2
  checklist items).
- **Profile-aware readiness.** `manual-core` exposes `densityFor`, `densitySpec`,
  `requiredSections`, and `minimumsFor`. Checks only the profile's sections are required; content
  outside the profile is optional (warn) and never blocks publishing.
- **Content-driven rendering.** Formula, observation, CCQ, native, mistakes, checklist and quiz
  boxes are emitted only when they have content, so a compact page cannot ship empty panels.
- **Studio.** A "Page profile" selector sits next to Module, populated from the contract and
  filtered by module; drafts persist the chosen profile and `createBlankTopic` carries `density`.
- **Tests.** `tests/test_density_profile.js` covers defaults, required sections, per-profile
  minimums, readiness and rendered shape; it runs explicitly in both workflows.
- **Baseline unchanged.** The audit does not score profiles yet; this is authoring support only.

## 14. Phase 3b step 3c: localized page copy (implemented)

- The contract now carries `labels`: an English default plus packs for all 14 studio languages
  (`ba`, `br`, `cv`, `de`, `el`, `es`, `fr`, `hy`, `it`, `ka`, `pt`, `ru`, `tt`). Wording follows
  the headings already shipped in each manual; any future language without a pack falls back to
  English.
- `labelsFor(topic)` merges English → language pack → `topic.labels`, so any page can override a
  string. `fillTemplate` resolves `{language}`, `{module}` and `{level}`.
- Every page-copy string now comes from the pack: formula, outcome, platform link, observation,
  CCQ, score, why, native, pronunciation, more examples, mistakes, connects, checklist, quiz,
  celebration, reset, pager, footer and back link. Labels are escaped before output.
- Studio readiness labels remain English UI chrome; only the rendered page is localized.
- `tests/test_labels.js` (10 tests) covers defaults, fallback, per-topic overrides, pack
  completeness, French/English rendering, escaping and missing values; it runs in both workflows.

## 15. Phase 3b step 3d: profile-aware scoring (implemented)

- The audit no longer applies one global minimum to every page. Each page is assigned the
  closest contract density by Jaccard similarity over section ids (`grammar-full` vs
  `grammar-compact`); a tie goes to the smaller profile. Vocabulary and communication pages are
  counted but not scored, because the contract places them outside the 11-section standard.
- Scoring uses the profile's required sections and its own minima: full 3 CCQ / 3 quiz /
  2 mistakes / 2 checklist; compact 1 quiz / 1 mistake / 2 checklist, no CCQ.
- The baseline now records `scoring`, `profile_minima`, `profiles` and `profile_scoring`.
  `--check-baseline` compares profile compliance and flags a drop as a regression.
- At the original 3-CCQ floor the result was 2,137 scored / 229 meets: full 1,754 (1 meet),
  compact 383 (228 meet). That exposed the CCQ gap resolved in §16.
- No page was edited; the numbers changed because the measurement changed.

## 16. Phase 3b step 3e: CCQ floor aligned to the documented standard

- `GRAMMAR_STANDARD.md` requires **2–4 CCQs**; 1,711 full pages ship 2. The studio floor was 3,
  so profile scoring flagged 1,741 pages for a rule the corpus never followed.
- `studio_minimums.ccq` and `grammar-full.minimums.ccq` are now **2**. Compact has no CCQ
  requirement. Nothing else changed.
- Effect: profile-scored meets **229 → 1,060 of 2,137 (49.6%)**. Full **1 → 832 of 1,754
  (47.4%)**; compact unchanged at 228 of 383.
- Remaining failures (before the memory-trick detector fix in §17): sections 734 (`memory-trick` 471, `observe` 233, `think-like` 210,
  `mistakes` 78, `checklist` 69, …), quiz 489, checklist 135, mistakes 107, CCQ 36.
- `tests/test_audit_profiles.py` now asserts full passes at 2 CCQs and fails at 1; the baseline
  was regenerated. No page was edited.

## 17. Phase 3b step 3f: memory trick implemented end-to-end

- The old detector was the single string `💡`, so CCQ headings counted as memory tricks. The
  contract now accepts `class="box memory"` **or** an `h2`/`h3` containing 💡 whose ancestors do
  not include `ccq-panel`/`quiz-panel`. The audit parses headings with an `HTMLParser`
  (`HeadingScan`), so the exclusion is structural, not language-specific.
- The studio renderer emits `<div class="box memory"><h3>{memoryTitle}</h3>…` between mistakes
  and connects. The model has `memoryTrick`; readiness checks it for `grammar-full` only; the
  studio form has a field; all 14 label packs have `memoryTitle`.
- Honest coverage: **429 pages (14.2%)** have a memory trick. The previous 1,759 (58.4%) was
  almost entirely CCQ headings. **1,695 full pages genuinely lack section 8.**
- Profile scoring therefore falls to **214 of 2,137 (10.0%)**: compact 205/355, full 9/1,782.
  This is a backlog signal, not a regression: those pages never had the section, the earlier
  detector just said they did.
- Tests: a 💡 heading inside a CCQ panel is not a memory trick; a 💡 heading in a box is; the full
  profile requires the field. Baseline regenerated. No page under `manuals/` was edited.

## 18. Phase 3b step 3g: per-language gap report

- `python3 scripts/audit_renderer.py --gaps` prints grammar compliance by language. The same data
  is stored under `gaps_by_lang` in the baseline, so it can be diffed between runs.
- Columns: pages, profile-scored, meets, fails, and the five largest gaps. `missing:` means the
  section is absent; `below:` means it is present but under the profile minimum. A page can fail
  several checks.

| lang | pages | meets | largest gaps |
|---|---:|---:|---|
| el | 101 | 101 | none |
| it | 106 | 98 | observe 8, think-like 8 |
| ru | 301 | 262 | observe 36, think-like 27, quiz below 18, ccq 18, mistakes 18 |
| fr | 1,101 | **1,101** | — **complete** |
| en | 269 | 247 | no lesson page fails; 22 non-lesson pages remain (see below) |
| de | 32 | 21 | checklist 11, observe 11, mistakes 10, think-like 10 |
| br | 22 | 0 | observe 22, rule 20, quiz below 19 |
| es | 37 | 31 | checklist/mistakes/observe/theme/think-like 6 each |
| pt | 35 | 31 | checklist/mistakes/observe/quiz/theme 4 each |
| ba | 26 | 21 | checklist below 3, checklist/mistakes/observe missing 2 |
| cv | 28 | 24 | checklist below 2, checklist/mistakes/observe missing 2 |
| hy | 27 | 22 | checklist below 3, checklist/mistakes/observe missing 2 |
| ka | 26 | 20 | checklist below 4, checklist/mistakes/observe missing 2 |
| tt | 26 | 22 | checklist below 2, checklist/mistakes/observe missing 2 |

- Highest leverage, in order: **think-like** on English (51) and French (1,041 memory hints); then
  **observe** on English (45) and Breton (22); then **quiz count** on French (328 below) and English
  (25).
- This is a read-only report. No page under `manuals/` was edited.

## 19. Greek memory-trick pilot (101 of 101 pages, complete)

- The final batch covers music and traditions, film and books, politeness types, CVs,
  conditionals, and the A1 meta page. Greek is now the first non-English manual at full
  compliance.
- Each block sits between mistakes and connects, uses the Greek label `💡 Μνημονικός κανόνας`,
  and its copy is a short compression of that page's existing rule — no new grammar claims.
- Greek moves from **0 to 101 meets**; no Greek page fails any scored section.
- Totals after the pilot: memory-trick coverage **530 (17.6%)**; profile meets **315 of 2,137**
  (full 110/1,782, compact 205/355).
- No Greek page remains. No other language was edited.

## 20. Italian memory-trick pilot (98 of 106 pages, complete)

- Ninety-eight scored pages now carry `box memory` with the Italian label `💡 Trucco mnemonico`:
  all of A1 and A2 (65 pages) plus 33 B1 pages covering the B1 grammar system and the B1 writing and
  topic pages (argumentative essay, summary, review, cover letter, book report, sustainable tourism,
  environment and climate, media and information, citizenship, work search and interview).
- Each block sits between mistakes and connects and compresses the page's existing rule.
- Italian moves from **0 to 98 meets**; **no scored page misses the memory trick** any more.
- Eight scored pages still miss `observe` and `think-like`. They are not memory gaps and need a
  separate content decision.
- Eight further compact B1 pages have no connect block and sit outside the scored set, so they carry
  no memory block either: `congiuntivo-presente`, `congiuntivo-imperfetto`, `periodo-ipotetico-3`,
  `discorso-indiretto`, `connettivi-testuali`, `forma-passiva-avanzata`, `gerundio-e-participio`,
  `pronomi-relativi-cui-chi`.
- Totals after this batch: memory-trick coverage **628 (20.8%)**; profile meets **413 of 2,137**
  (full 208/1,782, compact 205/355).

## 21. Russian memory-trick pilot (240 of 301 pages, complete)

- Twenty A1 pages now carry the Russian hint `💡 Как запомнить` inside a `box mint`, matching the 61
  Russian pages that already used that shape. Batch one covers alphabet sounds and core constructions
  (хотеть, идти/ехать, ходить/ездить, мочь/уметь, можно/нельзя/нужно, скучно/весело/интересно,
  меня зовут, нравиться/любить, у меня есть). Batch two covers the compound future, dative for age
  and addressee, days and months, numbers 1–100, the null copula, plural nouns, place and direction
  adverbs, first and second conjugation, and the irregular я-forms живу/пишу/пью/пою. Batch three
  covers negative pronouns (никто/ничто), ordinal numbers, word order, the imperative, the
  prepositional for place and aboutness, самый superlatives, был and the past tense, and vowel
  reduction. Batch four covers gender of nouns, the genitive after numbers and for possession,
  adjective agreement, и/а/но, потому что/так как, чтобы purpose, the comparative, and the
  instrumental for professions and company. Batch five covers demonstratives, polite requests,
  accusative direction, accusative objects (animate and inanimate), question words, clock time, and
  introductory words. Every A1 page that carries a rule box now has the hint. Batch six opens A2:
  impersonal verbs, dative with impersonal predicates, к/по, dative adjectives, hobby constructions,
  verbs of perception, prefixed motion verbs, должен/надо/приходится, and reported speech. Batch
  seven covers compound numerals and fractions, short participles, short adjectives, который,
  indefinite pronouns, весь/каждый/любой/сам, negative pronouns with prepositions, theme-rheme word
  order, and plural and third-person imperatives. Batch eight covers prepositional adjectives, the
  -у locative, superlative style choices, past-tense stem irregularities, genitive plural, genitive
  prepositions, genitive adjectives, numeral-adjective agreement, cause and result conjunctions, and
  чем-comparison. Batch nine covers substantivised adjectives, instrumental prepositions, instrumental
  adjectives, real and unreal conditionals, concession, aspect pairs, the aspect core choice, future
  aspect, imperative aspect, and past-tense aspect. Batch ten closes the A2 rule-box set: accusative
  adjectives, reflexive -ся verbs, time conjunctions, the plural case overview, A2 introductory
  phrases, and date and clock expressions. Batch eleven opens B1: impersonal short participles,
  particles же/ведь/даже/ли, numeral declension, the dative of evaluation, adverbial participles
  (imperfective and perfective), the adverbial-participle norm, active participles, and fractions.
  Batch twelve covers phraseological collocations, verb government, figurative motion verbs, prefix
  overview, verbs of thinking and speech, pronoun shift in reported speech, indirect questions with
  ли, short passive participles, себя/свой, and verbal nouns. Batch thirteen covers negative pronouns,
  relative pronouns, the passive with an instrumental agent, emphatic word order, polite requests,
  clarifying constructions, из-под/из-за, participle punctuation, partitive genitive, and syntactic
  synonymy. Batch fourteen covers coordinate conjunctions, abbreviations, explanatory clauses with
  что/чтобы, collective numerals, cause prepositions by aspect, purpose, condition, concession,
  comparative conjunctions, and passive participles. Batch fifteen closes B1: substantivisation,
  instrumental of time and path, repeated versus single actions, aspect in the infinitive, and
  introductory words for thought order and degrees of certainty. Batch sixteen opens B2: impersonal
  and indefinitely personal sentences, focusing particles, adverbial participles from motion verbs,
  official-style formulas, divergent verb government, IK-1 to IK-5 intonation, the final syntactic
  norm, distancing constructions, reported speech in rhetoric, and redundancy versus omission.
  Batch seventeen covers grammatical metaphor, modal words of argument, morphological stylistics of
  verbs, adjectives and nouns, evaluative syntax, numerals in business style, the semantic centre of
  word order, parenthesis punctuation, and deverbal prepositions. Batch eighteen covers denominal
  prepositions, asyndetic versus syndetic links, paragraph cohesion, diplomatic and academic syntax,
  comparative correlatives, counterfactual conditionals, participle and adverbial-participle syntax,
  adversative conjunctions, and concessive как бы ни / что бы ни. Batch nineteen closes B2: stylistic
  inversion and phrase rhythm, nominalisation, genitive noun chains, subject and object roles in
  complex sentences, reliability adverbs, and temporal coincidence. Batch twenty opens C1: academic
  hedging, spoken-word adaptation, ellipsis and lexical substitution, emphatic inversion, concessive
  argument order, inverted conditionals, bookish conjunctions, indirect politeness and euphemism, and
  modality for scientific hypotheses and philosophical certainty. Batch twenty-one covers risk-hedging
  modal verbs, nominalisations in journalistic rhythm, agent removal and distanced passive syntax,
  register switching, parenthetical marks in reviews, participles in impromptu speech, spoken exit
  strategies, extended metaphor, periodic sentence rhythm, and balanced tricolon. Batch twenty-two
  closes C1: academic-rhetorical synthesis, diplomatic subjunctive syntax, explanatory clauses with
  correlatives, spontaneous cohesion markers, theme and rheme packaging, authorial commentary,
  cleft constructions, and register-shading modifiers. Batch twenty-three opens C2: structural
  rotation, deontic modality in statutes, epistemic modality in philosophy, extraposed explanatory
  clauses, inverted conditionals in macroeconomics, literary allusion and subtext, litotes and double
  negation, higher-register morphological variants, parallelism and chiasmus, and dense legal
  nominalisation. Batch twenty-four closes C2: IK-6 and IK-7 intonation, official and legal syntax,
  Socratic dialogue, negotiation leverage, nested hypotheticals, semantic word-order shifts, inversion
  in literary prose, ironic framing, particle scope, and register transformation. Batch twenty-five
  closes the A1 set: the future tense, personal pronoun cases, любить versus нравиться, много/мало/
  сколько, plural formation, frequency adverbs, gender traps, the imperative, place prepositions, the
  prepositional case, adjective agreement, possessive pronouns, question words, polite хотел бы, and
  final devoicing. These 15 pages keep their existing "👁️ Обрати внимание" note and gain a second
  mint block with the `💡 Как запомнить` heading.
- The audit detector accepts the `💡` heading, so these pages count as memory-trick coverage even
  though the class is `mint`, not `memory`. This keeps the Russian manual visually consistent.
- Russian moves from **0 to 240 pages carrying the hint**, so no Russian page that requires a memory
  trick is without one. Meets stays at **225** because those 15 A1 pages still miss `observe`, `ccq`
  and `think-like`; 73 and 64 pages still miss `observe` and `think-like`, so Russian needs more than
  memory work.
- Totals after this batch: memory-trick coverage **868 (28.8%)**; profile meets **638 of 2,137**
  (full 433/1,782, compact 205/355).

## 22. English memory-trick pass (batch sixteen, English lessons complete)

- The Russian pilot finished first, so English is next: 215 of its 269 topic pages are
  `grammar-full` and lack the hint.
- English already had two competing shapes for this block: `box mint` on five pages and a plain
  `box` on five, both with the `&#128161; Memory trick` heading. Batch one standardises on
  `box mint`, placed after the mistakes block and before the connect box, matching `articles.html`.
- Batch one covers adjectives, adverbs of frequency, adverbs of manner, can/can't, countable and
  uncountable nouns, demonstratives, going to, have got, I'd like, and imperatives. Batch two covers
  was/were, prepositions of place, pronoun sets, question words, present simple versus continuous,
  there was/were, the verb be, word order, intensifiers, and like/love/hate.
- Each hint is a one-line compression of the page's existing rule box. No rule was changed and no
  new grammar claim was added.
- Meets rose by **4**, **7**, **12**, **12**, **20**, **23**, **20**, **27**, **0** and **21** across
  batches one to ten. B2 converts perfectly (47 of 47), B1 almost perfectly (43 of 47) and C1 at **0
  of 25**, because those levels differ in what they already carry. Level, not hint quality, decides
  conversion.
- Batch ten is the counter-example that proves the point. Measuring first showed that **21 A1 pages
  failed on `think-like` alone**, so one box each converted all 21 (139 → 160 meets). The same
  measurement showed **no page anywhere fails on `think-like` alone** outside those 21, so the
  remaining 95 think-like gaps cannot be closed section by section either.
- Batch three moves to A2 and covers twenty pages: as...as, comparatives and superlatives, could,
  defining relative clauses, do versus make, both/either/neither, purpose with to and for, the first
  conditional, future time clauses, must versus have to, how-questions, however/although/because/so,
  indefinite pronouns, infinitives versus gerunds, may and might, most and most of the, much/many/
  little/few, no longer and anymore, on time versus in time, and the past continuous.
- Batch four closes A2 with twenty-six pages: past participles (both sets), past perfect, past simple
  review, past simple versus past continuous, movement prepositions, the simple passive, present
  continuous for future arrangements, present perfect (form, just/already/yet, ever/never/for/since,
  and versus past simple), present simple versus continuous, the pronoun review, question forms,
  reported speech, the tense review, the second and zero conditionals, should, so/neither,
  too/enough, used to, get, go, and will versus going to.
- Batch five opens B1 with twenty pages: adjective + preposition, all/both/either/neither/none,
  another/other/others, the deeper article rules, graded intensifiers, can/could/be able to, the
  causative, sentence connectors, defining versus non-defining clauses, during/for/while,
  -ed/-ing adjectives, embedded questions, for/since/from, the future continuous, the future forms
  review, the future perfect, the obligation ladder, it is said that, linking words, and mixed
  conditionals.
- Batch six closes B1 with twenty-seven pages: past deduction modals, present deduction modals,
  modified comparatives, narrative tenses, needn’t versus didn’t need to, the passive across
  continuous, perfect, simple, future and modal forms, past perfect and past perfect continuous, past
  simple versus present perfect, phrasal verb patterns, present perfect simple versus continuous,
  question tags, reflexives, reported questions, statements and reporting verbs, the second and third
  conditionals, so/such, verb + preposition, verbs of the senses, past wh-questions, wish/if only, and
  would rather.
- Batch seven opens B2 with twenty pages: adverb position and types, alternatives to if, clauses of
  contrast/purpose/reason/result, cleft sentences, compound nouns, conditional inversion, the
  confusing-pairs guide, noun + preposition, discourse markers, distancing passives, ellipsis and
  substitution, formal versus informal register, fronting, the future forms, future in the past,
  generic pronouns, complex gerund and infinitive forms, the meanings of get, gradable versus extreme
  adjectives, and hedging.
- Batch eight closes B2 with twenty-seven pages: negative-adverbial inversion, it’s time, the
  mandative subjunctive, the master review, mixed conditionals, narrative tenses, nominalisation,
  adjective order, the semi-modal futures, participle clauses, passives with two objects, the past
  tense review, permission and prohibition, extended phrasal verb patterns, possessive time
  expressions, prefixes, the present tense review, reflexive versus reciprocal pronouns, relative
  clauses, reporting verbs with prepositions, rhetorical questions and parallelism, deduction, subject
  agreement, suffixes, used to versus would, verb patterns, and the -ever words.
- Batch nine closes C1 with twenty-five pages: advanced connectors, hedging and academic stance,
  passive and causative, punctuation mechanics, concession and proportion, modifier placement, clefts,
  cohesion and substitution, concessive conditionals, inversion in forecasting and argumentation,
  formulaic subjunctives, fronting and end weight, the mandative subjunctive in legislation, mixed
  conditionals, speculation and deduction, participle clauses, sentence variety, fronting with passive
  reporting, and theme/rheme packaging.
- **Batch nine added no meets.** All twenty-five C1 pages also lack `think-like`, `observe` and a quiz
  panel (0 of 25 have three or more quiz questions), so the hint was one of four missing pieces. The
  same holds for C2: all 19 lack `think-like`, 13 lack `observe` and 6 lack `connects`. C1/C2 cannot
  be closed by hints alone.
- Eleven A1 pages remain in the backlog: the `part-1` to `part-11` chapter-overview pages. They are
  chapter landing pages, so a memory trick there summarises a chapter rather than one rule; that is
  an editorial decision, not a mechanical one, and they are held back.
- Batch eleven adds the examples section to the seven A1 pages where it was the only gap (before and
  after + -ing, good/well, play/do/go, pronouns, too versus enough, infinitive versus -ing, who as
  subject and object): **7 pages, 7 meets**.
- Batch thirteen completes the remaining fifteen C1 pages the same way: **15 pages, 15 meets**. C1
  now converts **26 of 26** and needs no further work.
- Batch fourteen completes all nineteen C2 pages: a memory hint, an observe box, a native box, a third
  quiz question and, on six of them, a connects box. **19 pages, 19 meets.** C2 now converts **20 of
  20**.
- Batch fifteen completes all twenty-two A2 pages. The measured gap was narrower than the old notes
  said: eighteen needed `observe`, all twenty-two needed `think-like`, eighteen needed a third quiz
  question, two needed a formation table, one a `connects` box and fifteen a second `mistakes` item.
  **22 pages, 22 meets.** A2 now converts **22 of 22**.
- Batch sixteen completes the ten remaining A1 lesson pages (a formation table on nine, examples on
  six, an observe box on one, a native box on three, a memory hint on one, two mistakes on three and a
  concept-check panel on one) plus the four B1 pages that still failed. **14 pages, 14 meets.**
- Totals after batch sixteen: memory-trick coverage **1073 (35.6%)**; profile meets **871 of 2,137**
  (full 662/1,782, compact 209/355).
- **No English lesson page now fails the full profile.** The 22 English pages that still fail are all
  non-lesson: eleven `en-*` redirect stubs whose body is `<h1>Page Moved</h1>` (1.7 KB each), ten
  `part-*` chapter overviews that summarise units rather than teach a point, and the A1 hub `en.html`.
  They are catalogued as topics, so the audit scores them as if they were lessons. Until the contract
  distinguishes them, English meets will stay at 247 of 269 however much lesson work is done.
- Every level from A1 content to C2 is now closed except the pages listed below. The only memory-trick
  gaps left in English are the eleven A1 chapter-overview pages, which are held back deliberately.
- **No single-section batch remains.** Every other English gap sits on a page that is missing two or
  more sections, so the next gain has to come from completing whole pages rather than from repeating
  one section across many.
- Batch twelve is the first whole-page batch: ten C1 pages each received `observe`, `think-like` and a
  quiz, and **all ten converted** (167 → 177 meets). The C1 quiz panels existed but carried no
  `data-quiz` attribute and only two questions, so the audit had never counted them; each was given
  the attribute, a third question and its answer key.
- Cost per meet: a single-section batch writes one block per page and now converts nothing. A
  whole-page batch writes three blocks per page and converts every page. The second is cheaper per
  meet despite costing more per page.

## 23. French memory-trick pass (batch seventeen, B1 grammar started)

The French campaign began with measurement, and the measurement contradicted the older notes twice.
**No French page is boilerplate**: the `Voici un exemple clair` detector finds nothing anywhere in
`manuals/fr`, so the 200 B2 / 129 C1 / 121 C2 pages recorded as unwritten are in fact written lessons
that fail on one section. And that section is almost always the same one:

| Level | Failing pages | Missing memory trick | Other gaps |
|---|---:|---:|---|
| A1 | 186 | 134 | quiz below 134, CCQ 49, examples 24 |
| A2 | 202 | 202 | observe 10, connects 10, quiz 10 |
| B1 | 246 | 246 | none |
| B2 | 209 | 209 | quiz 2 |
| C1 | 129 | 129 | none |
| C2 | 121 | 121 | none |

So 1,041 of the 1,093 French failures are a single missing block, which makes the campaign a
one-block-per-page job with a 1:1 yield — the opposite of the English batch nine that wrote one
section per page and converted nothing, because there the section was not the one the profile
required.

Batch seventeen writes the first 60 of the 246 B1 grammar pages, in filename order, one
`box mint` "Astuce mémotechnique" each, placed before the mistakes block. Every trick states the
contrast the page teaches (bien que + subjonctif against même si + indicatif; c'est-à-dire against
autrement dit; the three levels of a réclamation) rather than restating the rule.

- **60 pages, 60 meets.** French meets 174 → 234; failing French pages 1,093 → 1,033.
- Totals after batch seventeen: memory-trick coverage **1,133 (37.8%)**; profile meets **931 of 2,137**
  (full 722/1,782, compact 209/355).
- Remaining French: 186 B1 grammar pages, then B1 communication and vocabulary, then the same
  single-block job across B2, C1, C2, A2 and A1.

### Batch eighteen — B1 grammar, pages 61 to 120

Sixty more B1 grammar pages, same one-block job, same filename order. These pages are almost all
professional-register topics (the conditionnel of engagement, the formules of a letter, the gérondif
of a workshop), so each trick had to compress a register rule rather than a morphology rule:

- `futur-simple-pour-prendre-des-engagements-fermes` — "Engagement écrit → futur simple. Intention
  immédiate → futur proche. Le futur simple ferme la porte aux excuses."
- `je-ne-saurais-trop-vous-remercier-pour` — "Litote : ne cherchez pas de négation, il n'y en a pas."
- `formules-epistolaires-pour-la-gestion-de-sinistre` — "Cinq éléments. Il en manque un, le dossier
  revient."

- **60 pages, 60 meets.** French meets 234 → 294; failing French pages 1,033 → 973.
- Totals: memory-trick coverage **1,193 (39.8%)**; profile meets **991 of 2,137** (full 782/1,782,
  compact 209/355).
- Remaining French: 126 B1 grammar pages, then B1 communication (10) and vocabulary (7), then B2 209,
  C1 129, C2 121, A2 202, A1 186.

### Batch nineteen — B1 grammar, pages 121 to 180

The third sixty. This slice is dominated by relative pronouns, the passif and the tense-choice
pages (passé composé against imparfait), so most tricks had to isolate one decision each:

- `pronoms-relatifs-complexes-qui-que-ou-dont` — "dont est obligatoire après un verbe construit avec
  de. C'est justement celui que les apprenants évitent."
- `passe-compose-avec-depuis-pendant-pour-le-parcours-pro` — "Depuis → présent ; pendant → durée
  bornée ; pour → durée à venir." The preposition chooses the tense, not the other way round.
- `parce-que-vs-grace-a-a-cause-de` — "Le signe du nom choisit sa préposition : grâce à positif,
  à cause de négatif, en raison de neutre."

- **60 pages, 60 meets.** French meets 294 → 354; failing French pages 973 → 913.
- Totals: memory-trick coverage **1,253 (41.8%)**; profile meets **1,051 of 2,137** (full 842/1,782,
  compact 209/355).
- B1 grammar: 180 of 246 done, 66 remaining — one more batch, then B1 grammar closes.

### Batch twenty — French B1 complete (246 grammar pages)

The last 66 B1 grammar pages, which closes the level. One correction to the plan: the seventeen B1
communication and vocabulary pages needed nothing. They already passed, with their own
"Astuce mnémonique" label, and were never part of the 246 failures — the batch was 66 pages, not 83.

This slice is the conditional and voice block (si + imparfait, si j'avais su, the passif across
procedures and traditions) plus the synthesis pages. Two tricks worth quoting, because they carry the
distinction the page exists for:

- `verbes-modaux-dobligation-dans-lurgence` — "Dans l'urgence, impératif ou présent, jamais le
  conditionnel : « il faudrait peut-être évacuer » laisse le doute, « évacuez » sauve."
- `vous-feriez-mieux-de-il-vaut-mieux` — "« Vous feriez mieux de » s'adresse à qui n'a pas encore agi ;
  « vous auriez mieux fait de » regarde le passé et reproche."

- **66 pages, 66 meets.** **French B1 is complete: 263 of 263 topic pages** (246 grammar, 10
  communication, 7 vocabulary).
- French meets 354 → 420; failing French pages 913 → 847.
- Totals: memory-trick coverage **1,319 (44.0%)**; profile meets **1,117 of 2,137** (full 908/1,782,
  compact 209/355).
- Remaining French: B2 209, C1 129, C2 121 (uniform one-block), A2 202, A1 186 (irregular).

### Batch twenty-one — C2 grammar, pages 1 to 60

C2 opened. The level's 137 pages split by module: 121 grammar pages each missing only the memory
trick, and the 16 communication and vocabulary pages already passing. The C2 material is rhetorical
and juridical rather than morphological, so the tricks had to name the mechanism:

- `grand-showcase-c2-...` — "Au niveau C2, les outils ne se voient pas. L'outil visible est un outil
  manqué."
- `formulations-passives-et-impersonnelles-desquive` — "Le passif d'esquive est pire que
  l'impersonnel : l'action est nommée, l'auteur disparaît."
- `controle-precis-de-la-portee-...` — "notamment ouvre la liste, exclusivement la ferme. Écrire
  notamment pour dire exclusivement laisse une extension que le texte ne voulait pas."

- **60 pages, 60 meets.** French meets 420 → 480; failing French pages 847 → 787.
- Totals: memory-trick coverage **1,379 (46.0%)**; profile meets **1,177 of 2,137** (full 968/1,782,
  compact 209/355).
- C2 grammar: 60 of 121 done, 61 remaining — one batch closes C2.

### Batch twenty-two — French C2 complete (121 grammar pages)

The last 61 C2 grammar pages, which closes the level. **French C2: 137 of 137 topic pages.**

This slice is the institutional and interactional half of C2 — procedure, protocol, the conduct of
meetings, legal drafting — where the trick has to name what a wording *does* rather than what it says:

- `syntaxe-de-maintien-de-lordre-du-jour-...` — "Tenir l'ordre du jour est un acte de procédure : le
  report doit être vérifiable (une séance, une heure), sinon il devient un enterrement."
- `nuances-juridiques-des-contrats-de-sponsoring-de-prestige` — "Le sponsoring achète une visibilité,
  le mécénat la refuse. Confondre les deux, c'est préparer une requalification fiscale."
- `principe-du-poids-final-...` — "La fin de phrase porte l'information décisive : le lecteur retient
  la dernière position."

- **61 pages, 61 meets.** **French C2 complete at 137 of 137.**
- French meets 480 → 541; failing French pages 787 → 726.
- Totals: memory-trick coverage **1,440 (48.0%)**; profile meets **1,238 of 2,137** (full 1,029/1,782,
  compact 209/355).
- French closed levels: **B1 (263), C2 (137)**. Remaining: C1 129, B2 209, A2 202, A1 186.

### Batch twenty-three — C1 grammar, pages 1 to 65

C1 measured clean before writing: 129 failing pages, all grammar, every one missing only the memory
trick. No module split to correct this time.

The slice is dominated by inversion — after negatives, in hypotheticals, in literary prose — plus the
register pages and the nominalisation pair. Inversion tricks had to name the constraint that makes it
legal:

- `inversion-du-sujet-et-anteposition-de-ladjectif-ou-du-participe` — "Les adjectifs courts et
  fréquents s'antéposent, les relationnels (budgétaire, réglementaire) jamais : l'antéposition n'est
  pas une liberté."
- `inversion-du-sujet-apres-les-adverbes-de-tete-a-peine-peut-etre-aussi` — "Aussi en tête ne veut
  pas dire « également » mais « c'est pourquoi » : faux ami redoutable, car la phrase garde un sens
  plausible si l'on se trompe."
- `inversion-conditionnelle-de-refutation` — "La réfutation la plus élégante est celle qui donne
  raison."

- **65 pages, 65 meets.** French meets 541 → 606; failing French pages 726 → 661.
- Totals: memory-trick coverage **1,505 (50.2%)**; profile meets **1,303 of 2,137** (full 1,094/1,782,
  compact 209/355).
- C1 grammar: 65 of 129 done, 64 remaining — one batch closes C1.

### Batch twenty-four — French C1 complete (129 grammar pages)

The last 64 C1 grammar pages, which closes the level. **French C1: 144 of 144 topic pages.**

This slice is the subjunctive block (concessive, normative, courtesy) plus the participial and the
nominalisation-stylistics pages. Two tricks that carry the distinction the page exists for:

- `propositions-adverbiales-de-concession` — "bien que et quoique concèdent un fait reconnu
  (subjonctif) ; alors que et même si présentent un fait constaté ou hypothétique (indicatif). Le mode
  dit si le fait est admis."
- `tournures-passives-et-factitives-faire-infinitif` — "La direction ne révise pas, elle fait
  réviser. C'est ainsi qu'on désigne le responsable sans le nommer."

- **64 pages, 64 meets.** **French C1 complete at 144 of 144.**
- French meets 606 → 670; failing French pages 661 → 597.
- Totals: memory-trick coverage **1,569 (52.3%)**; profile meets **1,367 of 2,137** (full 1,158/1,782,
  compact 209/355).
- French closed levels: **B1 (263), C1 (144), C2 (137)** — 544 of 1,101 pages. Remaining: B2 209,
  A2 202, A1 186.

### Batch twenty-five — B2 grammar, pages 1 to 60

B2 measured clean like C1: 209 failing pages, all grammar, all missing only the memory trick.

The slice is the conditionnel block — press conditionnel, negotiation conditionnel, mixed conditionnel,
past conditionnel — plus the connector families, which is where B2 actually gets hard: the connectors
are near-synonyms that differ in what they do to the argument.

- `connecteurs-de-contraste-tandis-que-x-est-vrai-y-demeure` — "Tandis que juxtapose, en revanche
  oppose, or renverse : ils ne contrastent pas, ils hiérarchisent."
- `connecteurs-dhypothese-au-cas-ou-a-moins-que-a-supposer-que` — "Le connecteur impose le mode :
  au cas où → conditionnel, à supposer que → subjonctif."
- `conditionnel-dinformation-non-confirmee-dans-les-depeches-de-presse` — "Le conditionnel de presse
  ne dit ni futur ni hypothèse : il dit « nous rapportons sans garantir »."

- **60 pages, 60 meets.** French meets 670 → 730; failing French pages 597 → 537.
- Totals: memory-trick coverage **1,629 (54.3%)**; profile meets **1,427 of 2,137** (full 1,218/1,782,
  compact 209/355).
- B2 grammar: 60 of 209 done, 149 remaining.

### Batch twenty-six — B2 grammar, pages 61 to 110

Fifty pages: the pragmatic formulas — politeness, alignment, de-escalation, hedging, time-buying — plus
the gerund and participle block and the legal-obligation modals.

The formulas needed tricks about *order*, because order is the whole content:

- `formules-de-desamorcage-…` — "Reconnaître l'émotion, puis répondre. Inverser l'ordre est lu comme
  un refus d'entendre, quelle que soit la qualité de la réponse."
- `formules-de-la-litote-francaise` — "La litote dit moins et fait entendre plus : c'est l'auditeur qui
  conclut, donc qui s'en persuade."
- `modaux-dobligation-legale-etre-tenu-de-sous-peine-de` — "Une obligation légale complète a trois
  éléments : l'obligation, le destinataire, la sanction."

- **50 pages, 50 meets.** French meets 730 → 780; failing French pages 537 → 488.
- Totals: memory-trick coverage **1,679 (56.0%)**; profile meets **1,476 of 2,137** (full 1,267/1,782,
  compact 209/355).
- B2 grammar: 110 of 209 done, 99 remaining.

### Batch twenty-seven — B2 grammar, pages 111 to 160

Fifty pages, and the densest grammatical slice of the level: the passive family (state, chancellery,
distancing, objective presentation), the participle/adjective-verbal distinction, the relative and
demonstrative pronouns, and the subjunctive/mode pages.

The distinction that repeats across this slice is *function*, not form:

- `passif-a-valeur-detat` — "État (la zone est classée) contre événement (la zone a été classée) : la
  description emploie l'état, le récit emploie l'événement."
- `participes-presents-et-adjectifs-descriptifs` — "Participe présent = action, invariable ; adjectif
  verbal = qualité, accordé."
- `propositions-subordonnees-de-condition-et-dhypothese-delicate` — "Jamais de conditionnel après si.
  Au cas où, lui, appelle le conditionnel — c'est le seul endroit où il vit."

- **50 pages, 50 meets.** French meets 780 → 830; failing French pages 488 → 439.
- Totals: memory-trick coverage **1,729 (57.7%)**; profile meets **1,525 of 2,137** (full 1,316/1,782,
  compact 209/355).
- B2 grammar: 160 of 209 done, 49 remaining — one batch closes B2.

### Batch twenty-eight — French B2 complete (209 grammar pages)

The last 49 B2 pages, which closes the level. **French B2: 225 of 225 topic pages.**

This slice is the subjunctive at full extension (concession, purpose, fear, wish, impersonal regulation)
plus the refutation and negotiation formulas and the advanced statistics/trend vocabulary.

Two pages did **not** close on tricks alone, and the measure caught it: `exprimer-la-necessite-et-l-
urgence-…` and `noms-de-la-sante-emotionnelle-et-du-soutien` each carried a single exercise item
against a contract minimum of three. Both were given two further items (data-quiz, score and print key
updated together). Note for future batches: `data-quiz` occurs twice per page — the CCQ panel carries it
too — so a naive first-match replace lands in the wrong panel and silently changes the CCQ count.

- **49 pages, 49 meets.** **French B2 complete at 225 of 225.**
- French meets 830 → 879; failing French pages 439 → 390.
- Totals: memory-trick coverage **1,778 (59.1%)**; profile meets **1,576 of 2,137** (full 1,367/1,782,
  compact 209/355).
- French closed levels: **B1 (263), B2 (225), C1 (144), C2 (137) — 769 of 1,101 pages.** Remaining: A2
  202, A1 186.

### Batch twenty-nine — A2 grammar, first 35 pages (tricks plus quiz items)

A2 measured differently from the upper levels and the measurement changed the plan: **every A2 page
carried a single exercise item against a minimum of three.** So each page needed a memory trick *and*
two further quiz items — 35 tricks and 70 items in this batch.

Both writing traps bit on the first attempt and both are now recorded in `AGENTS.md`:

1. `data-quiz` occurs on the CCQ panel as well as the quiz panel — scope edits from
   `<div class="quiz-panel"`.
2. Slicing the panel at the string `celebration-msg` cuts the `<p class="` tag in half and produces
   broken markup. Slice at `<p class="celebration-msg"`.

After the fix, all 35 pages verify structurally: 3 qitems = 3 `data-quiz` entries = score `/ 3` = print
key `/ 3`, no stray tags.

- **35 pages, 35 meets.** French meets 879 → 914; failing French pages 390 → 355.
- Totals: memory-trick coverage **1,813 (60.2%)**; profile meets **1,611 of 2,137** (full 1,402/1,782,
  compact 209/355).
- A2: 57 of 224 done, 167 remaining.

### Batch thirty — A2 grammar, pages 36 to 70

Thirty-five pages: the service-and-repair formulas (lost object, missed connection, faulty shower, card
opposition, minibar dispute) and the modal/imperative block.

The formulas here are *procedures*, so the tricks fix the order of moves: complain, locate, describe,
then ask for the remedy. The modal pages needed the criterion instead: `pouvoir` = capacité ou
permission, `devoir` = obligation, and at the conditional `devrais` = conseil.

The script that writes these batches now reads the existing answers from `data-quiz` rather than assuming
a single item at index 0, and asserts that no `<p class="` fragment survives the panel slice.

- **35 pages, 35 meets.** French meets 914 → 949; failing French pages 355 → 318.
- Totals: memory-trick coverage **1,848 (61.4%)**; profile meets **1,646 of 2,137** (full 1,437/1,782,
  compact 209/355).
- A2: 92 of 224 done, 132 remaining (122 uniform pages, then 10 that also lack panels).

### Batch thirty-one — A2 grammar, pages 71 to 105

Thirty-five pages, and this slice is where A2 stops being phrasebook and starts being grammar: the
superlative, the relative pronouns, the gérondif, the partitive/quantity split, and the synthesis pages
that recombine everything.

The synthesis pages needed tricks that name the *skeleton* rather than a rule, because their content is
already a list:

- `structure-dun-court-texte-explicatif` — "Fait, cause, conséquence, exemple, conclusion : chaque
  mouvement est signalé par un connecteur."
- `synthese-des-demandes-polies-des-reclamations-…` — "Une réclamation suit l'ordre constat, conséquence,
  demande : on expose avant de demander."

- **35 pages, 35 meets.** French meets 949 → 984; failing French pages 318 → 283.
- Totals: memory-trick coverage **1,883 (62.6%)**; profile meets **1,681 of 2,137** (full 1,472/1,782,
  compact 209/355).
- A2: 127 of 224 done, 97 remaining (87 uniform pages, then 10 that also lack panels).

### Batch thirty-two — A2 grammar, pages 106 to 140

Thirty-five pages: the service-counter exchanges (separate bill, late checkout, delay enquiry, prescription),
the formation pages (imparfait, adverbs in -ment, gérondif, passive), and the first taste of hypothesis.

The formation pages are the ones where a trick earns its place, because the rule is mechanical but the
exceptions are not:

- `formation-des-adverbes-…` — "Féminin de l'adjectif + -ment ; -ent devient -emment, -ant devient -amment."
- `formation-de-limparfait` — "Radical de nous + -ais… ; -ions et -iez gardent deux i à l'écrit."

- **35 pages, 35 meets.** French meets 984 → 1,019; failing French pages 283 → 248.
- Totals: memory-trick coverage **1,918 (63.7%)**; profile meets **1,716 of 2,137** (full 1,507/1,782,
  compact 209/355).
- A2: 162 of 224 done, 62 remaining (52 uniform pages, then 10 that also lack panels).

### Batch thirty-three — A2 grammar, pages 141 to 175

Thirty-five pages, mostly *asking*: formal inversion, permission, appointment slots, country prepositions,
the pronouns `en`, `y` and `on`, and the relative pronouns in their simplest form.

The question pages converge on one habit, which is what the tricks teach:

- `questions-formelles-inversees` — "Verbe + trait d'union + pronom sujet ; au passé composé l'auxiliaire
  s'inverse ; un -t- s'intercale devant il, elle, on."
- `pronom-y-…` — "y remplace un lieu ou une chose en à ; pour une personne, on emploie lui / leur."

- **35 pages, 35 meets.** French meets 1,019 → 1,054; failing French pages 248 → 213.
- Totals: memory-trick coverage **1,953 (64.9%)**; profile meets **1,751 of 2,137** (full 1,542/1,782,
  compact 209/355).
- A2: 197 of 224 done, 27 remaining (17 uniform pages, then 10 that also lack panels).

### Batch thirty-four — last 17 uniform A2 pages

The uniform A2 pages are done. This slice was the verb block: auxiliaries, pronominal verbs of sensation
and reciprocity, irregular futures, impersonal weather, and the verbs of project with their two
constructions.

Two pages earned a trick by distinguishing verbs that look interchangeable:

- `verbes-de-defaut-et-de-probleme-…` — "ne pas fonctionner (panne), manquer (absence), être cassé (bris),
  être abîmé (détérioration) : chaque verbe dit un défaut différent."
- `verbes-suivis-de-linfinitif-…` — "Infinitif direct pour espérer, compter, vouloir ; de + infinitif pour
  envisager, prévoir, essayer."

- **17 pages, 17 meets.** French meets 1,054 → 1,071; failing French pages 213 → 196.
- Totals: memory-trick coverage **1,970 (65.5%)**; profile meets **1,768 of 2,137** (full 1,559/1,782,
  compact 209/355).
- A2: 214 of 224 done. **10 pages remain**, and they are not uniform: each lacks `observe`, `connects`
  and the quiz panel entirely.

### Batch thirty-five — the ten A2 pages with missing sections

Ten A2 pages were not uniform: they had theme, examples, CCQ, rule, think-like, mistakes and checklist,
but no `observe`, no memory trick, no `connects` and no quiz panel at all. They are the ten oldest A2
topics — `le-futur-simple`, `limparfait-de-lindicatif`, `passe-compose-vs-imparfait`, `les-pronoms-en-et-y`
and their neighbours.

Each received three blocks built from its own content rather than from prose I invented:

- the **observe** block quotes the page's own formation table ("Observez le tableau : « Si tu veux, on
  part. » · « S'il pleut, nous resterons. » · « Si tu peux, appelle-moi. »").
- the **trick** states the operative rule in one line.
- the **connects** block links two sibling A2 pages, with labels taken from those pages' own `<h1>`.
- the **quiz** panel holds three items, each with two options and an explanation.

**One trap worth recording.** `observe` is detected by a literal `👀` anywhere in the file, *not* by a
decoded heading, so writing the HTML entity `&#128064;` silently fails the section check even though the
page renders correctly. The memory trick, by contrast, is matched on the decoded heading text, so
`&#128161;` works there. Both now use the literal emoji in these ten pages.

- **10 pages, 10 meets. A2 is complete: 202 of 202.**
- French meets 905 → 915; failing French pages 196 → 186, all of them A1.
- Totals: memory-trick coverage **1,980**; `observe` **2,152**; profile meets **1,778 of 2,137**
  (full 1,569/1,782, compact 209/355).

### Corrected denominators

The per-level counts used in earlier notes were inflated. The grammar topic totals are A1 194, A2 202,
B1 246, B2 209, C1 129, C2 121 — which sums to the 1,101 French pages the audit scores. A2 was described
as "224" and A1 as "274"; both were wrong, and A2 closed at 202 of 202 rather than 224.

### Batch thirty-six — A1 measured, then pages 1 to 35

A1 was the unknown, so this batch began with a measurement pass rather than with writing. Of the 186
failing A1 pages, the shapes split cleanly in two:

| shape | pages |
|---|---:|
| trick missing, quiz 1 item, CCQ present | **134** |
| no CCQ panel at all (plus assorted missing sections) | **52** |

The 134 are the same shape A2 had, so the existing writer applies unchanged. The 52 are structural: they
need a CCQ panel built from scratch, and between them also lack `examples` (24), `connects` (10),
`observe` (5), `rule` (6) and `mistakes` (4). Those get their own approach later.

This batch takes the first 35 of the 134. A1 tricks stay in A1 language: short, concrete, one decision
each — "Après être, pas d'article ; après c'est, l'article revient", "Devant une voyelle, ma devient mon".

- **35 pages, 35 meets.** French meets 915 → 950; failing French pages 186 → 151.
- Totals: memory-trick coverage **2,015 (67.1%)**; profile meets **1,813 of 2,137** (full 1,604/1,782,
  compact 209/355).
- A1: 43 of 194 done, 151 remaining (99 uniform, then the 52 structural).

### Batch thirty-seven — A1 pages 36 to 70

The A1 service formulas: asking the way, ordering, asking permission, offering help, hotel departure, the
bill. Then the first grammar: `être`, the partitive with `faire`, `il y a`, the imperative, and the two
past-time indicators.

A1 tricks stay short and decision-shaped: "Sport : jouer à ; instrument : jouer de — ne jamais mélanger",
"le + jour = habitude, sans article = prochain jour", "Devant une ville : à ; pays masculin : au."

- **35 pages, 35 meets.** French meets 950 → 985; failing French pages 151 → 116.
- Totals: memory-trick coverage **2,050 (68.2%)**; profile meets **1,848 of 2,137** (full 1,639/1,782,
  compact 209/355).
- A1: 78 of 194 done, 116 remaining (64 uniform, then the 52 structural).

### Batch thirty-eight — A1 pages 71 to 105

The plural of nouns, numbers to a hundred, `faire` with activities, the first passé composé (avoir, then
être, then the irregular participles by family), the relative pronouns, and the way-finding formulas.

The irregular participles are the clearest case for a family-based trick, because they are pure memory:

- `passe-compose-verbes-irreguliers-courants` — "-u (bu, vu, lu, su), -is (pris, mis), -it (dit, écrit,
  fait)."

And the agreement rule gets one contrast instead of two rules: with avoir the participle ignores the
subject, with être it follows it in gender and number.

- **35 pages, 35 meets.** French meets 985 → 1,020; failing French pages 116 → 81.
- Totals: memory-trick coverage **2,085 (69.4%)**; profile meets **1,883 of 2,137** (full 1,674/1,782,
  compact 209/355).
- A1: 113 of 194 done, 81 remaining (29 uniform, then the 52 structural). The structural group is now
  the bulk of what is left.

### Batch thirty-nine — last twenty-nine uniform A1 pages

The core A1 grammar, now all covered: `être` (twice, from two angles), `s'appeler`, the first-group
`-er` verbs with the `-ger` exception, pronominal verbs, the subjunctive, the superlative, opinion verbs,
and the three syntheses.

Two tricks worth quoting because they compress a rule into a single check:

- `verbes-en-er-groupe-1-au-present` — "Les verbes en -ger gardent un e devant a et o : nous mangeons,
  je mangeais."
- `traiter comme / dans` — "comme + métier sans article ; dans + lieu avec article."

- **29 pages, 29 meets. The uniform A1 group is complete.**
- French meets 1,020 → 1,049; failing French pages 81 → **52 — and those 52 are exactly the structural
  group**, so nothing routine is left in French.
- Totals: memory-trick coverage **2,114 (70.4%)**; profile meets **1,912 of 2,137** (full 1,703/1,782,
  compact 209/355).
- A1: 142 of 194 done. The remaining 52 have no CCQ panel at all.

### Batch forty — CCQ panels built from scratch, eleven pages

The last group of French pages is not trick-and-quiz work. These pages come from an **older template** with
no `<section id>` at all: they carry rule, examples, memory trick, mistakes, checklist and a quiz panel,
but **no CCQ panel whatsoever**, so `item_count` returns `None` and the section check fails outright.

This batch is a **pilot that grew into a sub-group**. Five pages were written first to prove the panel
markup against the audit — `aller`, `articles-partitifs`, `articles`, `avoir`, `ce-cet-cette-ces` — and the
five went from failing to meeting with no other change. The remaining six pages of the same shape
(`heure`, `imperatif`, `je-voudrais`, `verbes-ir`, `verbes-re`, `vouloir-infinitif`) followed.

The panel is the compliant markup, byte-for-byte: `<section id="ccq">` wrapping `<div class="ccq-panel"
data-quiz='[…]'>` with a `print-key`, an `<h3>💡 Vérifiez votre compréhension (CCQ)</h3>` head, and two
`qitem`s of two options each. It is inserted before the rule box (or before `mistakes` where a page has no
rule box), which is where the contract puts it.

The CCQ questions are deliberately different in kind from the quiz items already on these pages: the quiz
tests production ("Je ___ au cinéma"), the CCQ tests understanding ("Peut-on employer aller seul pour
exprimer le futur ?"). Each explains itself.

- **11 pages, 11 meets.** French meets 1,049 → 1,060; failing French pages 52 → 41.
- Totals: profile meets **1,923 of 2,137** (full 1,714/1,782, compact 209/355); CCQ coverage 1,743.
- **38 French pages still have no CCQ panel**; 41 fail in total, the difference being pages that miss
  other sections too.

### Batch forty-one — examples and CCQ on twenty-one pages

Twenty-one legacy pages lacked exactly the same two things: the `examples` block and the CCQ panel. Both
were written from the page's own table, so the examples illustrate the rule already on the page rather
than introducing new material — `adverbes-frequence` gets "Je vais souvent au cinéma / Il ne fume jamais /
Nous mangeons souvent ensemble", which are the table's own three frequency rows.

**A trap worth recording: adding sections can raise the bar.** Six of these pages had only **one**
`mflip`, and while they were missing `examples` and `ccq` their closest profile was the lighter one, which
does not require two mistake flips. The moment the two blocks landed, the pages moved to `grammar-full`,
which demands `mistakes >= 2` — and six pages that had just been given their missing sections *still*
failed, on a requirement that had been invisible a minute earlier. Each got a second genuine error pair
(`Elle est petite et font` → `mais forte`, `ils faisent` → `ils font`, `j'ai lisé` → `j'ai lu`, and so on).

The lesson for the remaining pages: measure the profile **after** the insert, not before.

- **21 pages, 21 meets.** French meets 1,060 → 1,081; failing French pages 41 → 20.
- Totals: profile meets **1,944 of 2,137** (full 1,735/1,782, compact 209/355); `examples` coverage 1,972,
  CCQ 1,764.
- 17 French pages still lack a CCQ panel.

### Batch forty-two — French complete, twenty pages

The last twenty. Every remaining gap was written in one pass: CCQ panels on seventeen, `connects` on ten,
`observe` on six, `examples` on three, `rule` on seven, `think-like` on one, and mistake pairs on the three
pages that still had fewer than two flips.

**`rule` is not a rule box.** The contract detects the rule section by `class="table-wrap"` or `<table`,
not by the "Règle :" paragraph. Seven pages carried a perfectly good prose rule and still counted as
missing the section, because what they lacked was the **formation table**. Adding a two-to-four row table
to each closed all seven. Worth remembering: the section named `rule` means *the table*, and a page can
say the rule in words while failing the check.

The tables written here are the pages' own material in tabular form — the three registers of question
formation, `il est` versus `c'est` with and without the article, COD against COI by pronoun, the
`sur/sous/dans/entre` set, and `à/en/au/aux` for towns and countries.

- **20 pages, 20 meets.** French meets 1,081 → **1,101 of 1,101 — zero failures.**
- Totals: profile meets **1,964 of 2,137**; `rule` coverage 2,291, CCQ 1,781.
- French is now the second fully complete language after English, and the first with the full
  eleven-section grammar shape enforced throughout.

### Batch forty-three — Russian: observe and think-like on thirty-seven pages

The census put 76 of the 173 remaining failures in Russian, and the largest single group was 37 pages
missing exactly `observe` and `think-like`.

**A near miss worth recording.** Those pages carry `<div class="box mint"><h3>&#128065;&#65039; Обрати
внимание</h3>` — an eye emoji and a prompt to notice something. It looked like an entity-encoding bug, so
the first move was to make the audit decode HTML entities before matching sections. That fix is real and
worth keeping — `&#128064;` (👀) now matches where it previously did not — but it changed nothing here,
because `&#128065;` is 👁 (one eye) and the block is "Обрати внимание" (*pay attention*), a tip, not a
guided-observation prompt. The audit was right to call the section missing. The pages needed the section,
not an encoding repair. Checking the codepoint before rewriting sixty pages is what prevented a wrong fix.

Each page then got a genuine `👀 Что вы замечаете?` box built from its own table — the two-form contrast in
`chislitelnye-i-padezh` ("1 кни́га, 2 кни́ги, 5 книг"), the two "can"s in `moch-i-umet`, the three
question intonations in `intonatsiya` — plus a `💭 Думайте как носитель языка` box contrasting Russian with
the English habit, and a second checklist item, since the compact profile requires two.

- **37 pages, 37 meets.** Russian meets 225 → 262; Russian failures 76 → 39.
- Totals: profile meets **2,001 of 2,137**; `observe` coverage 2,195, `think-like` 2,272.
- Every word of the new Russian text also occurs elsewhere in the Russian corpus (checked after
  normalising the stress accents).
