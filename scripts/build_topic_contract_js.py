#!/usr/bin/env python3
"""Generate shared/studio/topic-contract.js from config/topic_sections.json.

Deterministic: rerunning produces a byte-identical file. CI fails if the
generated file drifts from the contract.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "config", "topic_sections.json")
TARGET = os.path.join(ROOT, "shared", "studio", "topic-contract.js")

HEADER = """/* AUTO-GENERATED from config/topic_sections.json.
 * Do not edit by hand. Regenerate with:
 *   python3 scripts/build_topic_contract_js.py
 */
"""


def render(contract):
    body = json.dumps(contract, indent=2, sort_keys=True, ensure_ascii=False)
    body = "\n".join("  " + line for line in body.splitlines())
    return (
        HEADER
        + "(function (root, factory) {\n"
        + "  if (typeof module === 'object' && typeof module.exports === 'object') {\n"
        + "    module.exports = factory();\n"
        + "  } else {\n"
        + "    root.CosyTopicContract = factory();\n"
        + "  }\n"
        + "})(typeof self !== 'undefined' ? self : this, function () {\n"
        + "  'use strict';\n\n"
        + "  return " + body.lstrip() + ";\n"
        + "});\n"
    )


def main():
    with open(SOURCE, encoding="utf-8") as fh:
        contract = json.load(fh)
    with open(TARGET, "w", encoding="utf-8") as fh:
        fh.write(render(contract))
    print("wrote shared/studio/topic-contract.js")


if __name__ == "__main__":
    main()
