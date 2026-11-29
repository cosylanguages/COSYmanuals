/* AUTO-GENERATED from config/topic_sections.json.
 * Do not edit by hand. Regenerate with:
 *   python3 scripts/build_topic_contract_js.py
 */
(function (root, factory) {
  if (typeof module === 'object' && typeof module.exports === 'object') {
    module.exports = factory();
  } else {
    root.CosyTopicContract = factory();
  }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  return {
    "boilerplate_marker": "Voici un exemple clair",
    "densities": {
      "communication": {
        "modules": [
          "communication"
        ],
        "sections": [],
        "status": "manuals/en/communication/a1/COMMUNICATION_STANDARD.md; outside the 11-section grammar standard"
      },
      "grammar-compact": {
        "minimums": {
          "checklist": 2,
          "mistakes": 1,
          "quiz": 1
        },
        "modules": [
          "grammar"
        ],
        "sections": [
          "theme",
          "observe",
          "rule",
          "think-like",
          "mistakes",
          "checklist",
          "quiz"
        ],
        "status": "de, es, pt, tt, ba, cv, hy, ka, br A1"
      },
      "grammar-full": {
        "minimums": {
          "ccq": 3,
          "checklist": 2,
          "mistakes": 2,
          "optionsPerQuestion": 2,
          "quiz": 3
        },
        "modules": [
          "grammar"
        ],
        "sections": [
          "theme",
          "examples",
          "observe",
          "ccq",
          "rule",
          "think-like",
          "mistakes",
          "memory-trick",
          "connects",
          "checklist",
          "quiz"
        ],
        "status": "dominant in fr, ru, it, el and part of en"
      },
      "vocabulary": {
        "modules": [
          "vocabulary"
        ],
        "sections": [],
        "status": "separate vocabulary widgets (vocab-word / vocab-def / vocab-ex); outside the 11-section grammar standard"
      }
    },
    "extras": {
      "gv-open": [
        "gv-open"
      ],
      "outcome-banner": [
        "outcome-banner"
      ],
      "page-head": [
        "class=\"page-head\""
      ],
      "pager": [
        "class=\"pager\""
      ],
      "pron": [
        "pron-callout"
      ],
      "rule-box": [
        "class=\"box rule-box\""
      ],
      "second-examples": {
        "at_least": 2,
        "count_of": "class=\"examples\""
      }
    },
    "panels": {
      "ccq": {
        "attribute": "data-quiz",
        "class": "ccq-panel"
      },
      "quiz": {
        "attribute": "data-quiz",
        "class": "quiz-panel"
      }
    },
    "sections": [
      {
        "any_of": [
          "class=\"eyebrow\""
        ],
        "id": "theme",
        "name": "Thematic anchor",
        "order": 1
      },
      {
        "any_of": [
          "class=\"examples\"",
          "gv-open",
          "gv-lines"
        ],
        "id": "examples",
        "name": "Situational context examples",
        "order": 2
      },
      {
        "any_of": [
          "👀"
        ],
        "id": "observe",
        "name": "Guided observation",
        "order": 3
      },
      {
        "any_of": [
          "ccq-panel",
          "CCQ"
        ],
        "id": "ccq",
        "name": "Concept check (CCQs)",
        "order": 4
      },
      {
        "any_of": [
          "class=\"table-wrap\"",
          "<table"
        ],
        "id": "rule",
        "name": "Main rule and formula",
        "order": 5
      },
      {
        "any_of": [
          "class=\"box native\"",
          "class=\"box why\""
        ],
        "id": "think-like",
        "name": "Think like a native",
        "order": 6
      },
      {
        "any_of": [
          "class=\"mflip\""
        ],
        "id": "mistakes",
        "name": "Common mistakes",
        "order": 7
      },
      {
        "any_of": [
          "💡"
        ],
        "id": "memory-trick",
        "name": "Memory trick",
        "order": 8
      },
      {
        "any_of": [
          "class=\"box connect\""
        ],
        "id": "connects",
        "name": "Connects to",
        "order": 9
      },
      {
        "any_of": [
          "class=\"check-item\""
        ],
        "id": "checklist",
        "name": "Self-assessment checklist",
        "order": 10
      },
      {
        "any_of": [
          "quiz-panel"
        ],
        "id": "quiz",
        "name": "Diagnostic quiz",
        "order": 11
      }
    ],
    "standard": "CONTENT_ARCHITECTURE.md §3 / manuals/en/grammar/a1/GRAMMAR_STANDARD.md",
    "studio_minimums": {
      "ccq": 3,
      "checklist": 2,
      "mistakes": 2,
      "optionsPerQuestion": 2,
      "quiz": 3
    },
    "version": 1
  };
});
