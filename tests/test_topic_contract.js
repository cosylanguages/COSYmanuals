'use strict';
/* Run: node tests/test_topic_contract.js
 * Verifies the generated studio contract matches config/topic_sections.json
 * and that manual-core derives its minimums from the contract. */
const assert = require('assert');
const fs = require('fs');
const path = require('path');
const Contract = require('../shared/studio/topic-contract.js');
const M = require('../shared/studio/manual-core.js');

let passed = 0;
function test(name, fn) {
  try { fn(); passed++; console.log('ok   ' + name); }
  catch (e) { console.error('FAIL ' + name + '\n  ' + e.message); process.exitCode = 1; }
}

test('generated contract matches config/topic_sections.json', function () {
  const src = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'config', 'topic_sections.json'), 'utf8'));
  assert.deepStrictEqual(Contract, src);
});

test('contract has the 11 sections in published order', function () {
  assert.strictEqual(Contract.sections.length, 11);
  const ids = Contract.sections.slice().sort(function (a, b) { return a.order - b.order; }).map(function (s) { return s.id; });
  assert.deepStrictEqual(ids, ['theme', 'examples', 'observe', 'ccq', 'rule', 'think-like',
    'mistakes', 'memory-trick', 'connects', 'checklist', 'quiz']);
});

test('every section declares at least one detector', function () {
  Contract.sections.forEach(function (s) {
    assert.ok(Array.isArray(s.any_of) && s.any_of.length > 0, s.id);
  });
});

test('manual-core MIN derives from studio_minimums', function () {
  const m = Contract.studio_minimums;
  assert.deepStrictEqual(M.MIN, {
    ccqs: m.ccq, quiz: m.quiz, mistakes: m.mistakes,
    checklist: m.checklist, optionsPerQuestion: m.optionsPerQuestion
  });
});

test('manual-core exposes the contract it was built from', function () {
  assert.strictEqual(M.CONTRACT.version, Contract.version);
});

console.log('\n' + passed + ' tests passed');
