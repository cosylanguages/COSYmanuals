# Source-language policy

## The learner-facing rule

Every lesson is **monolingual**. The target language explains the target language: definitions, rules, examples, hints, feedback and navigation are written in the language the learner is studying. A French lesson does not switch to English to explain a French rule, and a Bashkir lesson does not leave English headings in place.

This is the child-acquisition idea adapted for teens and adults: learn the language by using the language, with enough scaffolding, repetition and human warmth to make it work. English may appear as a **contrast** when the lesson is explicitly about English, or as a short quoted form when the target-language term is genuinely unknown. It is not the default explanatory language.

## Where English is allowed

English is the source language for:

- code, comments, commit messages and issue templates;
- build scripts and test names;
- repository documentation under `docs/`, `README.md`, `CONTRIBUTING.md` and `SECURITY.md`;
- the `en` manual tree, where English is the target language;
- quoted English forms inside a lesson about translation or contrast.

English is **not** allowed as leftover UI copy on a non-English page: "Quick check", "Score", "Reset quiz", "Can you already use this?", "Why it matters", and the other strings tracked in `shared/i18n/ui-strings.json`.

## Current debt

`shared/i18n/ui-strings.json` has translations for French, German, Spanish, Italian, Portuguese, Russian, Greek and Breton. Five languages have no complete native UI translation yet:

- Bashkir (`ba`)
- Chuvash (`cv`)
- Armenian (`hy`)
- Georgian (`ka`)
- Tatar (`tt`)

Fifty pages in those languages still carry known English template strings. They are marked `noindex` and show the content-under-review banner. They are not counted as finished lessons until a native speaker supplies the UI strings and the page passes the audit.

## How to fix a page

1. Add or complete the language in `shared/i18n/ui-strings.json` (whole-string translations and pattern templates).
2. Add the language to the `apply` list only when the translations are reviewed.
3. Run `python3 scripts/localize_ui.py --apply` to replace exact English text nodes. The script never rewrites lesson content.
4. Run `python3 scripts/localize_ui.py --audit` to see what remains.
5. Remove the content-under-review banner and `noindex` only when the page is genuinely monolingual and a proficient speaker has reviewed it.
6. Run `python3 scripts/check_language_leaks.py --check` and `python3 scripts/build_catalog.py`.

Do not machine-translate a page and call it reviewed. A wrong translation is worse than a clearly marked page under review.

## Enforcement

`scripts/check_language_leaks.py` scans every non-English manual page. It fails CI if a page with known English template strings is indexable. `catalog/language_leaks.json` is the review queue: one entry per page, with the distinct strings still present.

The policy is deliberately a **quarantine**, not a silent pass. A page may be public and useful while it is under review, but search engines should not treat it as a finished monolingual lesson.
