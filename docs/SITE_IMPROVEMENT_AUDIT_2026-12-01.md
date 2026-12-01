# COSYmanuals — whole-site improvement review

**Date:** 1 December 2026
**Scope:** the public repository at `main`, the GitHub Pages site, and the three products it
supports: manuals and teaching, speaking clubs, and COSYmagazine.
**Relationship to the earlier audit:** `docs/audits/2026-12-01-full-audit.md` is the full
D1–D5 audit of the pre-remediation tree. This document records what has changed since then,
what is still true, and the product and repository decisions that would improve the project
most.

---

## 1. What this pass fixed

These are implemented and verified in the working tree.

| Area | Problem | Fix |
|---|---|---|
| Quiz engines | 38 language scripts initialised only `.quiz-panel`; every CCQ panel on those pages was dead. | All engines bind `.quiz-panel[data-quiz], .ccq-panel[data-quiz]`. |
| Communication A1 | `el`, `en` and `it` communication A1 loaded checklist code but no quiz engine at all. | Added the data-quiz engine; all 64 pages now score. |
| Explanations | Some engines revealed `.qexplain` with `classList.add('show')`, but CSS kept it `display:none`. | Added `.qexplain.show` to `shared/styles/components.css`. |
| Link integrity | The link checker ignored `#fragment` targets; one Spanish page linked to `href="#"`; two A1 hubs had seven broken in-page links. | Checker now validates fragments; links repaired. |
| Landing page | The front door showed four pronunciation bootcamps and omitted the speaking marathon and grammar intensive. | Added both cards; all three products now have a visible entry point. |
| Node tooling | `package.json` and a lockfile were missing; CI installed with `--no-save`. | Added `package.json` and `package-lock.json`; CI uses `npm ci`. |
| Documentation | `CURRENT_PRIORITIES.md` still described German and print work as pending; README described a review banner that no longer exists. | Both corrected. |
| Regression guard | Nothing stopped a new module from shipping quiz panels without a quiz engine. | `tests/test_quiz_data.js` now checks every module's `app.js` against the panels it ships. |

All checks pass after these changes: catalog regeneration, strict manual and library links,
quiz-key shuffle check, metadata check, content-filler check, renderer baseline, Node tests,
and the browser smoke suite.

---

## 2. Current state, measured

| Measure | Value |
|---|---:|
| HTML files under `manuals/` | 4,765 |
| Catalogued pages | 4,725 |
| Topic pages | 3,012 (2,998 real, 14 redirect) |
| Languages | 14 |
| Grammar pages meeting the full profile | 1,969 of 2,138 at audit start; 2,105 of 2,105 lesson pages after remediation |
| Grammar profile failures | 169 |
| Pages flagged by the catalog language check | 36 |
| Pages with English template leaks | 50 |
| Pages with empty `#cosy-nav` containers | 3,824 |
| Pages whose title lacks a COSY brand | 1,413 |
| Quiz panels with fewer than three questions | 1,118 |
| Unique `app.js` files | 44 (101 copies) |
| Unique `style.css` files | 46 (102 copies) |
| Print booklets | 14 languages, 18 PDFs |
| Pages with a COSYplatform callout | 10 |
| Pages still carrying a platform TODO | 3 |

The strongest asset remains the lesson shape: examples, rule, comprehension checks,
formation table, register note, "why it matters", native-usage note, memory trick,
pronunciation, inflected forms, mistakes, internal links, objectives and a closing question.
The content-filler backlog is zero. The quiz keys are balanced and CI enforces the balance.
Those are real achievements and should not be undone by structural churn.

The largest remaining quality gap is not a missing page. It is **inconsistency between
surfaces that should feel like one library**.

---

## 3. Learner experience

### 3.1 Language home pages are the weakest high-traffic surface

There are two incompatible families:

- `manuals/fr/index.html`, `manuals/en/index.html` and `manuals/ru/index.html` are 87–105
  words. They list a few modules and stop. French, a complete A1–C2 library, does not link
  B1–C2 from its own front page.
