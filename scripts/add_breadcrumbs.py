#!/usr/bin/env python3
"""Replace the empty #cosy-nav with a static breadcrumb.

The old template left `<nav id="cosy-nav"></nav>` on every page, which is an
empty landmark for screen readers and gives a reader no way back to the level,
module or language hub. The breadcrumb is derived from the path, so it stays
correct when pages move.

Run:
    python3 scripts/add_breadcrumbs.py --apply
    python3 scripts/add_breadcrumbs.py --check
"""
from __future__ import annotations

import html
import os
import posixpath
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANUALS = ROOT / "manuals"
EMPTY_NAV = re.compile(r'<nav id="cosy-nav"[^>]*>\s*</nav>', re.I)
GENERATED_NAV = re.compile(r'<nav id="cosy-nav" aria-label="Breadcrumb">.*?</nav>', re.I | re.S)
H1 = re.compile(r"<h1\b[^>]*>(.*?)</h1>", re.I | re.S)
TAG = re.compile(r"<[^>]+>")
TITLE = re.compile(r"<title\b[^>]*>(.*?)</title>", re.I | re.S)
LEVEL = re.compile(r"^[a-c][12]$")
LANGUAGE_NAMES = {
    "en": "English",
    "fr": "Français",
    "de": "Deutsch",
    "es": "Español",
    "it": "Italiano",
    "ru": "Русский",
    "pt": "Português",
    "el": "Ελληνικά",
    "br": "Brezhoneg",
    "tt": "Татарча",
    "ba": "Башҡортса",
    "cv": "Чӑвашла",
    "hy": "Հայերեն",
    "ka": "ქართული",
}

MODULE_LABELS = {
    "en": {"grammar": "Grammar", "vocabulary": "Vocabulary", "communication": "Communication"},
    "fr": {"grammar": "Grammaire", "vocabulary": "Vocabulaire", "communication": "Communication", "general": "Général", "exam": "Examens", "spoken": "Oral", "professional": "Professionnel", "relocation": "Installation", "travelling": "Voyage", "print": "Impression"},
    "de": {"grammar": "Grammatik", "vocabulary": "Wortschatz", "communication": "Kommunikation", "general": "Allgemein", "exam": "Prüfung", "spoken": "Sprechen", "professional": "Beruf", "relocation": "Umzug", "travelling": "Reisen", "print": "Druck"},
    "es": {"grammar": "Gramática", "vocabulary": "Vocabulario", "communication": "Comunicación", "general": "General", "exam": "Examen", "spoken": "Oral", "professional": "Profesional", "relocation": "Mudanza", "travelling": "Viajes", "print": "Impresión"},
    "it": {"grammar": "Grammatica", "vocabulary": "Vocabolario", "communication": "Comunicazione", "general": "Generale", "exam": "Esame", "spoken": "Orale", "professional": "Professionale", "relocation": "Trasferimento", "travelling": "Viaggi", "print": "Stampa"},
    "pt": {"grammar": "Gramática", "vocabulary": "Vocabulário", "communication": "Comunicação", "general": "Geral", "exam": "Exame", "spoken": "Oral", "professional": "Profissional", "relocation": "Mudança", "travelling": "Viagens", "print": "Impressão"},
    "ru": {"grammar": "Грамматика", "vocabulary": "Лексика", "communication": "Общение", "general": "Общее", "exam": "Экзамен", "spoken": "Говорение", "professional": "Профессиональное", "relocation": "Переезд", "travelling": "Путешествия", "print": "Печать"},
    "el": {"grammar": "Γραμματική", "vocabulary": "Λεξιλόγιο", "communication": "Επικοινωνία", "general": "Γενικά", "exam": "Εξετάσεις", "spoken": "Ομιλία", "professional": "Επαγγελματικά", "relocation": "Μετεγκατάσταση", "travelling": "Ταξίδια", "print": "Εκτύπωση"},
    "br": {"grammar": "Yezhadur", "vocabulary": "Geriaoueg", "communication": "Kemennadennoù", "general": "Hollek", "exam": "Arnod", "spoken": "Komz", "professional": "Micherel", "relocation": "Divroañ", "travelling": "Beajiñ", "print": "Mouladur"},
}
DEFAULT_MODULE_LABELS = {"grammar": "Grammar", "vocabulary": "Words", "communication": "Communication", "general": "General", "exam": "Exam", "spoken": "Speaking", "professional": "Professional", "relocation": "Relocation", "travelling": "Travelling", "print": "Print"}


def module_label(lang: str, module: str) -> str:
    return MODULE_LABELS.get(lang, {}).get(module, DEFAULT_MODULE_LABELS.get(module, module.replace("-", " ").title()))



