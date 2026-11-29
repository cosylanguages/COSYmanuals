'use strict';
/* Run: node tests/test_density_profile.js
 * The contract defines two grammar shapes: full (11 sections) and compact
 * (7, no CCQs, 1 quiz / 1 mistake / 2 checklist). Readiness and rendering
 * must follow the selected profile instead of demanding every section. */
const assert = require('assert');
const M = require('../shared/studio/manual-core.js');

let passed = 0;
function test(name, fn) {
  try { fn(); passed++; console.log('ok   ' + name); }
  catch (e) { console.error('FAIL ' + name + '\n  ' + e.message); process.exitCode = 1; }
}

function q(n) { return { question: 'Q' + n + '?', options: ['a', 'b', 'c'], correct: 1, explanation: 'Because b.' }; }

function compact(overrides) {
  return M.createBlankTopic(Object.assign({
    iso: 'de', module: 'grammar', level: 'a1', density: 'grammar-compact', slug: 'compact-topic',
    title: 'Compact topic', eyebrow: 'A1 · Grammar', notice: 'What changes?',
    rule: { paragraphs: ['Use the short form.'], table: null },
    native: 'Think of it as a shortcut.', mistakes: [{ wrong: 'a', right: 'b' }],
    checklist: ['I can use it.', 'I can spot it.'], quiz: [q(1)]
  }, overrides || {}));
}

function errorIds(topic) {
  return M.getReadiness(topic).filter(function (c) { return c.level === 'error'; }).map(function (c) { return c.id; });
}

test('defaults by module, explicit only when valid', function () {
  assert.strictEqual(M.densityFor({ module: 'grammar' }), 'grammar-full');
  assert.strictEqual(M.densityFor({ module: 'vocabulary' }), 'vocabulary');
  assert.strictEqual(M.densityFor({ module: 'communication' }), 'communication');
  assert.strictEqual(M.densityFor({ module: 'grammar', density: 'grammar-compact' }), 'grammar-compact');
  assert.strictEqual(M.densityFor({ module: 'grammar', density: 'nope' }), 'grammar-full');
});

test('compact requires exactly the contract sections', function () {
  assert.deepStrictEqual(M.requiredSections({ module: 'grammar', density: 'grammar-compact' }),
    ['theme', 'observe', 'rule', 'think-like', 'mistakes', 'checklist', 'quiz']);
  assert.strictEqual(M.requiredSections({ module: 'grammar' }).length, 11);
  assert.deepStrictEqual(M.requiredSections({ module: 'vocabulary' }), []);
});

test('compact minimums override the global ones', function () {
  const m = M.minimumsFor({ module: 'grammar', density: 'grammar-compact' });
  assert.strictEqual(m.quiz, 1);
  assert.strictEqual(m.mistakes, 1);
  assert.strictEqual(m.checklist, 2);
  assert.strictEqual(m.optionsPerQuestion, 2);
});

test('a compact topic with one quiz and one mistake is ready', function () {
  assert.deepStrictEqual(errorIds(compact()), []);
});

test('the same data under the full profile is not ready', function () {
  const ids = errorIds(compact({ density: 'grammar-full' }));
  ['formula', 'ccq', 'mistakes', 'memory-trick', 'quiz'].forEach(function (id) {
    assert.ok(ids.indexOf(id) !== -1, 'expected error ' + id + ', got ' + ids.join(', '));
  });
});

test('compact still rejects too few mistakes', function () {
  assert.ok(errorIds(compact({ mistakes: [] })).indexOf('mistakes') !== -1);
});

test('renders the compact shape only', function () {
  const html = M.renderMain(compact());
  ['👀', 'class="mflip"', 'class="check-item"', 'quiz-panel', 'class="box native"'].forEach(function (marker) {
    assert.ok(html.indexOf(marker) !== -1, 'missing ' + marker);
  });
  ['ccq-panel', 'Formula &amp; Key Examples', 'class="box connect"', 'class="examples"'].forEach(function (marker) {
    assert.strictEqual(html.indexOf(marker), -1, 'unexpected ' + marker);
  });
});

test('omits empty panels instead of rendering empty boxes', function () {
  const html = M.renderMain(M.createBlankTopic({ slug: 'blank', title: 'Blank', eyebrow: 'A1 · Grammar' }));
  ['ccq-panel', 'quiz-panel', 'class="checklist"', 'class="mflip"', 'class="box native"', 'Formula &amp; Key Examples']
    .forEach(function (marker) { assert.strictEqual(html.indexOf(marker), -1, 'unexpected ' + marker); });
});

console.log('\n' + passed + ' tests passed');
