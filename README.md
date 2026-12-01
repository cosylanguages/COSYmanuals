# COSYmanuals

**COSYmanuals** is the open language-library surface of the COSYlanguages ecosystem: grammar, vocabulary and communication manuals, teacher guides, student workbooks, speaking-club materials and offline print booklets.

The project is built for **teen and adult learners** who want a language-learning journey that feels interesting, useful and human. Lessons are **monolingual**: the target language is used to explain the target language, in the way children acquire a language, adapted for older learners. The tone is cosy, friendly and non-discriminatory. Teachers are language lovers too; the material should give them something worth teaching from, not a script to read aloud.

## The three products

| Product | Where it lives | What this repository provides |
|---|---|---|
| **Language learning & teaching** | `manuals/`, `curriculums/`, `teacher-guides/`, `student-workbooks/` | CEFR-level manuals, topic lessons, teacher notes, print and PDF booklets. |
| **Speaking clubs** | `marathons/`, communication manuals | 30-day speaking marathons, conversation frames, discussion prompts and fluency routines for clubs, language maintenance and life abroad. |
| **COSYmagazine** | COSYlanguages ecosystem | Language-learning reference material and editorial-ready explainers; the magazine itself is published outside this repository. |

## Current coverage

Counts are topic pages that are written and in git (not placeholders). They come from `catalog/pages.json`; run `python3 scripts/build_catalog.py` after content changes.

| Language | Levels with written topics | Topic pages | Notes |
|---|---|---:|---|
| English (`en`) | A1–C2 | 557 | Reference implementation for tone and page shape. |
| French (`fr`) | A1–C2 | 1,268 | Complete six-level library. |
| Russian (`ru`) | A1–C2 | 427 | Complete six-level library. |
| Italian (`it`) | A1–B1 | 152 | A1, A2 and part of B1. |
| Greek (`el`) | A1–A2 | 145 | A1 and A2. |
| German (`de`) | A1–A2 | 62 | A1 and A2. |
| Spanish (`es`) | A1–A2 | 66 | A1 and A2. |
| Portuguese (`pt`) | A1–A2 | 64 | A1 and A2. |
| Breton (`br`) | A1–A2 | 45 | A1 and A2. |
| Chuvash (`cv`) | A1–A2 | 41 | A1 and A2. |
| Armenian (`hy`) | A1–A2 | 40 | A1 and A2. |
| Bashkir (`ba`) | A1–A2 | 39 | A1 and A2. |
| Georgian (`ka`) | A1–A2 | 39 | A1 and A2. |
| Tatar (`tt`) | A1–A2 | 53 | A1 and A2. |

Pages that are not part of the public lesson surface (print booklets, teacher-access and admin pages) carry `noindex`; the catalog records their status. No topic lesson is boilerplate: the `Voici un exemple clair` detector returns zero across all manuals. A small set of mixed-language `general/` track pages remains quarantined behind a review banner and `noindex` until a native speaker rewrites them.

## Open content and privacy

> **Decision: all manuals in this repository are open.** Every page is readable without login. Nothing here is a paid product yet. Do not put anything in this repository that must stay private: secrets, personal data, learner records, or material you do not have the right to publish.

- The public catalog is `catalog/pages.json` (columns + rows) plus `catalog/summary.json` and `catalog/COVERAGE.md`.
- Full lesson text lives in git under `manuals/`. There is no gated body text in the live site.
- The Supabase publishing scripts and the `manual_content` table are **legacy, inactive tooling** kept for a possible future paid tier. Do not treat them as the current content source.
- Print booklets contain teacher-facing answer keys. Treat a printed booklet as a teacher edition, not as a student worksheet.
- Report a security or privacy problem through GitHub Security Advisories; see `SECURITY.md`.

## Local workflow

Requirements: Python 3.11+ and Node.js 22+. Install the pinned Node tooling with `npm ci`; Playwright/Chromium is only needed for browser and PDF checks (`npx playwright install chromium`).