def text_of(value: str) -> str:
    value = html.unescape(TAG.sub(" ", value))
    return re.sub(r"\s+", " ", value).strip()


def page_title(source: str, fallback: str) -> str:
    match = H1.search(source)
    if match:
        title = text_of(match.group(1))
        if title:
            return title
    match = TITLE.search(source)
    if match:
        title = text_of(match.group(1)).split("·", 1)[0].strip()
        if title:
            return title
    return fallback


def hub_label(lang: str) -> str:
    return LANGUAGE_NAMES.get(lang, lang.upper())


def rel(target: Path, page: Path) -> str:
    return posixpath.relpath(str(target), str(page.parent))


def crumb(label: str, href: str | None, current: bool = False) -> str:
    label = html.escape(label, quote=True)
    if current or not href:
        return f'<li><span aria-current="page">{label}</span></li>'
    return f'<li><a href="{html.escape(href, quote=True)}">{label}</a></li>'


def render(source: str, page: Path) -> str | None:
    parts = page.relative_to(MANUALS).parts
    if len(parts) < 2 or len(parts[0]) != 2:
        return None
    lang = parts[0]
    lang_dir = MANUALS / lang
    module = parts[1] if len(parts) > 2 else None
    level = parts[2] if len(parts) > 3 and LEVEL.match(parts[2]) else None

    crumbs = [crumb("COSYmanuals", rel(ROOT / "index.html", page))]
    lang_hub = lang_dir / "index.html"
    lang_current = page == lang_hub
    crumbs.append(crumb(hub_label(lang), None if lang_current else rel(lang_hub, page), lang_current))

    if module and module in DEFAULT_MODULE_LABELS:
        module_dir = lang_dir / module
        module_index = module_dir / "index.html"
        module_current = page == module_index
        if module_index.is_file():
            crumbs.append(crumb(module_label(lang, module), None if module_current else rel(module_index, page), module_current))
        else:
            crumbs.append(crumb(module_label(lang, module), None, module_current))

        if level:
            level_index = module_dir / level / "index.html"
            level_current = page == level_index
            if level_index.is_file():
                crumbs.append(crumb(level.upper(), None if level_current else rel(level_index, page), level_current))
            else:
                crumbs.append(crumb(level.upper(), None, level_current))

    if not (lang_current or (module and page == lang_dir / module / "index.html") or (module and level and page == lang_dir / module / level / "index.html")):
        title = page_title(source, page.stem.replace("-", " ").title())
        if len(title) > 72:
            title = title[:69].rstrip() + "…"
        crumbs.append(crumb(title, None, True))

    body = "\n".join("    " + item for item in crumbs)
    return f'''<nav id="cosy-nav" aria-label="Breadcrumb">
  <ol class="breadcrumb">
{body}
  </ol>
</nav>'''


def _load_localizer():
    import importlib.util
    os.chdir(ROOT)
    spec = importlib.util.spec_from_file_location("localize_ui", ROOT / "scripts" / "localize_ui.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> None:
    apply = "--apply" in sys.argv
    check = "--check" in sys.argv
    lu = _load_localizer()
    changed = 0
    still_empty = []
    stale = []
    for page in sorted(MANUALS.rglob("*.html")):
        source = page.read_text(encoding="utf-8", errors="replace")
        match = GENERATED_NAV.search(source) or EMPTY_NAV.search(source)
        if not match:
            continue
        replacement = render(source, page)
        if replacement is None:
            continue
        lang = page.relative_to(MANUALS).parts[0]
        replacement = lu.process(replacement, lang, {"replaced": Counter(), "missing": Counter(), "deduped": 0})
        if source[match.start():match.end()] == replacement:
            continue
        changed += 1
        if apply:
            page.write_text(source[:match.start()] + replacement + source[match.end():], encoding="utf-8")
        elif match.re is EMPTY_NAV:
            still_empty.append(str(page.relative_to(ROOT)))
        else:
            stale.append(str(page.relative_to(ROOT)))
    if check:
        if still_empty:
            print("empty #cosy-nav remains on:")
            print(*still_empty[:20], sep="\n  ")
            raise SystemExit(f"{len(still_empty)} page(s) need a breadcrumb")
        if stale:
            print("stale breadcrumbs on:")
            print(*stale[:20], sep="\n  ")
            raise SystemExit(f"{len(stale)} page(s) need regenerating")
        print("breadcrumbs: current")
        return
    print(f"breadcrumbs: {changed} page(s) {'updated' if apply else 'would change'}")


if __name__ == "__main__":
    main()
