#!/usr/bin/env python3
"""Generate the COSYmanuals library shell from the page catalog.

  python3 scripts/build_library.py

Writes, all inside library/:
  index.html     static shell + book cards (works with JS off; JS only filters)
  library.json   the view-model the page was built from
  library.css    appearance for the library layer only

The catalog (catalog/pages.json) is the only input. Nothing under manuals/ is
read or written. The library is a presentation layer over existing pages, so
every card links to a page that already exists.

Revert by deleting the library/ directory. Deterministic output (sorted), so a
diff shows real changes only.
"""

import collections
import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG = os.path.join(ROOT, "catalog", "pages.json")
OUTDIR = os.path.join(ROOT, "library")

LEVELS = ["a1", "a2", "b1", "b2", "c1", "c2"]
MODULES = ["grammar", "vocabulary", "communication"]
TRACKS = ["general", "spoken", "exam", "professional", "travelling", "relocation"]

MODULE_LABELS = {"grammar": "Grammar", "vocabulary": "Vocabulary", "communication": "Communication"}
TRACK_LABELS = {
    "general": "General", "spoken": "Spoken", "exam": "Exam",
    "professional": "Professional", "travelling": "Travelling", "relocation": "Relocation",
}

# Order follows the README's language list; printed codes instead of flags.
LANG_INFO = [
    ("en", "English", "EN"),
    ("fr", "French", "FR"),
    ("ru", "Russian", "RU"),
    ("de", "German", "DE"),
    ("es", "Spanish", "ES"),
    ("it", "Italian", "IT"),
    ("pt", "Portuguese", "PT"),
    ("el", "Greek", "EL"),
    ("hy", "Armenian", "HY"),
    ("ka", "Georgian", "KA"),
    ("ba", "Bashkir", "BA"),
    ("br", "Breton", "BR"),
    ("cv", "Chuvash", "CV"),
    ("tt", "Tatar", "TT"),
]
LANG_ORDER = [code for code, _, _ in LANG_INFO]
LANG_BY_CODE = {code: (name, flag) for code, name, flag in LANG_INFO}

SKIPPED = []


def esc(value):
    return html.escape(str(value if value is not None else ""), quote=True)


def exists(rel_path):
    return os.path.exists(os.path.join(ROOT, rel_path))


def load_rows():
    with open(CATALOG, encoding="utf-8") as fh:
        data = json.load(fh)
    cols = data["columns"]
    return [dict(zip(cols, row)) for row in data["rows"]]


def build_model(rows):
    real = [r for r in rows if r["status"] == "real"]

    for r in rows:
        if r["kind"] == "hub" and r["lang"] and r["level"] and r["status"] != "real":
            SKIPPED.append("%s/%s/%s %s (%s)" % (
                r["lang"], r["module"] or r["track"], r["level"], r["path"], r["status"]))

    topic_count = collections.Counter()
    unit_count = collections.Counter()
    track_manual_count = collections.Counter()
    for r in real:
        if r["kind"] == "topic":
            topic_count[(r["lang"], r["module"], r["level"])] += 1
        elif r["kind"] == "unit":
            unit_count[(r["lang"], r["module"], r["level"])] += 1
        elif r["kind"] == "track-manual":
            track_manual_count[(r["lang"], r["track"], r["level"])] += 1

    languages = []
    for code in LANG_ORDER:
        modules, tracks = [], []
        for r in real:
            if r["kind"] != "hub" or r["lang"] != code or not r["level"]:
                continue
            # Generated dictionary hubs duplicate the curated vocabulary hub card.
            if "/generated/" in r["path"]:
                continue
            if r["module"]:
                count = topic_count[(code, r["module"], r["level"])]
                extra = unit_count[(code, r["module"], r["level"])]
                if count:
                    meta = "%d topic%s" % (count, "" if count == 1 else "s")
                elif extra:
                    meta = "%d unit%s" % (extra, "" if extra == 1 else "s")
                else:
                    meta = "Index"
                modules.append({
                    "label": MODULE_LABELS.get(r["module"], r["module"].title()),
                    "level": r["level"].upper(),
                    "path": r["path"],
                    "meta": meta,
                    "_sort": (MODULES.index(r["module"]) if r["module"] in MODULES else 99,
                              LEVELS.index(r["level"]) if r["level"] in LEVELS else 99),
                })
            elif r["track"]:
                count = track_manual_count[(code, r["track"], r["level"])]
                meta = "%d manual%s" % (count, "" if count == 1 else "s") if count else "Index"
                tracks.append({
                    "label": TRACK_LABELS.get(r["track"], r["track"].title()),
                    "level": r["level"].upper(),
                    "path": r["path"],
                    "meta": meta,
                    "_sort": (TRACKS.index(r["track"]) if r["track"] in TRACKS else 99,
                              LEVELS.index(r["level"]) if r["level"] in LEVELS else 99),
                })
        if not modules and not tracks:
            continue
        modules.sort(key=lambda b: b["_sort"])
        tracks.sort(key=lambda b: b["_sort"])
        for book in modules + tracks:
            del book["_sort"]

        name, flag = LANG_BY_CODE.get(code, (code.upper(), ""))
        home = "manuals/%s/index.html" % code
        print_index = "manuals/%s/print/index.html" % code
        teacher = "manuals/%s/teacher-access.html" % code
        languages.append({
            "code": code,
            "name": name,
            "flag": flag,
            "home": home if exists(home) else None,
            "print": print_index if exists(print_index) else None,
            "teacher": teacher if exists(teacher) else None,
            "modules": modules,
            "tracks": tracks,
        })
    return languages


