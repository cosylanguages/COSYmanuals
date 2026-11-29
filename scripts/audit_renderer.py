#!/usr/bin/env python3
"""Read-only structural audit of generated topic pages.

The section contract lives in config/topic_sections.json. This script scores
every catalog topic page against it using detectors that accept the encodings
found in the repo (localized ids, alternate classes), and reports how many
pages would satisfy the studio renderer's minimums.

Reads catalog/pages.json and the page files. The only write is an explicit
`--write-baseline`.

Usage:
  python3 scripts/audit_renderer.py                 # human report
  python3 scripts/audit_renderer.py --json          # machine report
  python3 scripts/audit_renderer.py --write-baseline
  python3 scripts/audit_renderer.py --check-baseline            # report only
  python3 scripts/audit_renderer.py --check-baseline --strict-baseline
"""
import html
import json
import os
import re
import statistics
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG = os.path.join(ROOT, "catalog", "pages.json")
CONTRACT_PATH = os.path.join(ROOT, "config", "topic_sections.json")
BASELINE_PATH = os.path.join(ROOT, "config", "topic_baseline.json")
REL_CONTRACT = "config/topic_sections.json"


def load_contract():
    return json.load(open(CONTRACT_PATH, encoding="utf-8"))


def load_topics():
    data = json.load(open(CATALOG, encoding="utf-8"))
    idx = {c: i for i, c in enumerate(data["columns"])}
    return [(r[idx["lang"]], r[idx["module"]], r[idx["level"]], r[idx["path"]])
            for r in data["rows"] if r[idx["kind"]] == "topic"]


def panel_regex(spec):
    return re.compile(
        r'class="%s"[^>]*?%s=\'(\[.*?\])\''
        % (re.escape(spec["class"]), re.escape(spec["attribute"])),
        re.S,
    )


def item_count(rx, text):
    m = rx.search(text)
    if not m:
        return None
    try:
        return len(json.loads(html.unescape(m.group(1))))
    except Exception:
        return -1


def has_extra(spec, text):
    if isinstance(spec, dict):
        return text.count(spec["count_of"]) >= spec["at_least"]
    return any(term in text for term in spec)


def median(values):
    return statistics.median(values) if values else 0