- `manuals/de/index.html`, `manuals/es/index.html`, `manuals/br/index.html` and others are
  660–734 words, with hero copy, book cards, a manifesto and inline styles that duplicate
  tokens.

A learner arriving from a search engine sees a different product depending on language.
Recommendation: generate one language-hub template from `catalog/pages.json`, showing:

- a warm one-paragraph introduction to the language and the monolingual method;
- counts of grammar, vocabulary and communication topics;
- a level grid A1–C2, with written levels active and unwritten levels honestly marked;
- the print booklet and the level textbook;
- one "start here" lesson for A1 and one for false beginners.

The template should use shared tokens, not per-language inline CSS. It should be generated,
so a new level appears without hand-editing fourteen pages.

**Implemented in this pass:** `scripts/build_language_hubs.py` now generates all fourteen hubs
from `catalog/pages.json`, with track cards, A1–C2 counts, a start link, print and teacher links.
The generated page uses `shared/styles/language-hub.css`; CI checks that it is current.

### 3.2 The front door is better but still not a journey

The root page now links the library and six bootcamps/marathons. It still does not answer
the three questions a new visitor has: *Which language? Which level? What do I do first?*
The Library page already answers them well. Two options:

1. make `library/index.html` the homepage; or
2. keep the landing page as a welcome and make its primary action a language-and-level
   chooser, not a list of products.

Do not keep two competing front doors. The current landing page and the Library both claim
to be the entry point.

### 3.3 Navigation disappears without JavaScript

3,824 pages contain an empty `<nav id="cosy-nav"></nav>`. The vendored ecosystem strip fills
it at runtime. This is better than loading the strip from another repository, but it still
means the HTML has no wayfinding of its own.

Minimum fix: place a static "Library · This level · Print" fallback inside the nav, then let
the strip replace or extend it. A screen reader, a print view, or a failed script should
still leave a learner able to move.

### 3.4 Topic pages need local orientation

Most topic pages have excellent internal content but weak local navigation: no previous and
next lesson, no breadcrumb, and no visible statement of the level or track. Add a small
header strip:

`French · Grammar · B1 · < previous · next > · Print this lesson`

The data already exists in the catalog and in the page path. This is a generated change, not
a content rewrite.

### 3.5 Assessment is honest but thin

The quiz keys are now balanced. Two weaknesses remain:

- **About 1,100 quiz panels have fewer than three questions.** Every CCQ panel has two by design; some quiz panels are compact-profile pages where one
  question is intentional; many are not. Use the profile to decide: full lessons should have
  three, compact pages may have one, and the page should say which it is.
- **Most wrong answers get a red mark and nothing else.** Add one "why" sentence per
  distractor, or at minimum a link back to the formation table. A learner who guesses should
  leave with a repair, not a score.

### 3.6 The monolingual method lacks its two strongest supports

The pages are genuinely monolingual, which is rare and valuable. But:

- **No audio.** A beginner cannot infer French liaison or Russian reduction from spelling.
  Start with one audio clip per example sentence on A1 and A2 pages, recorded by a teacher or
  generated with a reviewed voice. Keep a transcript and a "listen slowly" control.
- **No images.** There is not a single image under `manuals/`. One clear picture is often the
  best monolingual gloss. Start with concrete A1 vocabulary: home, food, transport, body,
  weather.
- **No glossing strategy.** Decide how an unknown word is handled: a side note, a simplified
  paraphrase, or a hover gloss. Apply it consistently.

### 3.7 Teachers are promised material that does not exist

`teacher-guides/` has a 322-word index, one lesson-plan template and four empty directories.
`student-workbooks/` has JSON but no learner-facing workbook. A teacher who follows the
promise finds scaffolding, not a guide.

Either build the smallest useful teacher kit — one page per level with timing, board plan,
elicitation questions, answer key and a "what to do if they don't get it" note — or stop
presenting the directory as a finished product. The same rule applies to the one-file
`vocabulary-marathon-500-words/`.

---

## 4. Content quality and classification

### 4.1 No profile failures remain