def book_card(book):
    return (
        '<a class="lib-book" data-level="{level}" href="../{path}">'
        '<span class="lib-book-level">{lvl}</span>'
        '<span class="lib-book-title">{title}</span>'
        '<span class="lib-book-meta">{meta}</span>'
        "</a>"
    ).format(
        level=esc(book["level"].lower()),
        path=esc(book["path"]),
        lvl=esc(book["level"]),
        title=esc(book["label"]),
        meta=esc(book["meta"]),
    )


def group(title, books):
    if not books:
        return ""
    return (
        '<div class="lib-group">'
        '<h3 class="lib-group-title">{title}</h3>'
        '<div class="lib-grid">{cards}</div>'
        "</div>"
    ).format(title=esc(title), cards="".join(book_card(b) for b in books))


def language_section(lang):
    extras = []
    if lang["home"]:
        extras.append('<a href="../%s">Language home</a>' % esc(lang["home"]))
    if lang["print"]:
        extras.append('<a href="../%s">Print booklets</a>' % esc(lang["print"]))
    if lang["teacher"]:
        extras.append('<a href="../%s">Teacher access</a>' % esc(lang["teacher"]))
    book_total = len(lang["modules"]) + len(lang["tracks"])
    return (
        '<section class="lib-lang" id="lang-{code}" data-lang="{code}">'
        '<header class="lib-lang-head">'
        '<h2><span aria-hidden="true">{flag}</span> {name} '
        '<span class="lib-lang-count">{total} book{s}</span></h2>'
        '<nav class="lib-lang-links" aria-label="{name} links">{extras}</nav>'
        "</header>"
        "{groups}"
        "</section>"
    ).format(
        code=esc(lang["code"]),
        flag=esc(lang["flag"]),
        name=esc(lang["name"]),
        total=book_total,
        s="" if book_total == 1 else "s",
        extras='<span class="lib-sep" aria-hidden="true">·</span>'.join(extras),
        groups=group("Reference manuals", lang["modules"]) + group("Course tracks", lang["tracks"]),
    )


