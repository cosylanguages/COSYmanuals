#!/usr/bin/env python3
"""Run: python3 tests/test_quiz_balance.py

Guards the learner-facing quiz contract:
- every interactive panel has a data-quiz key for every question;
- every correct index is in range;
- no page still relies on data-correct instead of data-quiz;
- no correct-answer bucket exceeds 40% of questions with three or more options.
"""
import collections
import html
import importlib.util
import json
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location(
    "shuffle_quiz_keys", os.path.join(ROOT, "scripts", "shuffle_quiz_keys.py"))
quiz = importlib.util.module_from_spec(spec)
spec.loader.exec_module(quiz)


def scan():
    panels = questions = short_panels = 0
    buckets = collections.Counter()
    failures = []
    for path in sorted((quiz.MANUALS).rglob("*.html")):
        rel = path.relative_to(quiz.ROOT).as_posix()
        if "/print/" in rel:
            continue
        source = path.read_text(encoding="utf-8", errors="replace")
        for panel_index, (_, tag_end, panel_end, tag) in enumerate(quiz.iter_panels(source), 1):
            body = source[tag_end:panel_end]
            qitems = list(quiz.QITEM_START.finditer(body))
            if not qitems:
                continue
            panels += 1
            _, raw = quiz.attr(tag, "data-quiz")
            if raw is None:
                failures.append(f"{rel} panel {panel_index}: no data-quiz")
                continue
            try:
                key = json.loads(html.unescape(raw))
            except Exception as exc:
                failures.append(f"{rel} panel {panel_index}: bad data-quiz ({exc})")
                continue
            if len(key) != len(qitems):
                failures.append(f"{rel} panel {panel_index}: key {len(key)} != questions {len(qitems)}")
            if "data-correct" in body:
                failures.append(f"{rel} panel {panel_index}: still uses data-correct")
            if len(qitems) < 3:
                short_panels += 1
            for qi, match in enumerate(qitems):
                qend = quiz.div_end(body, match.start())
                qhtml = body[match.start():qend]
                opts_match = quiz.QOPTS.search(qhtml)
                if not opts_match:
                    failures.append(f"{rel} panel {panel_index} q{qi + 1}: no qopts")
                    continue
                options, _, _, _ = quiz.parse_options(opts_match.group(2))
                if len(options) < 2:
                    failures.append(f"{rel} panel {panel_index} q{qi + 1}: {len(options)} options")
                    continue
                texts = [quiz.plain(option) for option in options]
                if len(set(texts)) != len(texts):
                    failures.append(f"{rel} panel {panel_index} q{qi + 1}: duplicate option text")
                correct = key[qi].get("correct") if qi < len(key) and isinstance(key[qi], dict) else None
                if not isinstance(correct, int) or not 0 <= correct < len(options):
                    failures.append(f"{rel} panel {panel_index} q{qi + 1}: correct={correct!r}")
                    continue
                questions += 1
                if len(options) >= 3:
                    buckets[correct] += 1
    return {
        "panels": panels,
        "questions": questions,
        "short_panels": short_panels,
        "buckets": buckets,
        "failures": failures,
    }


class QuizBalanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = scan()

    def test_every_interactive_panel_has_a_key(self):
        self.assertEqual([f for f in self.data["failures"] if "no data-quiz" in f], [])

    def test_keys_match_question_counts(self):
        self.assertEqual([f for f in self.data["failures"] if "!= questions" in f], [])

    def test_correct_index_is_in_range(self):
        self.assertEqual([f for f in self.data["failures"] if "correct=" in f], [])

    def test_data_correct_is_normalised(self):
        self.assertEqual([f for f in self.data["failures"] if "data-correct" in f], [])

    def test_no_duplicate_options(self):
        self.assertEqual([f for f in self.data["failures"] if "duplicate option" in f], [])

    def test_no_bucket_exceeds_40_percent(self):
        total = sum(self.data["buckets"].values())
        self.assertGreater(total, 4000)
        for index, count in self.data["buckets"].items():
            self.assertLessEqual(count / total, 0.40, f"answer index {index} is {count}/{total}")

    def test_scan_is_large_enough_to_be_meaningful(self):
        self.assertGreater(self.data["panels"], 4000)
        self.assertGreater(self.data["questions"], 8000)


if __name__ == "__main__":
    unittest.main(verbosity=2)