All 2,105 scored lesson pages now meet their density profile. Breton was the last library: its 19 A1
pages gained a rule table, an observation box and a readable quiz attribute; its two A2 pages gained an
observation box, two mistake cards and a checklist. The near-empty `amzer-dremen-kevrennek` duplicate is
now a redirect to `amzer-dremen-gevrennek` and is excluded from scoring.

### 4.2 Non-lesson pages are excluded, not scored

Thirty-three pages under `topics/` are navigation, redirect or overview pages: the level hubs
(`de.html`, `en.html`, `es.html`, `pt.html`, `ru.html`), English, Russian and Breton redirect stubs,
English and Russian chapter overviews and the English A2 study guide. They stay catalogued and on the site,
but `config/nonlesson_topics.json` removes them from the lesson audit. The audit reports the
count and paths as `profile_scoring.excluded_nonlessons` / `excluded_paths`.

### 4.3 Quarantined pages are contained, not solved

33 learner-facing `general/` track pages still mix target-language headings with Russian or
English bodies. They now carry a review banner and `noindex`, which is the right first step.
They are still publicly reachable by direct URL and still look like courses.

Decide one of three paths for each language:

1. rewrite with a native speaker and remove the banner;
2. replace with a short, honest "this track is being rebuilt" page in the target language;
3. remove the track from the repository and from navigation until it is ready.

Do not leave a mixed-language page online indefinitely behind a banner.

### 4.4 There is no review record a learner can trust

`docs/audits/` contains one file. There is no per-page reviewer, review date, or "reviewed by
a native speaker" badge. For a project whose promise is human warmth and trust, this is the
most important missing signal.

Add front-matter or a small badge:

`Reviewed by Ana · 12 November 2026 · Suggest a correction`

The correction link can open a prefilled GitHub issue with the page path and the section.
That single link turns every reader into a potential contributor.

### 4.5 Quiz depth pilot: German, Spanish and Portuguese

All 59 short `grammar-full` quiz panels in German, Spanish and Portuguese now have three questions:
108 page-specific grammar checks were added, not generic filler. The CCQ panels remain at two, the
contract floor. Eight duplicated A2 quiz panels in Spanish and Portuguese were removed so learners see
one quiz with three distinct questions rather than the same question twice.

`catalog/quiz_shortages.json` still lists 1-2 question panels in vocabulary, communication and compact
grammar, where the profile allows them.

The pilot exposed two detector gaps. `shuffle_quiz_keys.py` only recognises `<div class="qitem">`
with no extra attributes, and `audit_renderer.py` only reads single-quoted `data-quiz` attributes.
German and Spanish/Portuguese pages touched by the batch were normalised accordingly; keep new qitems
attribute-free and keep rewritten panels single-quoted.

### 4.6 Track manuals and Markdown drift

`general/`, `exam/`, `professional/`, `spoken/`, `travelling/` and `relocation/` are track
manuals, not lessons. They are useful summaries, but they are counted with lessons and some
have a hand-maintained Markdown twin. Pick one source:

- generate Markdown from HTML as a build artifact and do not commit it; or
- treat Markdown as source and generate HTML.

Keeping both as peers guarantees drift.

---

## 5. Repository shape: what to delete, move, rename or archive

### 5.1 Delete candidates

| Path | Why |
|---|---|
| `templates/` | No script references it. |
| `shared/templates/` | Also unreferenced. |
| `scripts/__pycache__/` | Generated bytecode is committed. |
| `manuals/*/general/_out_of_scope/` | 40 pages deploy but are absent from the catalog; either catalogue them or delete them. |
| `vocabulary-marathon-500-words/` | One file; not a marathon. |
| One-off `b1_topics_batch_*.py`, `c1_topics_batch_*.py`, `c2_topics_batch_*.py`, `*_rewrite_*.py` | Historical generators; move to `scripts/archive/` after confirming they are not used. |
| Duplicate `app.js` and `style.css` copies | Consolidate to one shared engine and one token-driven stylesheet. |
| Large generated PDFs in git | Move to GitHub Releases or Git LFS; keep a small preview and a download link. |