LIBRARY_CSS = """/* Generated by scripts/build_library.py. Library layer only. */
[hidden] { display: none !important; }

/* the catalogue is a wide printed sheet, not the 760px reading column */
main.container { max-width: 1100px !important; }

header.manual-header {
  background: var(--ml-paper, #faf7f2);
  border-bottom: 3px double var(--ml-strong, #292524);
  box-shadow: none;
}
header.manual-header .logo-badge span {
  font-family: var(--ml-display, Georgia, serif);
  font-weight: 800;
  letter-spacing: -.01em;
  color: var(--ml-ink, #1c1917);
}
.lib-theme-toggle {
  border: 2px solid var(--ml-strong, #292524) !important;
  border-radius: 3px !important;
  background: var(--ml-card, #fff) !important;
  color: var(--ml-ink, #1c1917) !important;
  font: 700 .72rem var(--ml-body, system-ui) !important;
  letter-spacing: .08em;
  text-transform: uppercase;
  padding: 6px 10px !important;
  box-shadow: 2px 2px 0 var(--ml-strong, #292524);
}

.lib-nav {
  display: flex; flex-wrap: wrap; gap: 4px 20px;
  max-width: 1100px; margin: 0 auto; padding: 12px 1.5rem;
  border-bottom: 1px solid var(--ml-rule, #e2dacd);
  font: 700 .74rem var(--ml-body, system-ui);
  letter-spacing: .1em; text-transform: uppercase;
}
.lib-nav a { color: var(--ml-ink2, #44403c); text-decoration: none; border-bottom: 2px solid transparent; padding-bottom: 2px; }
.lib-nav a:hover, .lib-nav a:focus-visible { color: var(--ml-ink, #1c1917); border-bottom-color: var(--ml-accent, #0d6e66); text-decoration: none; }

.lib-toolbar {
  display: flex; flex-wrap: wrap; gap: 10px;
  align-items: center; margin: 26px 0 8px;
  padding: 14px 0;
  border-top: 1px solid var(--ml-rule, #e2dacd);
  border-bottom: 1px solid var(--ml-rule, #e2dacd);
}
.lib-toolbar label {
  font: 700 .66rem var(--ml-body, system-ui);
  letter-spacing: .14em; text-transform: uppercase;
  color: var(--ml-muted, #6f6862);
}
.lib-toolbar input, .lib-toolbar select {
  font: 600 .9rem var(--ml-body, system-ui);
  padding: 8px 10px;
  border-radius: 3px;
  border: 2px solid var(--ml-strong, #292524);
  background: var(--ml-card, #fff);
  color: var(--ml-ink, #1c1917);
}
.lib-toolbar input:focus, .lib-toolbar select:focus { outline: 2px solid var(--ml-accent, #0d6e66); outline-offset: 1px; }
.lib-toolbar input[type="search"] { min-width: 16rem; flex: 1 1 16rem; }
.lib-count { margin-left: auto; font: 700 .72rem var(--ml-body, system-ui); letter-spacing: .08em; text-transform: uppercase; color: var(--ml-muted, #6f6862); }

.lib-lang { margin: 34px 0 0; padding-top: 18px; border-top: 3px double var(--ml-strong, #292524); }
.lib-lang-head { padding-bottom: 10px; border-bottom: 1px solid var(--ml-rule, #e2dacd); }
.lib-lang-head h2 {
  margin: 0 0 6px;
  font-family: var(--ml-display, Georgia, serif);
  font-weight: 800; font-size: clamp(1.5rem, 3vw, 2rem);
  line-height: 1.05; color: var(--ml-ink, #1c1917);
}
.lib-lang-head h2 > span[aria-hidden] {
  display: inline-block;
  margin-right: 10px;
  padding: 3px 7px;
  border: 2px solid var(--ml-strong, #292524);
  border-radius: 2px;
  background: var(--ml-aged, #f3ede4);
  font: 700 .72rem var(--ml-body, system-ui);
  letter-spacing: .12em;
  vertical-align: .18em;
}
.lib-lang-count { font: 600 .8rem var(--ml-body, system-ui); color: var(--ml-muted, #6f6862); font-weight: 500; }
.lib-lang-links { font: 700 .68rem var(--ml-body, system-ui); letter-spacing: .08em; text-transform: uppercase; }
.lib-lang-links a { color: var(--ml-accent, #0d6e66); text-decoration: none; }
.lib-lang-links a:hover { text-decoration: underline; }
.lib-sep { margin: 0 7px; color: var(--ml-muted, #6f6862); }

.lib-group-title {
  margin: 22px 0 10px;
  font: 700 .66rem var(--ml-body, system-ui);
  letter-spacing: .15em; text-transform: uppercase;
  color: var(--ml-muted, #6f6862);
}
.lib-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(176px, 1fr)); gap: 10px; }

.lib-book {
  display: flex; flex-direction: column; gap: 2px;
  padding: 12px 13px 11px 17px;
  border: 2px solid var(--ml-strong, #292524);
  border-left: 6px solid var(--ml-accent, #0d6e66);
  border-radius: 3px;
  background: var(--ml-card, #fff);
  text-decoration: none; color: inherit;
  box-shadow: 3px 3px 0 rgba(28,25,23,.12);
  transition: transform .12s ease, box-shadow .12s ease;
}
.lib-book:hover, .lib-book:focus-visible {
  transform: translate(-1px, -1px);
  box-shadow: 4px 4px 0 rgba(28,25,23,.18);
  text-decoration: none;
}
.lib-book[data-level="a1"] { border-left-color: var(--ml-lv-a1, #0d6e66); }
.lib-book[data-level="a2"] { border-left-color: var(--ml-lv-a2, #1d4f91); }
.lib-book[data-level="b1"] { border-left-color: var(--ml-lv-b1, #a15c07); }
.lib-book[data-level="b2"] { border-left-color: var(--ml-lv-b2, #be123c); }
.lib-book[data-level="c1"] { border-left-color: var(--ml-lv-c1, #6b3fa0); }
.lib-book[data-level="c2"] { border-left-color: var(--ml-lv-c2, #44403c); }

.lib-book-level { font: 700 .62rem var(--ml-body, system-ui); letter-spacing: .14em; color: var(--ml-muted, #6f6862); }
.lib-book-title { font-family: var(--ml-display, Georgia, serif); font-weight: 800; font-size: 1.02rem; line-height: 1.15; color: var(--ml-ink, #1c1917); }
.lib-book-meta { font-size: .78rem; color: var(--ml-muted, #6f6862); }

.lib-footer {
  margin-top: 44px; padding-top: 14px;
  border-top: 3px double var(--ml-strong, #292524);
  font-size: .78rem; color: var(--ml-muted, #6f6862);
}

@media (max-width: 640px) {
  .lib-count { margin-left: 0; }
  .lib-book { padding-left: 14px; }
}

@media print {
  .lib-toolbar, .lib-lang-links, .lib-theme-toggle, .lib-nav { display: none !important; }
  .lib-book { break-inside: avoid; box-shadow: none; }
}
"""