def compute(contract):
    sections = []
    for s in sorted(contract["sections"], key=lambda s: s["order"]):
        terms = s["any_of"]
        sections.append((s["id"], lambda t, terms=terms: any(x in t for x in terms)))

    extras_spec = contract["extras"]
    ccq_re = panel_regex(contract["panels"]["ccq"])
    quiz_re = panel_regex(contract["panels"]["quiz"])
    smin = contract["studio_minimums"]
    min_ccq, min_quiz = smin["ccq"], smin["quiz"]
    min_mis, min_chk = smin["mistakes"], smin["checklist"]
    boiler_marker = contract["boilerplate_marker"]

    rows = load_topics()
    n = len(rows)
    cov = Counter()
    score_hist = Counter()
    extras = Counter()
    ccq_hist = Counter()
    quiz_hist = Counter()
    meets_min = 0
    breakdown = Counter()
    boiler = 0

    by_module = defaultdict(lambda: {"n": 0, "scores": [], "full": 0, "ge9": 0})
    by_lang = defaultdict(lambda: {"n": 0, "scores": [], "full": 0, "ge9": 0, "thin": 0})
    by_lang_level = defaultdict(lambda: {"n": 0, "scores": [], "full": 0})

    for lang, module, level, rel in rows:
        text = open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace").read()
        if boiler_marker in text:
            boiler += 1

        hits = [name for name, fn in sections if fn(text)]
        for name in hits:
            cov[name] += 1
        score = len(hits)
        score_hist[score] += 1

        for name, spec in extras_spec.items():
            if has_extra(spec, text):
                extras[name] += 1

        ccq = item_count(ccq_re, text)
        quiz = item_count(quiz_re, text)
        ccq_hist[ccq] += 1
        quiz_hist[quiz] += 1
        mflip = text.count('class="mflip"')
        checks = text.count('class="check-item"')

        if (ccq is not None and ccq >= min_ccq
                and quiz is not None and quiz >= min_quiz
                and mflip >= min_mis and checks >= min_chk):
            meets_min += 1
        for k, ok in (("ccq", ccq is not None and ccq >= min_ccq),
                      ("quiz", quiz is not None and quiz >= min_quiz),
                      ("mistakes", mflip >= min_mis),
                      ("checklist", checks >= min_chk)):
            if not ok:
                breakdown[k] += 1

        b = by_module[module]
        b["n"] += 1
        b["scores"].append(score)
        b["full"] += (score == len(sections))
        b["ge9"] += (score >= 9)

        if module == "grammar":
            b = by_lang[lang]
            b["n"] += 1
            b["scores"].append(score)
            b["full"] += (score == len(sections))
            b["ge9"] += (score >= 9)
            b["thin"] += (score <= 5)
            bl = by_lang_level[(lang, level)]
            bl["n"] += 1
            bl["scores"].append(score)
            bl["full"] += (score == len(sections))

    def hist(d):
        return {str(k): v for k, v in sorted(d.items(), key=lambda x: (x[0] is None, x[0]))}

    return {
        "topics": n,
        "boilerplate": boiler,
        "coverage": {sid: cov[sid] for sid, _ in sections},
        "score_hist": {str(k): score_hist[k] for k in sorted(score_hist)},
        "extras": {k: extras[k] for k in extras_spec},
        "ccq_hist": hist(ccq_hist),
        "quiz_hist": hist(quiz_hist),
        "studio_minimums": {
            "meets": meets_min,
            "fails": n - meets_min,
            "breakdown": dict(breakdown),
        },
        "by_module": {k: {"n": v["n"], "median": median(v["scores"]),
                          "full11": v["full"], "ge9": v["ge9"]}
                      for k, v in sorted(by_module.items())},
        "by_lang": {k: {"n": v["n"], "median": median(v["scores"]),
                        "full11": v["full"], "ge9": v["ge9"], "thin": v["thin"]}
                    for k, v in sorted(by_lang.items())},
        "by_lang_level": {f"{k[0]}/{k[1]}": {"n": v["n"], "median": median(v["scores"]),
                                             "full11": v["full"]}
                          for k, v in sorted(by_lang_level.items())},
    }


def print_report(m, contract):
    n = m["topics"]
    print(f"contract: {REL_CONTRACT} v{contract['version']}")
    print(f"topic pages: {n}   boilerplate detector matches: {m['boilerplate']}")
    print("\n11-section coverage (detectors accept localized/legacy encodings):")
    for i, s in enumerate(sorted(contract["sections"], key=lambda s: s["order"]), 1):
        name = s["id"]
        print(f"  {i:2d}. {name:13} {m['coverage'][name]:5d}  {100.0 * m['coverage'][name] / n:5.1f}%")
    print("\nstructure score (components present, 0-11):")
    for s in sorted(m["score_hist"], key=int):
        print(f"  {int(s):2d}/11 {m['score_hist'][s]:5d}  {100.0 * m['score_hist'][s] / n:5.1f}%")
    weights = []
    for s, c in m["score_hist"].items():
        weights.extend([int(s)] * c)
    print(f"  median: {median(weights)}")
    print("\nextras:")
    for k in contract["extras"]:
        print(f"  {k:16} {m['extras'][k]:5d}  {100.0 * m['extras'][k] / n:5.1f}%")
    def disp(h):
        return {int(k) if k.lstrip("-").isdigit() else None: v for k, v in h.items()}
    print("\nCCQ items:", disp(m["ccq_hist"]))
    print("quiz items:", disp(m["quiz_hist"]))
    sm = contract["studio_minimums"]
    print(f"\nmanual-core.js MIN (ccqs>={sm['ccq']}, quiz>={sm['quiz']}, "
          f"mistakes>={sm['mistakes']}, checklist>={sm['checklist']}):")
    print(f"  meets all: {m['studio_minimums']['meets']}  "
          f"{100.0 * m['studio_minimums']['meets'] / n:5.1f}%")
    print(f"  fails at least one: {m['studio_minimums']['fails']}  "
          f"{100.0 * m['studio_minimums']['fails'] / n:5.1f}%")
    for k, v in m["studio_minimums"]["breakdown"].items():
        print(f"    {k} below minimum: {v}")
    print("\nby module:")
    print(f"  {'module':14} {'n':>5} {'median':>7} {'11/11':>7} {'>=9':>7}")
    for k, v in m["by_module"].items():
        print(f"  {k:14} {v['n']:5d} {v['median']:7.1f} {v['full11']:7d} {v['ge9']:7d}")
    print("\nby language (grammar only):")
    print(f"  {'lang':4} {'n':>5} {'median':>7} {'11/11':>7} {'>=9':>7} {'thin<=5':>8}")
    for k, v in m["by_lang"].items():
        print(f"  {k:4} {v['n']:5d} {v['median']:7.1f} {v['full11']:7d} {v['ge9']:7d} {v['thin']:8d}")
    print("\ngrammar density by (lang, level) where median < 9:")
    for k, v in m["by_lang_level"].items():
        if v["median"] < 9:
            print(f"  {k:6}n={v['n']:4} median={v['median']:4.1f} 11/11={v['full11']}")


