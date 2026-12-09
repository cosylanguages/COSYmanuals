# COSYmanuals Library Architecture — proposal and decision record

> **Status:** proposal, not an implemented change. Nothing in `manuals/**` has been
> moved, renamed, recoloured, or edited to produce this document.
> **Date:** 2026-11-29
> **Purpose:** agree on *whether and how* COSYmanuals becomes "one shell → many manuals"
> before any file is touched.

This document records what the repository actually does today, what a library/shell
architecture would change, and the decisions that must be signed off first. It exists so
the next change is a deliberate one rather than a re-root that would break 4,000+ URLs.

---

## 1. Purpose

The proposal under discussion is to present COSYmanuals as **a library of independent
manuals** behind **one shared shell**, rather than a collection of unrelated pages. The
shell holds only chrome (header, navigation, manual search, language selector, theme,
breadcrumbs, footer). Manuals, chapters, components and widgets stay independent.

That philosophy is sound. The question this document answers is: **what does the repository
already provide, and what is genuinely missing?**

---

## 2. Current state (verified)

Counts and paths below were checked against the working tree on 2026-11-29.

| Claim | Reality | Evidence |
|---|---|---|
| "No design system yet" | Exists | `shared/css/tokens.css` (canonical), `shared/styles/*.css`; `shared/styles/tokens.css` only forwards |
| "Need reusable components" | Exists | `shared/styles/components.css` (~70 classes), `shared/styles/visuals.css` (`gv-*` grammar visuals) |
| "Need learning widgets" | Partly exists | Timeline / formula / tree / contrast / case-map / paradigm in `visuals.css`, linted by `scripts/check_visuals.py`, documented in `docs/VISUAL_COMPONENTS.md` |
| "Need a reusable page shape" | Exists | `shared/studio/manual-core.js` renders the 11-section topic standard from data |
| "Need an authoring app" | Exists | `shared/studio/` (roles, drafts, readiness, publish gate) |
| "Need a library index" | Partly exists | root `index.html` already filters language + level and renders cards; data from `catalog/` |
| "Need a catalog" | Exists | `catalog/pages.json` — 4,166 rows (4,140 real, 26 redirect); `scripts/build_catalog.py` |
| "Need downloads" | Partly exists | `manuals/<lang>/print/` booklets, `shared/styles/print.css`, `shared/js/print-booklet.js`, 4 PDFs in `MANUALS_ACCESS_MANIFEST.json` |
| "Need examples" | Partly exists | `shared/visuals/gallery.html`, `data/grammar/confusions_*.json` |

Content scale: **4,166 catalogued pages** (3,011 topic, 548 unit, 285 track-manual, 280 hub,
28 print, 14 teacher-access) across 14 ISO languages. **4,608 HTML files** in the repo.

Two structural facts matter for the proposal:

- **The content tree is language-first:** `manuals/<lang>/<kind>/<level>/topics/<slug>.html`.
  Each topic page hard-links 8 stylesheets and 2 scripts, with relative depth fixed by
  `CONTENT_ARCHITECTURE.md §5` (`../../../../../shared/styles/...`).
- **Ecosystem coupling:** each page loads
  `https://cosylanguages.github.io/COSYlanguages/{css,js}/ecosystem-strip.*`, and
  COSYplatform deep-links *into* these topic URLs. `CANON_SOURCE_OF_TRUTH.md` makes
  curriculum/vocabulary data read-only mirrors owned elsewhere.

There are also **two page renderers** in use: the Python batch builder
(`scripts/b*_topics_batch_*.py` via `fr_topic_build`) that produced the committed HTML, and
`shared/studio/manual-core.js`. They can drift.

---

## 3. The three constraints

### 3.1 Colour — turquoise is not in this repository

`#0abbb5` and `#0ca2b0` appear **nowhere** (`grep -ri 0abbb5 .` → 0 hits). The repository
encodes a deliberate per-product identity split in `shared/css/tokens.css`:

- COSYlanguages — sage green `#416b49`
- COSYplatform — navy `#1e2f6b`
- COSYevents — coral/amber `#B84318`
- **COSYmanuals — brand teal `#0CA2B0`** (ecosystem rebrand 2026-12; was burgundy `#6b202b`)

