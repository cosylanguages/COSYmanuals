#!/usr/bin/env python3
"""Scaffold the two grammar-full sections that most topic pages lack.

The grammar-full contract requires 11 sections; almost every grammar topic page
is missing ``observe`` (👀) and 476 also lack ``memory-trick`` (💡). This script
inserts those two blocks with the localized headings from
config/topic_sections.json and a short generic prompt per language. The prompt
is a placeholder: a topic author replaces it with topic-specific copy.

Idempotent: pages that already contain 👀 / class="box memory" are skipped.

Run:
    python3 scripts/scaffold_full_profile.py            # dry run
    python3 scripts/scaffold_full_profile.py --apply    # rewrite pages
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANUALS = ROOT / "manuals"
PACKS = json.load(open(ROOT / "config" / "topic_sections.json", encoding="utf-8"))["labels"]["packs"]

OBSERVE_PROMPT = {
    "en": "Look at the examples above and describe the pattern you notice.",
    "fr": "Observez les exemples ci-dessus et décrivez la structure que vous remarquez.",
    "de": "Betrachten Sie die Beispiele oben und beschreiben Sie das Muster, das Ihnen auffällt.",
    "es": "Observe los ejemplos anteriores y describa el patrón que nota.",
    "it": "Osserva gli esempi qui sopra e descrivi lo schema che noti.",
    "pt": "Observe os exemplos acima e descreva o padrão que percebe.",
    "ru": "Посмотрите на примеры выше и опишите замеченную закономерность.",
    "el": "Παρατηρήστε τα παραδείγματα παραπάνω και περιγράψτε το μοτίβο που εντοπίζετε.",
    "ba": "Өҫтәге миҫалдарға ҡарағыҙ һәм күргән законлыҡты тасуирлағыҙ.",
    "br": "Sellit ouzh ar skouerioù a-us ha deskrivit ar patrom a welit.",
    "cv": "Ҫӳлти тӗслӗхсене пӑхӑр та курнӑ йӗркене ҫырса кӑтартӑр.",
    "hy": "Նայեք վերևի օրինակներին և նկարագրեք ձեր նկատած օրինաչափությունը:",
    "ka": "დააკვირდით ზემოთ მოცემულ მაგალითებს და აღწერეთ შემჩნეული ნიმუში.",
    "tt": "Өстәге мисалларга карагыз һәм күргән закончалыкны тасвирлагыз.",
}
MEMORY_PROMPT = {
    "en": "Link this rule to a phrase you already know and repeat it aloud.",
    "fr": "Reliez cette règle à une phrase que vous connaissez déjà et répétez-la à voix haute.",
    "de": "Verknüpfen Sie diese Regel mit einem Satz, den Sie bereits kennen, und sprechen Sie ihn laut nach.",
    "es": "Relacione esta regla con una frase que ya conoce y repítala en voz alta.",
    "it": "Collega questa regola a una frase che già conosci e ripetila ad alta voce.",
    "pt": "Associe esta regra a uma frase que já conhece e repita-a em voz alta.",
    "ru": "Свяжите это правило с уже знакомой фразой и повторите её вслух.",
    "el": "Συνδέστε αυτόν τον κανόνα με μια φράση που ήδη γνωρίζετε και επαναλάβετέ την φωναχτά.",
    "ba": "Был ҡағиҙәне белгән фраза менән бәйләгеҙ һәм ҡысҡырып ҡабатлағыҙ.",
    "br": "Liamm ar reolenn-mañ ouzh ur frazenn a anavezit dija ha lavarit anezhi a vouezh uhel.",
    "cv": "Ку правилӑна пӗлетӗр фразӑпа ҫыхӑнтарӑр та сассипе кайран калӑр.",
    "hy": "Կապեք այս կանոնը ձեզ արդեն ծանոթ արտահայտության հետ և բարձրաձայն կրկնեք այն:",
    "ka": "დაუკავშირეთ ეს წესი უკვე ნაცნობ წინადადებას და ხმამაღლა გაიმეორეთ.",
    "tt": "Бу кагыйдәне белгән фраза белән бәйләгез һәм кычкырып кабатлагыз.",
}

EXAMPLES = re.compile(r'<section class="examples">.*?</section>', re.S)
OBSERVE_ANCHOR = re.compile(r'(<div class="table-wrap"|<table|<div class="ccq-panel"|</main>)', re.I)
MEMORY_ANCHOR = re.compile(r'(<div class="checklist"|<label class="check-item"|<div class="quiz-panel"|</main>)', re.I)


def scaffold(source: str, lang: str) -> str | None:
    changed = False
    if "👀" not in source:
        title = PACKS.get(lang, {}).get("observeTitle", "👀")
        body = OBSERVE_PROMPT.get(lang, OBSERVE_PROMPT["en"])
        block = f'<div class="box notice"><h3>{title}</h3><p>{body}</p></div>'
        m = EXAMPLES.search(source)
        if m:
            source = source[:m.end()] + "\n" + block + source[m.end():]
            changed = True
        else:
            m = OBSERVE_ANCHOR.search(source)
            if m:
                source = source[:m.start()] + block + "\n" + source[m.start():]
                changed = True
    if 'class="box memory"' not in source:
        title = PACKS.get(lang, {}).get("memoryTitle", "💡 Memory trick")
        body = MEMORY_PROMPT.get(lang, MEMORY_PROMPT["en"])
        block = f'<div class="box memory"><h3>{title}</h3><p>{body}</p></div>'
        m = MEMORY_ANCHOR.search(source)
        if m:
            source = source[:m.start()] + block + "\n" + source[m.start():]
            changed = True
    return source if changed else None


def main() -> None:
    apply = "--apply" in sys.argv
    pages = sorted(MANUALS.glob("*/grammar/*/topics/*.html"))
    n = 0
    for p in pages:
        lang = p.relative_to(MANUALS).parts[0]
        if lang not in PACKS:
            continue
        src = p.read_text(encoding="utf-8", errors="surrogateescape")
        out = scaffold(src, lang)
        if out is None:
            continue
        n += 1
        if apply:
            p.write_text(out, encoding="utf-8", errors="surrogateescape")
    print(f"{n} page(s) {'updated' if apply else 'would change'}")


if __name__ == "__main__":
    main()
