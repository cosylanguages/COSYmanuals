#!/usr/bin/env python3
"""Run: python3 tests/test_audit_profiles.py
The audit must classify pages by the contract densities and score each against
that profile's sections and minimums, not one global minimum."""
import importlib.util
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location(
    "audit_renderer", os.path.join(ROOT, "scripts", "audit_renderer.py"))
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)
CONTRACT = audit.load_contract()
FULL = list(CONTRACT["densities"]["grammar-full"]["sections"])
COMPACT = list(CONTRACT["densities"]["grammar-compact"]["sections"])


class ProfileTests(unittest.TestCase):
    def test_full_shape_classifies_full(self):
        self.assertEqual(audit.closest_profile(CONTRACT, "grammar", FULL), "grammar-full")

    def test_compact_shape_classifies_compact(self):
        self.assertEqual(audit.closest_profile(CONTRACT, "grammar", COMPACT), "grammar-compact")

    def test_empty_page_prefers_the_smaller_profile(self):
        self.assertEqual(audit.closest_profile(CONTRACT, "grammar", []), "grammar-compact")

    def test_modules_outside_the_standard_are_not_scored(self):
        self.assertEqual(audit.closest_profile(CONTRACT, "vocabulary", []), "vocabulary")
        self.assertEqual(audit.closest_profile(CONTRACT, "communication", []), "communication")

    def test_compact_passes_with_one_quiz_one_mistake(self):
        missing, failures = audit.profile_failures(CONTRACT, "grammar-compact", COMPACT, None, 1, 1, 2)
        self.assertEqual(missing, [])
        self.assertEqual(failures, [])

    def test_compact_does_not_require_ccqs(self):
        _, failures = audit.profile_failures(CONTRACT, "grammar-compact", COMPACT, None, 1, 1, 2)
        self.assertNotIn("ccq", failures)

    def test_compact_still_requires_its_sections(self):
        hits = [s for s in COMPACT if s != "observe"]
        missing, failures = audit.profile_failures(CONTRACT, "grammar-compact", hits, None, 1, 1, 2)
        self.assertEqual(missing, ["observe"])
        self.assertEqual(failures, ["sections"])

    def test_full_requires_two_ccqs(self):
        _, failures = audit.profile_failures(CONTRACT, "grammar-full", FULL, 1, 3, 2, 2)
        self.assertEqual(failures, ["ccq"])

    def test_full_passes_at_the_documented_two_ccqs(self):
        missing, failures = audit.profile_failures(CONTRACT, "grammar-full", FULL, 2, 3, 2, 2)
        self.assertEqual(missing, [])
        self.assertEqual(failures, [])

    def test_memory_heading_inside_a_ccq_panel_is_not_a_memory_trick(self):
        text = '<div class="ccq-panel"><h3>💡 Check your understanding</h3></div>'
        self.assertNotIn("memory-trick", audit.page_section_hits(CONTRACT, text))

    def test_memory_heading_in_a_box_is_detected(self):
        text = '<div class="box"><h3>💡 Memory trick</h3><p>Think of it.</p></div>'
        self.assertIn("memory-trick", audit.page_section_hits(CONTRACT, text))

    def test_full_requires_all_sections(self):
        hits = [s for s in FULL if s != "memory-trick"]
        missing, failures = audit.profile_failures(CONTRACT, "grammar-full", hits, 3, 3, 2, 2)
        self.assertEqual(missing, ["memory-trick"])
        self.assertEqual(failures, ["sections"])

    def test_quiz_minimum_follows_the_profile(self):
        self.assertEqual(CONTRACT["densities"]["grammar-full"]["minimums"]["quiz"], 3)
        self.assertEqual(CONTRACT["densities"]["grammar-compact"]["minimums"]["quiz"], 1)
        _, failures = audit.profile_failures(CONTRACT, "grammar-compact", COMPACT, None, 0, 1, 2)
        self.assertEqual(failures, ["quiz"])


if __name__ == "__main__":
    unittest.main(verbosity=2)


class NonLessonTests(unittest.TestCase):
    def test_hubs_and_overviews_are_not_scored_as_lessons(self):
        rows = audit.load_topics()
        paths = [row[3] for row in rows]
        self.assertNotIn("manuals/en/grammar/a1/topics/en.html", paths)
        self.assertNotIn("manuals/es/grammar/a1/topics/es.html", paths)
        self.assertNotIn("manuals/en/grammar/a1/topics/part-2-nouns-possession.html", paths)
        self.assertGreaterEqual(len(audit.EXCLUDED), 20)

    def test_exclusions_have_a_reason(self):
        import json
        rules = json.load(open(os.path.join(ROOT, "config", "nonlesson_topics.json"), encoding="utf-8"))
        for rule in rules["exclude"]:
            self.assertTrue(rule["glob"])
            self.assertTrue(rule["reason"])