Measured WCAG contrast on `#fff`:

| Colour | Contrast on white | Body text (AA 4.5:1) | Large text / UI (AA 3:1) |
|---|---|---|---|
| `#0abbb5` (proposed primary) | **2.39:1** | fails | fails |
| `#0ca2b0` (now the accent) | **3.08:1** | fails | passes |
| `#6b202b` (former accent) | 11.25:1 | passes | passes |
| `#416b49` (COSYlanguages) | 6.13:1 | passes | passes |
| `#1e2f6b` (COSYplatform) | 12.54:1 | passes | passes |

`#0abbb5` is unusable as a link or body-text colour. It works as a fill/accent only, and a
text-safe variant (a darkened `--cosy-700/800`) would be required. Adopting the turquoise
family is therefore **an ecosystem rebrand decision**, not a local token edit.

### 3.2 Axis — manual-first would transpose 4,166 URLs for zero content gain

The proposal puts the skill first (`manuals/grammar/`, `manuals/vocabulary/`). Content is
per-language (French grammar ≠ German grammar), so that still needs a language level:
`manuals/grammar/fr/a1/...` is a **transpose** of today's `manuals/fr/grammar/a1/...`.

A transpose would:

- rewrite all ~4,166 URLs and every internal link;
- change the fixed relative asset depth in `CONTENT_ARCHITECTURE.md §5`;
- break COSYplatform deep links (`/courses/{iso}/{level}/{topic-slug}` → these pages);
- buy no content and fight the read-only-mirror governance in `CANON_SOURCE_OF_TRUTH.md`.

**Recommendation: do not re-root.** Keep language-first on disk; deliver the "library of
books" *presentation* as a generated layer (§4).

### 3.3 Shell — the repo is static, offline, print-safe and deliberately JS-light

"Every manual its own app / chapters load separately" implies client-side routing. The repo's
stated philosophy is the opposite: `docs/VISUAL_COMPONENTS.md` rule 4 is *"No JS. Works
offline, in print and behind any gate,"* and `components.css` hides interactive chrome in
print. "Chapters load separately" is **already true** — chapters are separate static
`topics/*.html` files, not one giant page.

**Recommendation:** interpret "chapters load separately" as separate static pages. A static
shell fits print, offline, and the future gating model; a runtime fragment loader does not.

---

## 4. Proposed architecture (layered, not re-rooted)

```
                  library/            <- NEW: generated presentation layer
                     |                   (reads catalog/pages.json; never hand-edited)
                     v
   shell (header · nav · search · language · theme · breadcrumbs · footer)
                     |
                     v
   manuals/<lang>/<kind>/<level>/topics/...   <- UNCHANGED on disk
                     |
                     v
   shared/  (tokens.css · components.css · visuals.css · studio/manual-core.js)
```

Phase 1 adds a presentation layer and consolidates renderers. It does **not** move content.

### 4.1 `library/` contract
- Generated from `catalog/pages.json` (plus `catalog/manifest.json` for titles).
- One shell page + a small JSON view-model; nothing hand-authored in it.
- "Manuals as books" is a **view** over the existing tree, not a new root.

### 4.2 Shell contract
- Chrome only: header, navigation, manual search, language selector, theme, breadcrumbs,
  footer. No educational content.
- Rendered statically. Reuses `shared/styles/*` and the ecosystem strip as today.

### 4.3 Single renderer of record
Collapse the Python builder and `shared/studio/manual-core.js` into one template so the
11-section shape cannot diverge across 4,166 pages. This is the highest-value maintenance win.

### 4.4 Tokens stay single-source
`shared/css/tokens.css` remains the only place colours are defined. A numbered
`--cosy-50…900` ramp is added **only if** the palette decision (§3.1) lands; semantic aliases
are then derived from it.

---

## 5. Decisions awaiting sign-off

