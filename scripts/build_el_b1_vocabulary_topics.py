#!/usr/bin/env python3
"""Build five Greek B1 vocabulary topic pages from COSYdictionary entries."""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "manuals" / "el" / "vocabulary" / "b1" / "topics"

TOPICS = [
    ("work", "Εργασία και Καριέρα", "Λεξιλόγιο για επαγγέλματα, δεξιότητες και εργασιακές σχέσεις."),
    ("environment", "Περιβάλλον και Βιωσιμότητα", "Λέξεις για το κλίμα, την ενέργεια και την προστασία του περιβάλλοντος."),
    ("technology", "Τεχνολογία και Ψηφιακός Κόσμος", "Λεξιλόγιο για συσκευές, δεδομένα και ψηφιακές υπηρεσίες."),
    ("health", "Υγεία και Ευεξία", "Λέξεις για σωματική και ψυχική υγεία, πρόληψη και θεραπεία."),
    ("society", "Κοινωνία και Πολιτισμός", "Λεξιλόγιο για κοινωνικές αλλαγές, θεσμούς και πολιτισμό."),
]

FORM_LABELS = {
    "noun": "ουσ.",
    "verb": "ρήμα",
    "adjective": "επίθ.",
    "adverb": "επίρρ.",
    "phrase": "έκφραση",
    "preposition": "πρόθ.",
    "conjunction": "σύνδ.",
}

GENDER_LABELS = {"masculine": "αρσ.", "feminine": "θηλ.", "neuter": "ουδ."}


def esc(value: str) -> str:
    return html.escape(str(value), quote=False)


def load_entries(cosydictionary: Path, theme: str) -> list[dict]:
    entries: list[dict] = []
    for path in sorted((cosydictionary / "vocabulary" / "el" / "b1").rglob("*.json")):
        if path.name.endswith(("-index.json", "index.json")):
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            data = data.get("entries", [])
        for entry in data:
            if entry.get("theme") == theme and entry.get("level", "").lower() == "b1":
                entries.append(entry)
    seen, unique = set(), []
    for entry in entries:
        if entry.get("id") not in seen:
            seen.add(entry.get("id"))
            unique.append(entry)
    return sorted(unique, key=lambda item: (item.get("word") or "").lower())


def form_label(entry: dict) -> str:
    label = FORM_LABELS.get(entry.get("form", ""), entry.get("form", ""))
    gender = GENDER_LABELS.get(entry.get("gender", ""))
    return f"{label} {gender}".strip()


def word_label(entry: dict) -> str:
    word = entry.get("word", "")
    article = entry.get("article", "")
    return f"{article} {word}".strip() if article else word


def page(slug: str, title: str, subtitle: str, entries: list[dict]) -> str:
    rows = []
    for entry in entries[:12]:
        definition = (entry.get("definitions") or [""])[0]
        example = (entry.get("examples") or [""])[0]
        transcription = entry.get("transcription", "")
        word = esc(word_label(entry))
        if transcription:
            word += f' <span class="transcription">{esc(transcription)}</span>'
        rows.append(
            f"<tr><td><strong>{word}</strong></td><td>{esc(form_label(entry))}</td>"
            f"<td>{esc(definition)}</td><td>{esc(example)}</td></tr>"
        )
    return f'''<!doctype html>
<html lang="el" data-lang-theme="el">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · Ελληνικό Λεξιλόγιο B1</title>
<meta name="description" content="{esc(subtitle)}">
<link rel="stylesheet" href="../../../../../shared/styles/lang-accents.css">
<link rel="stylesheet" href="../assets/style.css">
<link rel="stylesheet" href="../../../../../shared/styles/manual-look.css">
<link rel="stylesheet" href="../../../../../shared/vendor/ecosystem-strip/ecosystem-strip.css?v=20261202-3">
<link rel="canonical" href="https://cosylanguages.github.io/COSYmanuals/manuals/el/vocabulary/b1/topics/{slug}.html">
<link rel="icon" href="../../../../../favicon.svg" type="image/svg+xml">
</head>
<body>
<div data-ecosystem-strip data-self="manuals"></div>
<header class="topbar">
  <div class="topbar-inner">
    <a href="../index.html">← Ελληνικό Λεξιλόγιο (B1)</a>
    <a href="../../../index.html">Hub Ελληνικά B1</a>
  </div>
</header>
<main data-level="B1" class="container">
  <div class="page-head">
    <span class="eyebrow">Θεματική Ενότητα</span>
    <h1>{esc(title)}</h1>
    <p class="subtitle">{esc(subtitle)}</p>
  </div>
  <table class="vocab-table">
    <thead><tr><th scope="col">Λέξη / Έκφραση</th><th scope="col">Μέρος του λόγου</th><th scope="col">Σημασία</th><th scope="col">Παράδειγμα</th></tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table>
  <p class="pager"><a class="prev" href="../index.html">← Επιστροφή στο λεξιλόγιο B1</a></p>
</main>
<footer style="background: var(--blue-900); color: #e0f2fe; padding: 24px; text-align: center; font-size: 14px; margin-top: 60px;">
  <div>&copy; 2026 COSYlanguages · Ελληνικό Λεξιλόγιο Επίπεδο B1</div>
</footer>
<script src="../../../../../shared/vendor/ecosystem-strip/ecosystem-strip.js?v=20261202-3" defer></script>
</body>
</html>
'''


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cosydictionary", type=Path, default=ROOT.parent / "COSYdictionary")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    for slug, title, subtitle in TOPICS:
        entries = load_entries(args.cosydictionary, slug)
        if not entries:
            raise SystemExit(f"no B1 entries for theme {slug}")
        path = OUT / f"{slug}.html"
        path.write_text(page(slug, title, subtitle, entries), encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT)} ({min(len(entries), 12)} rows)")


if __name__ == "__main__":
    main()
