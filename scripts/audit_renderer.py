#!/usr/bin/env python3
"""Read-only structural audit of generated topic pages.

Scores every catalog topic page against the 11-section CEFR standard
(CONTENT_ARCHITECTURE.md s3) using detectors that accept the encodings found in
the repo (localized ids, alternate classes). Also reports how many pages would
satisfy the minimums enforced by shared/studio/manual-core.js.

Reads catalog/pages.json and the page files. Writes nothing.

Usage: python3 scripts/audit_renderer.py [--json]
"""
import json
import os
import re
import statistics
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG = os.path.join(ROOT, "catalog", "pages.json")

SECTIONS = [
    ("theme",        lambda t: 'class="eyebrow"' in t),
    ("examples",     lambda t: ('class="examples"' in t) or ("gv-open" in t) or ("gv-lines" in t)),
    ("observe",      lambda t: "👀" in t),
    ("ccq",          lambda t: ("ccq-panel" in t) or ("CCQ" in t)),
    ("rule",         lambda t: ('class="table-wrap"' in t) or ("<table" in t)),
    ("think-like",   lambda t: ('class="box native"' in t) or ('class="box why"' in t)),
    ("mistakes",     lambda t: 'class="mflip"' in t),
    ("memory-trick", lambda t: "💡" in t),
    ("connects",     lambda t: 'class="box connect"' in t),
    ("checklist",    lambda t: 'class="check-item"' in t),
    ("quiz",         lambda t: "quiz-panel" in t),
]

EXTRAS = {
    "page-head": 'class="page-head"',
    "outcome-banner": "outcome-banner",
    "gv-open": "gv-open",
    "rule-box": 'class="box rule-box"',
    "pron": "pron-callout",
    "second-examples": None,
    "pager": 'class="pager"',
}

CCQ_RE = re.compile(r'class="ccq-panel"[^>]*?data-quiz=\'(\[.*?\])\'', re.S)
QUIZ_RE = re.compile(r'class="quiz-panel"[^>]*?data-quiz=\'(\[.*?\])\'', re.S)
MIN = {"ccq": 3, "quiz": 3, "mistakes": 2, "checklist": 2}


def load_topics():
    data = json.load(open(CATALOG, encoding="utf-8"))
    idx = {c: i for i, c in enumerate(data["columns"])}
    return [(r[idx["lang"]], r[idx["module"]], r[idx["level"]], r[idx["path"]])
            for r in data["rows"] if r[idx["kind"]] == "topic"]


def item_count(rx, text):
    m = rx.search(text)
    if not m:
        return None
    try:
        return len(json.loads(m.group(1)))
    except Exception:
        return -1


def median(values):
    return statistics.median(values) if values else 0