LIBRARY_JS = """(function () {
  "use strict";
  var root = document.documentElement;
  var toggle = document.getElementById("lib-theme");
  var saved = null;
  try { saved = localStorage.getItem("cosy-theme"); } catch (e) {}
  if (saved) root.setAttribute("data-theme", saved);
  if (toggle) toggle.addEventListener("click", function () {
    var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", next);
    try { localStorage.setItem("cosy-theme", next); } catch (e) {}
  });

  var search = document.getElementById("lib-search");
  var langSel = document.getElementById("lib-lang-filter");
  var levelSel = document.getElementById("lib-level-filter");
  var count = document.getElementById("lib-count");
  if (!search || !langSel || !levelSel || !count) return;

  function apply() {
    var q = search.value.trim().toLowerCase();
    var lang = langSel.value, level = levelSel.value, shown = 0;
    var sections = document.querySelectorAll(".lib-lang");
    for (var i = 0; i < sections.length; i++) {
      var sec = sections[i], visible = 0;
      var cards = sec.querySelectorAll(".lib-book");
      for (var j = 0; j < cards.length; j++) {
        var card = cards[j];
        var ok = (lang === "all" || sec.getAttribute("data-lang") === lang) &&
                 (level === "all" || card.getAttribute("data-level") === level) &&
                 (!q || card.textContent.toLowerCase().indexOf(q) !== -1);
        card.hidden = !ok;
        if (ok) visible++;
      }
      var groups = sec.querySelectorAll(".lib-group");
      for (var g = 0; g < groups.length; g++) {
        groups[g].hidden = !groups[g].querySelector(".lib-book:not([hidden])");
      }
      sec.hidden = visible === 0;
      shown += visible;
    }
    count.textContent = shown + (shown === 1 ? " book" : " books");
  }
  search.addEventListener("input", apply);
  langSel.addEventListener("change", apply);
  levelSel.addEventListener("change", apply);
  apply();
})();
"""


def render_html(languages, generated_at, total_topics):
    total_books = sum(len(l["modules"]) + len(l["tracks"]) for l in languages)
    lang_options = "".join(
        '<option value="%s">%s %s</option>' % (esc(l["code"]), esc(l["flag"]), esc(l["name"]))
        for l in languages
    )
    level_options = "".join(
        '<option value="%s">%s</option>' % (lv, lv.upper()) for lv in LEVELS
    )
    sections = "\n".join(language_section(l) for l in languages)

    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>COSYmanuals Library</title>
