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
  python3 scripts/audit_renderer.py --gaps                      # per-language backlog
"""
import fnmatch
import html
import json
import os
import re
import statistics
import sys
from collections import Counter, defaultdict
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG = os.path.join(ROOT, "catalog", "pages.json")
NONLESSON_PATH = os.path.join(ROOT, "config", "nonlesson_topics.json")
EXCLUDED = []
CONTRACT_PATH = os.path.join(ROOT, "config", "topic_sections.json")
BASELINE_PATH = os.path.join(ROOT, "config", "topic_baseline.json")
REL_CONTRACT = "config/topic_sections.json"


def load_contract():
    return json.load(open(CONTRACT_PATH, encoding="utf-8"))


def load_topics():
    global EXCLUDED
    data = json.load(open(CATALOG, encoding="utf-8"))
    idx = {c: i for i, c in enumerate(data["columns"])}
    rows = [r for r in data["rows"] if r[idx["kind"]] == "topic"]
    rules = json.load(open(NONLESSON_PATH, encoding="utf-8"))["exclude"]
    EXCLUDED = [r for r in rows
                if any(fnmatch.fnmatch(r[idx["path"]], rule["glob"]) for rule in rules)]
    keep = [r for r in rows if r not in EXCLUDED]
    return [(r[idx["lang"]], r[idx["module"]], r[idx["level"]], r[idx["path"]]) for r in keep]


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


VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
             "meta", "param", "source", "track", "wbr"}


class HeadingScan(HTMLParser):
    """Collects h2/h3 text together with the classes of their ancestors."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.headings = []
        self._buf = None
        self._ancestors = set()

    def handle_starttag(self, tag, attrs):
        classes = set()
        for key, value in attrs:
            if key == "class" and value:
                classes.update(value.split())
        if tag in ("h2", "h3"):
            self._buf = []
            self._ancestors = set()
            for _, ancestor in self.stack:
                self._ancestors |= ancestor
        if tag not in VOID_TAGS:
            self.stack.append((tag, classes))

    def handle_endtag(self, tag):
        if tag in ("h2", "h3") and self._buf is not None:
            self.headings.append(("".join(self._buf).strip(), self._ancestors))
            self._buf = None
            self._ancestors = set()
        for idx in range(len(self.stack) - 1, -1, -1):
            if self.stack[idx][0] == tag:
                del self.stack[idx:]
                break

    def handle_data(self, data):
        if self._buf is not None:
            self._buf.append(data)


def page_section_hits(contract, text):
    scan = HeadingScan()
    try:
        scan.feed(text)
        scan.close()
    except Exception:
        pass
    # Pages encode the same glyph either literally or as a numeric entity
    # (&#128065; vs 👀); both render identically, so match on the decoded form too.
    decoded = html.unescape(text)
    hits = []
    for spec in sorted(contract["sections"], key=lambda s: s["order"]):
        if any(term in text or term in decoded for term in spec.get("any_of", [])):
            hits.append(spec["id"])
            continue
        emoji = spec.get("heading_emoji")
        if not emoji:
            continue
        excluded = set(spec.get("exclude_ancestors") or [])
        if any(emoji in html.unescape(heading) and not (ancestors & excluded)
               for heading, ancestors in scan.headings):
            hits.append(spec["id"])
    return hits


def closest_profile(contract, module, hits):
    """Pick the density whose required sections are closest to what the page shows."""
    densities = contract["densities"]
    candidates = [k for k, v in densities.items() if module in v.get("modules", [])]
    if not candidates:
        return None
    scored = [k for k in candidates if densities[k].get("sections")]
    if not scored:
        return candidates[0]
    observed = set(hits)

    def closeness(k):
        required = set(densities[k]["sections"])
        union = observed | required
        return len(observed & required) / len(union) if union else 0.0

    return sorted(scored, key=lambda k: (-closeness(k), len(densities[k]["sections"]), k))[0]


def profile_failures(contract, density, hits, ccq, quiz, mflip, checks):
    spec = contract["densities"][density]
    required = spec.get("sections") or []
    minima = dict(contract["studio_minimums"])
    minima.update(spec.get("minimums") or {})
    present = set(hits)
    missing = [sid for sid in required if sid not in present]
    failures = []
    if missing:
        failures.append("sections")
    if "ccq" in required and (ccq is None or ccq < minima["ccq"]):
        failures.append("ccq")
    if "quiz" in required and (quiz is None or quiz < minima["quiz"]):
        failures.append("quiz")
    if "mistakes" in required and mflip < minima["mistakes"]:
        failures.append("mistakes")
    if "checklist" in required and checks < minima["checklist"]:
        failures.append("checklist")
    return missing, failures