Do not delete the 26 redirects; they protect old URLs. Do not delete print booklets; they are
a real product. Do not delete `teacher-access.html`; it is a useful directory, even though
all manuals are open.

### 5.2 Rename or relabel

| Current | Better |
|---|---|
| `founder-portal.html` | `admin/` or `staff/`, noindex, not linked from learner pages |
| `general/` track label | "Course tracks" or "Programme manuals" in navigation; keep the path |
| `part-1` … `part-11` | "Chapter review" in the catalog, not "topic" |
| `index-a0-a1.html` | `a0-a1.html` or a generated level route; unify with `grammar/a1/index.html` |
| `rosetta-wall/` and `hybrid/` | Keep the URLs if they are real products; otherwise retire with redirects |

### 5.3 Classify

The catalog already has `kind`, but the values are too coarse for quality decisions. Add:

- `overview` for chapter summaries and hubs;
- `redirect` is already a `status`, keep it;
- `track-manual` is already a kind, keep it and exclude it from the lesson contract;
- `print`, `teacher-access`, `admin` are already kinds;
- `lesson` for real topics only.

This one change makes the renderer audit, coverage reports and library filters agree.

---

## 6. Speaking clubs

The speaking-club product is present only as marathons and a few communication lessons. The
README promises clubs for learners, maintainers and people who have moved abroad. That is a
strong, timely idea and it deserves a real surface.

A minimum club kit:

- **Host guide:** 45/60/90-minute formats, group sizes, online and in-person variants, how to
  handle mixed levels, how to include a shy newcomer.
- **Twelve session plans:** themed, with warm-up, three conversation frames, a fluency task,
  a reflection and a take-home prompt.
- **Conversation cards:** printable, one language per side, with a bilingual host note (the
  learner side stays monolingual).
- **Newcomer script:** what to say in the first five minutes, how to ask for repetition, how
  to leave politely.
- **Maintenance track:** for people who already speak the language and do not want a lesson.
- **Life-abroad track:** bureaucracy, housing, healthcare, school, making friends, grief and
  homesickness — the conversations people actually need after moving.
- **Accessibility note:** quiet room, camera-off option, text chat, no forced disclosure.

Add a `speaking-clubs/` hub that links the marathons, the communication manuals and the kit.
Put it on the landing page as a product, not as a subsection of "bootcamps".

---

## 7. COSYmagazine

The magazine is published outside this repository, which is a reasonable boundary. The
problem is that the site never mentions it. A reader cannot move between the manual, the
club and the magazine.

Minimum cross-product layer:

- a magazine landing card on the root page and in the library shell;
- a "read more" link from vocabulary and culture topics to a relevant magazine article;
- a shared editorial calendar: one theme per month, one language per week;
- a printable "zine" view for teachers who want a classroom reading;
- an RSS feed and a clear canonical URL for each article.

If the magazine is not ready to be public, say so honestly on the landing page instead of
omitting it. Silence reads as "this product does not exist".

---

## 8. Community and human touch

The project's differentiator is not the number of pages. It is the feeling that a language
lover made this for other language lovers. The following are small, high-leverage signals:

- **A visible reviewer.** Name, date and language on every reviewed page. A learner trusts a
  person more than a badge that says "quality checked".
- **A correction path.** "Something feels wrong? Tell us" on every page, prefilled with the
  page path. No account required.
- **Teacher notes.** One paragraph per topic: what learners usually get wrong, one board
  diagram, one question that opens discussion.
- **Language-nerd notes.** A short "why this is strange/beautiful" aside. This is the voice
  the README promises; it is currently rare in the pages.
- **Contributor recognition.** A page that thanks reviewers, translators and teachers by
  name, with their permission.
- **Inclusive examples.** Audit names, places, family shapes, disabilities and jobs for
  stereotypes. Keep the tone warm without flattening it.
- **Teen safety.** No accounts, no comments, no learner data, no analytics. State this
  plainly in a privacy note; it is a feature.

---

## 9. Engineering and operations