def compare(base, cur):
    out, regressions = [], []
    bt, ct = base["topics"], cur["topics"]
    if ct != bt:
        out.append(f"topics: {bt} -> {ct}")
    for k, b in base["coverage"].items():
        c = cur["coverage"].get(k, 0)
        sb = 100.0 * b / bt
        sc = 100.0 * c / ct
        if c != b:
            out.append(f"  {k}: {b} -> {c}  ({sb:.1f}% -> {sc:.1f}%)")
        if sc < sb - 1.0:
            regressions.append(f"section coverage dropped: {k}")
    for k, b in base["score_hist"].items():
        c = cur["score_hist"].get(k, 0)
        if c != b:
            out.append(f"  score {k}/11: {b} -> {c}")
    bmin = base["studio_minimums"]["meets"]
    cmin = cur["studio_minimums"]["meets"]
    if cmin != bmin:
        out.append(f"  studio minimum meets: {bmin} -> {cmin}")
    if cmin < bmin:
        regressions.append("studio-minimum compliance dropped")
    for mod, bv in base["by_module"].items():
        cv = cur["by_module"].get(mod)
        if cv and abs(cv["median"] - bv["median"]) > 0.01:
            out.append(f"  median {mod}: {bv['median']} -> {cv['median']}")
        if cv and cv["median"] < bv["median"] - 0.5:
            regressions.append(f"median dropped: {mod}")
    return out, regressions


def main():
    contract = load_contract()
    metrics = compute(contract)

    if "--json" in sys.argv:
        print(json.dumps(metrics, indent=2))
        return

    if "--write-baseline" in sys.argv:
        with open(BASELINE_PATH, "w", encoding="utf-8") as fh:
            json.dump(metrics, fh, indent=2)
            fh.write("\n")
        print(f"wrote config/topic_baseline.json ({metrics['topics']} topics)")
        return

    if "--check-baseline" in sys.argv:
        base = json.load(open(BASELINE_PATH, encoding="utf-8"))
        changes, regressions = compare(base, metrics)
        print(f"renderer audit vs baseline: {len(changes)} change(s), "
              f"{len(regressions)} regression(s)")
        for line in changes:
            print(line)
        for line in regressions:
            print(f"REGRESSION: {line}")
        if not changes:
            print("no drift")
        if regressions and "--strict-baseline" in sys.argv:
            sys.exit(1)
        return

    print_report(metrics, contract)


if __name__ == "__main__":
    main()
