# Content quality: the generic-copy backlog

The manuals are structurally consistent. The remaining quality risk is not a missing section; it is copy that fills a section without teaching the topic.

`scripts/audit_content_filler.py` tracks a small set of reusable English sentences that appear in generated lessons. They are grammatically safe and pedagogically empty. The current baseline is in `catalog/content_filler.json`; CI fails if the count grows.

## What is tracked

- Quiz explanations that do not mention the answer, e.g. "This structure provides explicit grammatical function and clarity."
- Form-check questions that ask whether the topic "requires matching subject, verb, and modifier agreements" regardless of the topic.
- Pronunciation notes that say "Focus on natural sentence rhythm: emphasize the main content words when expressing …" on every page.
- "Connects to" boxes that only say "Review foundational rules or connect this topic to related structures in the … Manual."

## Current baseline

53 pages, 144 hits, all in English:

| Level | Hits |
|---|---:|
| A1 | 29 |
| A2 | 0 |
| B1 | 7 |
| C1 | 58 |
| C2 | 50 |

A2 is clean. The remaining A1 hits are the ten chapter-overview `part-*` pages, not lessons; they need a chapter-level summary rather than a rule-level quiz. The main queue is C1 and C2, where the same generic copy is most visibly wrong. The rewrite pass has cleared 63 pages and 227 hits, starting with the highest-frequency A1 and A2 lessons.

## How to rewrite a page

1. Read the page's rule, examples and objectives.
2. Replace each generic quiz explanation with one sentence that names the correct form and why it is correct.
3. Replace the generic form-check question with a question that uses the page's own example or contrast.
4. Replace the pronunciation note with one sound, stress or rhythm point from the page's examples.
5. Replace the "Connects to" text with a real prerequisite or a real next topic, using the pager titles.
6. Run `python3 scripts/audit_content_filler.py --report` and commit the lower baseline.

## Why not machine-rewrite

The generic sentences are safe because they are vague. A machine rewrite that guesses the grammar point will produce confident wrong explanations. A page with a visible "under review" banner is better than a page that teaches the wrong rule. Rewrite in small batches with a teacher or proficient speaker, starting with A1 pages that have the generic agreement question.

## Relation to the section contract

A page can pass `scripts/audit_renderer.py` and still fail this audit: the sections exist, but the words do not teach. The two audits answer different questions and both belong in CI.