def main():
    rows = load_topics()
    n = len(rows)
    cov = Counter()
    score_hist = Counter()
    extras = Counter()
    ccq_hist = Counter()
    quiz_hist = Counter()
    min_fail = Counter()
    meets_min = 0
    boiler = 0

    by_module = defaultdict(lambda: {"n": 0, "scores": [], "full": 0, "ge9": 0})
    by_lang = defaultdict(lambda: {"n": 0, "scores": [], "full": 0, "ge9": 0, "thin": 0})
    by_lang_level = defaultdict(lambda: {"n": 0, "scores": [], "full": 0})

    for lang, module, level, rel in rows:
        text = open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace").read()
        if "Voici un exemple clair" in text:
            boiler += 1

        hits = [name for name, fn in SECTIONS if fn(text)]
        for name in hits:
            cov[name] += 1
        score = len(hits)
        score_hist[score] += 1

        for k, needle in EXTRAS.items():
            if needle is None:
                if text.count('class="examples"') >= 2:
                    extras[k] += 1
            elif needle in text:
                extras[k] += 1

        ccq = item_count(CCQ_RE, text)
        quiz = item_count(QUIZ_RE, text)
        ccq_hist[ccq] += 1
        quiz_hist[quiz] += 1
        mflip = text.count('class="mflip"')
        checks = text.count('class="check-item"')

        if (ccq is not None and ccq >= MIN["ccq"]
                and quiz is not None and quiz >= MIN["quiz"]
                and mflip >= MIN["mistakes"] and checks >= MIN["checklist"]):
            meets_min += 1
        for k, ok in (("ccq", ccq is not None and ccq >= 3),
                      ("quiz", quiz is not None and quiz >= 3),
                      ("mistakes", mflip >= 2),
                      ("checklist", checks >= 2)):
            if not ok:
                min_fail[k] += 1

        b = by_module[module]
        b["n"] += 1
        b["scores"].append(score)
        b["full"] += (score == 11)
        b["ge9"] += (score >= 9)

        if module == "grammar":
            b = by_lang[lang]
            b["n"] += 1
            b["scores"].append(score)
            b["full"] += (score == 11)
            b["ge9"] += (score >= 9)
            b["thin"] += (score <= 5)
            bl = by_lang_level[(lang, level)]
            bl["n"] += 1
            bl["scores"].append(score)
            bl["full"] += (score == 11)

    if "--json" in sys.argv:
        print(json.dumps({
            "topics": n, "boilerplate": boiler,
            "coverage": {k: cov[k] for k, _ in SECTIONS},
            "score_hist": {str(k): score_hist[k] for k in sorted(score_hist)},
            "extras": dict(extras),
            "ccq_hist": {str(k): v for k, v in sorted(ccq_hist.items(), key=lambda x: (x[0] is None, x[0]))},
            "quiz_hist": {str(k): v for k, v in sorted(quiz_hist.items(), key=lambda x: (x[0] is None, x[0]))},
            "meets_min": meets_min, "min_fail": dict(min_fail),
            "by_module": {k: {"n": v["n"], "median": median(v["scores"]),
                              "full11": v["full"], "ge9": v["ge9"]}
                          for k, v in sorted(by_module.items())},
            "by_lang": {k: {"n": v["n"], "median": median(v["scores"]),
                            "full11": v["full"], "ge9": v["ge9"], "thin": v["thin"]}
                        for k, v in sorted(by_lang.items())},
            "by_lang_level": {f"{k[0]}/{k[1]}": {"n": v["n"], "median": median(v["scores"]),
                                                 "full11": v["full"]}
                              for k, v in sorted(by_lang_level.items())},
        }, indent=2))
        return

    print(f"topic pages: {n}   boilerplate detector matches: {boiler}")
    print("\n11-section coverage (detectors accept localized/legacy encodings):")
    for i, (name, _) in enumerate(SECTIONS, 1):
        print(f"  {i:2d}. {name:13} {cov[name]:5d}  {100.0 * cov[name] / n:5.1f}%")
    print("\nstructure score (components present, 0-11):")
    for s in sorted(score_hist):
        print(f"  {s:2d}/11 {score_hist[s]:5d}  {100.0 * score_hist[s] / n:5.1f}%")
    print(f"  median: {median([s for s in score_hist.elements()])}")
    print("\nextras:")
    for k in EXTRAS:
        print(f"  {k:16} {extras[k]:5d}  {100.0 * extras[k] / n:5.1f}%")
    print("\nCCQ items:", dict(sorted(ccq_hist.items(), key=lambda x: (x[0] is None, x[0]))))
    print("quiz items:", dict(sorted(quiz_hist.items(), key=lambda x: (x[0] is None, x[0]))))
    print("\nmanual-core.js MIN (ccqs>=3, quiz>=3, mistakes>=2, checklist>=2):")
    print(f"  meets all: {meets_min}  {100.0 * meets_min / n:5.1f}%")
    print(f"  fails at least one: {n - meets_min}  {100.0 * (n - meets_min) / n:5.1f}%")
    for k, v in min_fail.items():
        print(f"    {k} below minimum: {v}")

    print("\nby module:")
    print(f"  {'module':14} {'n':>5} {'median':>7} {'11/11':>7} {'>=9':>7}")
    for k, v in sorted(by_module.items()):
        print(f"  {k:14} {v['n']:5d} {median(v['scores']):7.1f} {v['full']:7d} {v['ge9']:7d}")

    print("\nby language (grammar only):")
    print(f"  {'lang':4} {'n':>5} {'median':>7} {'11/11':>7} {'>=9':>7} {'thin<=5':>8}")
    for k, v in sorted(by_lang.items()):
        print(f"  {k:4} {v['n']:5d} {median(v['scores']):7.1f} {v['full']:7d} {v['ge9']:7d} {v['thin']:8d}")

    print("\ngrammar density by (lang, level) where median < 9:")
    for (lang, level), v in sorted(by_lang_level.items()):
        if median(v["scores"]) < 9:
            print(f"  {lang}/{level:2} n={v['n']:4} median={median(v['scores']):4.1f} 11/11={v['full']}")


if __name__ == "__main__":
    main()