def compute(contract):
    section_specs = sorted(contract["sections"], key=lambda s: s["order"])
    section_count = len(section_specs)

    extras_spec = contract["extras"]
    ccq_re = panel_regex(contract["panels"]["ccq"])
    quiz_re = panel_regex(contract["panels"]["quiz"])
    densities = contract["densities"]
    smin = contract["studio_minimums"]
    profile_minima = {k: dict(smin, **(v.get("minimums") or {})) for k, v in densities.items()}
    profiles = {k: {"n": 0, "scored": 0, "meets": 0, "fails": 0,
                    "failure_breakdown": Counter(), "missing_sections": Counter()}
                for k in densities}
    gaps = defaultdict(lambda: {"pages": 0, "scored": 0, "meets": 0, "fails": 0,
                                "missing_sections": Counter(), "failing_checks": Counter()})
    scored = meets = 0
    fail_breakdown = Counter()
    missing_breakdown = Counter()
    boiler_marker = contract["boilerplate_marker"]

    rows = load_topics()
    n = len(rows)
    cov = Counter()
    score_hist = Counter()
    extras = Counter()
    ccq_hist = Counter()
    quiz_hist = Counter()
    boiler = 0

    by_module = defaultdict(lambda: {"n": 0, "scores": [], "full": 0, "ge9": 0})
    by_lang = defaultdict(lambda: {"n": 0, "scores": [], "full": 0, "ge9": 0, "thin": 0})
    by_lang_level = defaultdict(lambda: {"n": 0, "scores": [], "full": 0})

    for lang, module, level, rel in rows:
        text = open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace").read()
        if boiler_marker in text:
            boiler += 1

        hits = page_section_hits(contract, text)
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

        density = closest_profile(contract, module, hits)
        prof = profiles[density]
        prof["n"] += 1
        required = contract["densities"][density].get("sections") or []
        missing, failures = [], []
        if required:
            prof["scored"] += 1
            scored += 1
            missing, failures = profile_failures(
                contract, density, hits, ccq, quiz, mflip, checks)
            if failures:
                prof["fails"] += 1
                for name in failures:
                    prof["failure_breakdown"][name] += 1
                    fail_breakdown[name] += 1
                for sid in missing:
                    prof["missing_sections"][sid] += 1
                    missing_breakdown[sid] += 1
            else:
                prof["meets"] += 1
                meets += 1
        if module == "grammar":
            gap = gaps[lang]
            gap["pages"] += 1
            if required:
                gap["scored"] += 1
                if failures:
                    gap["fails"] += 1
                    for name in failures:
                        if name not in missing:
                            gap["failing_checks"][name] += 1
                    for sid in missing:
                        gap["missing_sections"][sid] += 1
                else:
                    gap["meets"] += 1

        b = by_module[module]
        b["n"] += 1
        b["scores"].append(score)
        b["full"] += (score == section_count)
        b["ge9"] += (score >= 9)

        if module == "grammar":
            b = by_lang[lang]
            b["n"] += 1
            b["scores"].append(score)
            b["full"] += (score == section_count)
            b["ge9"] += (score >= 9)
            b["thin"] += (score <= 5)
            bl = by_lang_level[(lang, level)]
            bl["n"] += 1
            bl["scores"].append(score)
            bl["full"] += (score == section_count)

    def hist(d):
        return {str(k): v for k, v in sorted(d.items(), key=lambda x: (x[0] is None, x[0]))}

    return {
        "topics": n,
        "boilerplate": boiler,
        "coverage": {spec["id"]: cov[spec["id"]] for spec in section_specs},
        "score_hist": {str(k): score_hist[k] for k in sorted(score_hist)},
        "extras": {k: extras[k] for k in extras_spec},
        "ccq_hist": hist(ccq_hist),
        "quiz_hist": hist(quiz_hist),
        "scoring": ("profile-aware: each page is scored against the closest contract density; "
                    "vocabulary/communication are counted but not scored"),
        "profile_minima": {k: profile_minima[k] for k in sorted(profile_minima)},
        "profiles": {k: {"n": v["n"], "scored": v["scored"], "meets": v["meets"],
                         "fails": v["fails"],
                         "failure_breakdown": dict(sorted(v["failure_breakdown"].items())),
                         "missing_sections": dict(sorted(v["missing_sections"].items()))}
                     for k, v in sorted(profiles.items())},
        "profile_scoring": {"scored": scored, "meets": meets, "fails": scored - meets,
                            "excluded_nonlessons": len(EXCLUDED),
                            "excluded_paths": sorted(r[0] for r in EXCLUDED),
                            "breakdown": dict(sorted(fail_breakdown.items()))},
        "gaps_by_lang": {lang: {"pages": gap["pages"], "scored": gap["scored"],
                                "meets": gap["meets"], "fails": gap["fails"],
                                "missing_sections": dict(sorted(gap["missing_sections"].items())),
                                "failing_checks": dict(sorted(gap["failing_checks"].items()))}
                         for lang, gap in sorted(gaps.items())},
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
    ps = m["profile_scoring"]
    print("\nprofile scoring (closest contract density; vocabulary/communication not scored):")
    pct = 100.0 * ps["meets"] / ps["scored"] if ps["scored"] else 0.0
    print(f"  scored: {ps['scored']}  meets: {ps['meets']}  {pct:5.1f}%  fails: {ps['fails']}")
    print(f"  {'profile':16} {'n':>5} {'scored':>7} {'meets':>7} {'fails':>7}")
    for k, v in m["profiles"].items():
        print(f"  {k:16} {v['n']:5d} {v['scored']:7d} {v['meets']:7d} {v['fails']:7d}")
    if ps["breakdown"]:
        print("  fails by check:", ", ".join(f"{k}={v}" for k, v in ps["breakdown"].items()))
    missing = Counter()
    for v in m["profiles"].values():
        missing.update(v["missing_sections"])
    if missing:
        print("  missing required sections:",
              ", ".join(f"{k}={v}" for k, v in sorted(missing.items())))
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


def print_gaps(metrics):
    print("\ngaps by language (grammar pages, profile-scored):")
    print(f"  {'lang':4} {'pages':>5} {'scored':>7} {'meets':>6} {'fails':>6}  top gaps")
    for lang, gap in metrics["gaps_by_lang"].items():
        items = [("missing:" + k, v) for k, v in gap["missing_sections"].items()]
        items += [("below:" + k, v) for k, v in gap["failing_checks"].items() if k != "sections"]
        items.sort(key=lambda kv: (-kv[1], kv[0]))
        top = ", ".join(f"{k}={v}" for k, v in items[:5]) or "-"
        print(f"  {lang:4} {gap['pages']:5d} {gap['scored']:7d} {gap['meets']:6d} "
              f"{gap['fails']:6d}  {top}")
    print("  (missing = section absent; below = present but under the profile minimum; pages can fail several)")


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
    bps = base.get("profile_scoring", {})
    cps = cur["profile_scoring"]
    if cps["meets"] != bps.get("meets"):
        out.append(f"  profile-scored meets: {bps.get('meets')} -> {cps['meets']}")
    if cps["meets"] < bps.get("meets", 0):
        regressions.append("profile compliance dropped")
    for name, bv in base.get("profiles", {}).items():
        cv = cur["profiles"].get(name)
        if cv and cv["meets"] < bv["meets"]:
            regressions.append(f"profile compliance dropped: {name}")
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

    if "--gaps" in sys.argv:
        print_gaps(metrics)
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

    if "--require-full" in sys.argv:
        full = metrics["profiles"].get("grammar-full", {})
        compact = metrics["profiles"].get("grammar-compact", {})
        problems = []
        if compact.get("n"):
            problems.append(f"grammar-compact still has {compact['n']} page(s)")
        if full.get("fails"):
            problems.append(f"grammar-full has {full['fails']} failure(s)")
        if problems:
            print("full-profile policy violated:")
            for problem in problems:
                print(f"  - {problem}")
            sys.exit(1)
        print(f"full-profile policy: {full.get('meets', 0)}/{full.get('n', 0)} grammar pages meet; 0 compact")
        return

    print_report(metrics, contract)


if __name__ == "__main__":
    main()