| # | Decision | Options | Recommended default | Blocks |
|---|---|---|---|---|
| D1 | Colour identity | keep burgundy `#6b202b` / migrate family to turquoise + accessible ramp | **migrated to teal `#0CA2B0`** (ecosystem rebrand, 2026-12) | — |
| D2 | Meaning of "manual" | skill (Grammar) / language×skill×level book (French A1 Grammar) | **language×skill×level book** (matches tree + URLs) | navigation labels, `library/` grouping |
| D3 | Independence scope | folder-level (already true) / app-level (own CSS+JS per manual) | **folder-level** (app-level multiplies CSS across 14 languages) | folder layout |
| D4 | Shell rendering | static-generated / runtime cartridge | **static-generated** (print/offline/gating) | `library/` build |
| D5 | Root `index.html` role | keep as "gated portal" / rebuild as open library entry | **rebuild as open library entry** (its copy contradicts the 2026-11-16 open-access decision and hardcodes `#6b202b` inline) | shell work |

**Status 2026-11-29:** D1–D4 accepted and applied in Phase 1; D5 applied — the root entry
copy is corrected, links to `library/index.html`, and the legacy Supabase catalog grid, modal
and inline viewer script were removed. The root is now static; protected-manual sign-in lives
only in the studio renderer and the publisher.

---

## 6. Phased plan (safety rails)

- **Phase 1 — presentation only.** Generate `library/` from the catalog; no edits under
  `manuals/**`; no token changes. Reversible by deleting one folder.
- **Phase 2 — link integrity.** Add `library/` to the link checker; confirm every generated
  link resolves; keep existing URLs and redirects untouched.
- **Phase 3 — renderer consolidation.** One template of record; regenerate nothing until the
  output diff is proven identical (or intentionally improved).
- **Phase 4 — palette (only if D1 says migrate).** Add the ramp, derive semantic aliases,
  re-audit contrast, then apply globally in one pass.

### Explicitly out of scope / rejected for now
- Re-rooting content to `manuals/<skill>/...` (§3.2).
- Per-manual CSS/JS bundles (§ D3).
- Client-side fragment loading / SPA routing (§3.3).
- Any colour change before D1 is signed off (§3.1).

---

## 7. Phase 1–2 status (implemented)

The presentation layer is generated and committed:

```bash
python3 scripts/build_library.py   # writes library/{index.html,library.json,library.css}
```

- 14 languages, 198 books (module books + course tracks), 2,997 real topics.
- All 248 relative links in `library/index.html` verified to resolve to existing files.
- Static cards work with JS off; JS only filters and toggles theme. Print rules hide the
  toolbar. No file under `manuals/**` was read or written; `python3 scripts/build_catalog.py --check`
  still reports "catalog up to date (4166 pages)".
- Revert = delete `library/` and `scripts/build_library.py`.
- **CI guard (`quality.yml`):** regenerates the library and fails if
  `git status --porcelain -- library` is non-empty (catches modified, deleted, or untracked
  output, so the catalog cannot change without regenerating), then runs
  `node scripts/check-internal-links.mjs --strict library` (fails on any broken card link).
  The generator is deterministic (byte-identical on rerun), so this check is stable.
- **Root entry (`index.html`):** now a short static page (hero, bootcamps, footer). The gated
  Supabase grid, modal, `<style>` block, `marked` CDN and inline viewer script are gone, so no
  inline code calls Supabase. Shared `auth-sso.js` / `cms-editor.js` and the Supabase SDK remain
  for ecosystem SSO and the founder editor. `tests/test_login_redirect.js` now asserts only the
  studio renderer and publisher redirects.

Two Tatar A1 level hubs were skipped because `manuals/tt/grammar/a1/index.html` and
`manuals/tt/vocabulary/a1/index.html` are redirect stubs pointing at a non-existent path
(`../manuals/tt/grammar/index.html` from inside `manuals/tt/grammar/a1/`). That broken
redirect predates this work and lives under `manuals/`, so it is left for a content fix.

## 8. References
- `CONTENT_ARCHITECTURE.md` — taxonomy and relative-asset rules (§5)
- `CANON_SOURCE_OF_TRUTH.md` — mirror/governance policy
- `docs/VISUAL_COMPONENTS.md` — `gv-*` component rules and lint
- `docs/CURRENT_PRIORITIES.md` — active punch-list
- `shared/css/tokens.css` — canonical tokens
- `catalog/pages.json`, `catalog/COVERAGE.md` — catalog and coverage
- `shared/studio/manual-core.js` — data-driven topic renderer