```bash
# 0. Install pinned Node dependencies
npm ci

# 1. Regenerate the catalog after adding or moving pages
python3 scripts/build_catalog.py

# 2. Run the fast checks used by CI
python3 scripts/build_catalog.py --check
python3 scripts/audit_renderer.py --check-baseline
python3 tests/test_quiz_balance.py
python3 scripts/add_page_metadata.py --check
python3 scripts/add_sri.py --check
python3 scripts/vendor_ecosystem_strip.py --check
python3 scripts/build_language_hubs.py --check
node --test
node scripts/validate-catalog.mjs
node scripts/check-internal-links.mjs --strict manuals

# 3. Rebuild print booklets and PDFs when lesson content changes
node scripts/build_print_booklets.mjs
node scripts/build_manual_pdfs.mjs

# 4. Add metadata and SRI to newly generated pages
python3 scripts/add_page_metadata.py --apply
python3 scripts/add_sri.py --apply
python3 scripts/vendor_ecosystem_strip.py --apply
```

Language home pages (`manuals/<lang>/index.html`) are generated from the catalog by `scripts/build_language_hubs.py`; edit the script, not the page. `python3 scripts/shuffle_quiz_keys.py --check` verifies that every quiz key is in range and that answer positions are shuffled; `--report` refreshes `catalog/quiz_shortages.json`, the queue of panels with fewer than three questions.

## Directory map

```text
/catalog/                  # Generated page catalog: pages.json, summary.json, COVERAGE.md, quiz queue
/config/                   # Section contract and renderer baseline
/curriculums/              # Read-only pointers to canonical COSYplatform curricula
/data/                     # Shared grammar/vocabulary reference data
/docs/                     # Architecture, audits, migration notes and decisions
/library/                  # One-shell library browser over the manuals
/manuals/<lang>/index.html # Generated language home: tracks, levels and start link
/manuals/                  # Language-first manuals: <lang>/<module>/<level>/topics/*.html
/marathons/                # Speaking-club and 30-day marathon material
/scripts/                  # Builders, auditors, generators and checkers
/shared/                   # Design tokens, styles, studio preview and templates
/student-workbooks/        # Printable student material
/teacher-guides/           # Pedagogical notes and lesson pacing
/tests/                    # Node and Python test harnesses
```

Manual URLs are language-first: `manuals/<lang>/<module>/<level>/topics/<slug>.html`. Do not re-root content to `manuals/<skill>/...`; relative asset depth and COSYplatform deep links depend on the language-first shape. See `docs/LIBRARY_ARCHITECTURE.md` before structural changes.

## Ecosystem

- [COSYplatform](https://cosyplatform.com) — interactive courses, canonical curricula and live lessons.
- [COSYlanguages](https://cosylanguages.github.io/COSYlanguages/) — ecosystem catalog and authentication hub.
- [COSYdata](https://cosylanguages.github.io/COSYdata/) — vocabulary, phonetics and static linguistic data.
- [COSYgames](https://cosylanguages.github.io/COSYgames/) — games and practice quizzes.
- [COSYtools](https://cosylanguages.github.io/COSYtools/) — dictionaries, conjugation and phonetic tools.

Curriculum and vocabulary files under `curriculums/` and the master vocabulary dataset are **read-only mirrors**. Propose changes in the canonical source repository; see `CANON_SOURCE_OF_TRUTH.md`.

## Contributing and ownership

Read `CONTRIBUTING.md` before changing lessons. In short: keep pages monolingual, keep the eleven-section lesson shape, run the checks above, and ask a proficient speaker to review language accuracy before claiming a page is reviewed.

COSYmanuals is maintained by the COSYlanguages team. There is no single named code owner in git; use GitHub issues for corrections, native-speaker reports and product proposals. Content priorities live in `docs/CURRENT_PRIORITIES.md`, and the latest full audit is in `docs/audits/`.

---

*© COSYlanguages. Open language manuals for learners, teachers and language nerds.*