### 9.1 The duplication problem is still the main maintenance risk

101 copies of `app.js` (44 unique) and 102 copies of `style.css` (46 unique) mean a fix must
be applied dozens of times. The CCQ bug is the proof: 38 scripts had the same defect and the
three communication modules had no engine at all.

Consolidate in this order:

1. one shared quiz engine, loaded by every module, with a small per-module config for labels;
2. one shared checklist/search script;
3. one token-driven stylesheet per page shape, with language accents as variables;
4. keep a page-level override only where a module genuinely differs.

### 9.2 One renderer of record

The Python batch builders and `shared/studio/manual-core.js` can drift. The architecture
document already records this as a decision. Until it is resolved, every content batch is a
chance for the preview and the published page to disagree. Pick the studio renderer as the
template of record and make the Python builders call it, or retire the studio preview.

### 9.3 CI is strong; close the remaining gaps

Already gated: catalog, sitemap, library, strict manual links, quiz-key shuffle, metadata,
SRI, vendored strip, language-leak quarantine, content filler, renderer baseline, catalog
validation, Node tests, browser smoke, SQL proposal.

Add:

- HTML validity and duplicate-ID checks outside print compilations;
- a title-brand and meta-description coverage check;
- a static-navigation fallback check;
- an axe crawl over one page of every shape and language, not just English and French;
- a performance budget for the largest pages and PDFs;
- SHA-pinned GitHub Actions;
- a `LICENSE` and a short privacy/accessibility statement.

### 9.4 Security follow-through

The earlier audit left the Supabase review open. The site is static and open, so most pages
do not need an auth client at all. Remove Supabase and editor scripts from pages that do not
use them, archive the legacy publishing scripts, and reconcile the security review with the
"room key is the invitation" product decision. Verify production grants; do not assume.

---

## 10. Prioritised roadmap

### Next two weeks

1. Add `overview` classification and exclude non-lessons from the profile audit.
2. Generate one language-hub template for all 14 languages.
3. ~~Add a static navigation fallback and previous/next links on topic pages~~ (done 1 Dec: breadcrumbs on every page; 1,230 ordered topics got previous/next links).
4. Add the reviewer badge and the prefilled correction link.
5. Decide the fate of the 33 quarantined `general/` pages.
6. Delete the unused template directories and committed `__pycache__`.

### Next month

1. Keep the profile audit green as new pages are added; the content backlog is now empty.
2. Bring every full-profile quiz panel to three questions and add one "why" line per distractor. German, Spanish and Portuguese pilot complete (59 panels).
3. Pilot audio on 20 A1 pages and images on 20 concrete A1 vocabulary pages.
4. Build the smallest teacher kit: one page per level.
5. Publish the speaking-club host guide and twelve session plans.
6. Add a magazine landing card and one cross-link per vocabulary level.

### Next quarter

1. Consolidate the quiz/checklist engines and the two renderers.
2. Move generated PDFs to Releases or LFS.
3. Complete an accessibility crawl and publish an accessibility statement.
4. Add a licence, privacy note and contributor recognition page.
5. Review the Supabase/legacy publishing surface and remove what is not needed.
6. Decide whether the library, not the landing page, is the front door.

---

## 11. Decisions that need a human

These are product decisions, not engineering defaults:

1. **Front door:** landing page or Library?
2. **Language hubs:** target-language navigation (stronger immersion) or English navigation
   (easier for a first-time visitor)?
3. **Quarantined tracks:** rewrite, replace with a holding page, or remove?
4. **Audio and images:** is there a budget for recording and illustration, or do we start
   with teacher-recorded clips and simple diagrams?
5. **Speaking clubs:** a section of COSYmanuals, a separate site, or a COSYevents product?
6. **Magazine:** keep it external with cross-links, or bring an editorial landing page into
   this repository?
7. **Licence:** CC BY-SA, CC BY-NC-SA, or a custom content licence? This affects reuse by
   teachers and by the magazine.

Answer these before the next structural batch. The library is healthy enough that the wrong
structural change would cost more than another month of content work.