<meta name="description" content="The COSYmanuals library: grammar, vocabulary and communication manuals across 14 languages, in one shell.">
<link rel="canonical" href="https://cosylanguages.github.io/COSYmanuals/library/">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<!-- GENERATED by scripts/build_library.py from catalog/pages.json. Do not edit by hand. -->
<link rel="stylesheet" href="../shared/vendor/ecosystem-strip/ecosystem-strip.css?v=20261202-3">
<link rel="stylesheet" href="../shared/styles/tokens.css">
<link rel="stylesheet" href="../shared/styles/base.css">
<link rel="stylesheet" href="../shared/styles/components.css">
<link rel="stylesheet" href="../shared/styles/layout.css">
<link rel="stylesheet" href="../shared/styles/manual-look.css">
<link rel="stylesheet" href="library.css">
</head>
<body>
<div data-ecosystem-strip data-self="manuals"></div>

<header class="manual-header">
  <div class="header-content">
    <div class="logo-badge"><span>COSYmanuals Library</span></div>
    <button id="lib-theme" class="lib-theme-toggle" type="button" aria-label="Toggle dark mode">Theme</button>
  </div>
</header>

<nav class="lib-nav" aria-label="Library navigation">
  <a href="../index.html">Home</a>
  <a href="../manuals/index.html">Manuals</a>
  <a href="../catalog/index.html">Catalog</a>
  <a href="#languages">Languages</a>
</nav>

<main class="container" id="languages">
  <div class="page-head">
    <span class="eyebrow">Library</span>
    <h1>One shell, many manuals</h1>
    <p class="subtitle">Grammar, vocabulary and communication reference books, plus course tracks, across {n_langs} languages. Every book opens an existing manual page.</p>
  </div>

  <div class="lib-toolbar" role="search" aria-label="Filter books">
    <label for="lib-search">Search</label>
    <input id="lib-search" type="search" placeholder="Book title or level…" autocomplete="off">
    <label for="lib-lang-filter">Language</label>
    <select id="lib-lang-filter"><option value="all">All languages</option>{lang_options}</select>
    <label for="lib-level-filter">Level</label>
    <select id="lib-level-filter"><option value="all">All levels</option>{level_options}</select>
    <span id="lib-count" class="lib-count" aria-live="polite">{total_books} books</span>
  </div>

  {sections}

  <footer class="lib-footer">
    <p>{total_books} books across {n_langs} languages · {total_topics} written topics.
    Generated {generated_at} from <code>catalog/pages.json</code> by <code>scripts/build_library.py</code>.
    Content lives at its original URLs; this page only links to it.</p>
  </footer>
</main>

<script src="../shared/vendor/ecosystem-strip/ecosystem-strip.js?v=20261202-3" defer></script>
<script>
{js}
</script>
</body>
</html>
""".format(
        n_langs=len(languages),
        lang_options=lang_options,
        level_options=level_options,
        total_books=total_books,
        total_topics=total_topics,
        sections=sections,
        generated_at=esc(generated_at),
        js=LIBRARY_JS,
    )


def main():
    rows = load_rows()
    languages = build_model(rows)
    total_topics = sum(1 for r in rows if r["kind"] == "topic" and r["status"] == "real")
    model = {
        "generated_from": "catalog/pages.json",
        "generated_at": GENERATED_AT,
        "languages": languages,
    }
    os.makedirs(OUTDIR, exist_ok=True)
    with open(os.path.join(OUTDIR, "library.css"), "w", encoding="utf-8") as fh:
        fh.write(LIBRARY_CSS)
    with open(os.path.join(OUTDIR, "library.json"), "w", encoding="utf-8") as fh:
        json.dump(model, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")
    with open(os.path.join(OUTDIR, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(render_html(languages, GENERATED_AT, total_topics))

    total_books = sum(len(l["modules"]) + len(l["tracks"]) for l in languages)
    print("library: %d languages, %d books, %d topics -> %s" % (
        len(languages), total_books, total_topics, os.path.relpath(OUTDIR, ROOT)))
    if SKIPPED:
        print("skipped %d level hub(s) that are not real pages:" % len(SKIPPED))
        for line in SKIPPED:
            print("  - " + line)


# Fixed so output is deterministic; bump when the library is regenerated.
GENERATED_AT = "2026-12-01"

if __name__ == "__main__":
    main()
