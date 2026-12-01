# Contributing to COSYmanuals

## What this repository is

COSYmanuals is an **open** language library. Full lesson text lives in git under `manuals/`. There is no gated body text in the live site. The Supabase publisher and `manual_content` table are legacy, inactive tools; do not add new content there unless a paid tier is explicitly approved.

- Public catalog metadata and open schemas may be committed.
- Curriculum and vocabulary mirrors are read-only. Propose changes in the canonical source repository and sync them here after approval.
- Never commit credentials, tokens, learner data, or local environment files.
- Do not publish material you do not have the right to publish.

## Before you write

Read `README.md` for the product map and current coverage. Read `docs/LIBRARY_ARCHITECTURE.md` before any structural change; URLs and relative asset depth depend on the language-first layout `manuals/<lang>/<module>/<level>/topics/<slug>.html`.

## Local requirements

- Python 3.11+
- Node.js 22+
- Playwright/Chromium only if you rebuild PDFs

## Validation commands

Run these from the repository root:

```bash
python3 scripts/build_catalog.py
python3 scripts/build_catalog.py --check
python3 scripts/audit_renderer.py --check-baseline
python3 tests/test_quiz_balance.py
python3 scripts/add_page_metadata.py --check
python3 scripts/add_sri.py --check
node --test
node scripts/validate-catalog.mjs
node scripts/check-internal-links.mjs --strict manuals
```

If you add or move pages, regenerate the catalog first. If you change quiz options or keys, run `python3 scripts/shuffle_quiz_keys.py --apply`, then `--report`, and commit the updated `catalog/quiz_shortages.json`.

## Manual content checklist

For each manual change:

- Confirm the target CEFR level and prerequisites.
- Write the lesson **monolingually**: use the target language to explain the target language, with examples a teen or adult learner would actually meet.
- State learning outcomes in learner-friendly language.
- Explain the rule accurately, then show natural examples, common mistakes and a memory hook.
- Include comprehension checks and practice with feedback. A full grammar page needs at least three quiz questions and two CCQs.
- Keep the page shape consistent: examples, rule, CCQs, formation table, register note, why it matters, native-usage note, pronunciation, inflected forms, frequent mistakes, internal links, objectives, final question.
- Use consistent terminology, language tags, heading hierarchy and navigation.
- Ensure links work, controls are keyboard accessible, and interactive content has a non-interactive alternative.
- Check mobile layout, contrast, focus visibility, zoom/reflow and print styles.
- Remove English template strings from non-English pages. The audit flags known leaks.
- Ask a proficient speaker or teacher to review language accuracy before claiming a page is reviewed. Record native-speaker review in the per-language audit notes.

## Quiz integrity

- Every interactive quiz panel must carry `data-quiz='[{"correct": n}, ...]'` with one entry per question.
- Do not use per-option `data-correct`; the runtime reads `data-quiz` only.
- Answer positions must be shuffled. Do not hand-edit a key to a fixed position; use `scripts/shuffle_quiz_keys.py`.
- A full grammar page needs at least three questions. Panels with fewer are queued in `catalog/quiz_shortages.json` for content completion.

## Pull requests

Keep changes focused. Describe what changed, which languages and levels are affected, and which checks you ran. Do not include generated PDFs unless the lesson content changed. Do not push directly to `main`; open a pull request.
