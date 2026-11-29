'use strict';
/* Run: node tests/test_labels.js
 * Page copy comes from Contract.labels: English defaults, a language pack,
 * then per-topic overrides. Rendered labels must be escaped, never injected. */
const assert = require('assert');
const M = require('../shared/studio/manual-core.js');

let passed = 0;
function test(name, fn) {
  try { fn(); passed++; console.log('ok   ' + name); }
  catch (e) { console.error('FAIL ' + name + '\n  ' + e.message); process.exitCode = 1; }
}

function q(n) { return { question: 'Q' + n + '?', options: ['a', 'b', 'c'], correct: 1, explanation: 'Because b.' }; }

function full(iso, overrides) {
  return M.createBlankTopic(Object.assign({
    iso: iso, module: 'grammar', level: 'a1', density: 'grammar-full', slug: 'label-test', title: 'Title',
    eyebrow: 'A1 · Grammar', formula: { formula: 'X', examples: ['a', 'b'] }, outcome: 'Out',
    notice: 'Notice?', ccqs: [q(1), q(2), q(3)],
    rule: { paragraphs: ['Rule.'], table: { headers: ['A', 'B'], rows: [['1', '2']] } },
    why: 'Why', native: 'Native', pronunciation: 'Pron', examples: ['More'], memoryTrick: 'Story',
    mistakes: [{ wrong: 'w', right: 'r' }, { wrong: 'x', right: 'y' }],
    connects: 'Connects', checklist: ['one', 'two'], quiz: [q(1), q(2), q(3)],
    prev: { slug: 'p', title: 'P' }, next: { slug: 'n', title: 'N' }
  }, overrides || {}));
}

test('English is the default pack', function () {
  const L = M.labelsFor({ iso: 'en' });
  assert.strictEqual(L.ccqTitle, '💡 Check your understanding');
  assert.strictEqual(L.quizTitle, 'Quick check');
});

test('a language pack is used when present', function () {
  const L = M.labelsFor({ iso: 'fr' });
  assert.ok(/Vérifiez votre compréhension/.test(L.ccqTitle));
  assert.strictEqual(L.mistakesTitle, '⚠️ Erreurs fréquentes');
});

test('languages without a pack fall back to English', function () {
  assert.strictEqual(M.labelsFor({ iso: 'xx' }).quizTitle, 'Quick check');
});

test('topic labels override the pack', function () {
  assert.strictEqual(M.labelsFor({ iso: 'fr', labels: { quizTitle: 'Mon test' } }).quizTitle, 'Mon test');
});

test('every pack defines all English keys', function () {
  const keys = Object.keys(M.labelsFor({ iso: 'en' }));
  Object.keys(M.CONTRACT.labels.packs).forEach(function (iso) {
    const L = M.labelsFor({ iso: iso });
    keys.forEach(function (k) { assert.ok(L[k] !== undefined, iso + ' missing ' + k); });
  });
});

test('French pages render French copy and footer', function () {
  const html = M.renderTopicPage(full('fr'));
  ['Vérifiez votre compréhension', 'Erreurs fréquentes', 'Exercice de contrôle',
    'Pouvez-vous déjà', 'Astuce mémoire', 'Manuel de grammaire français, niveau A1', 'Retour à l'].forEach(function (s) {
    assert.ok(html.indexOf(s) !== -1, 'missing ' + s);
  });
  ['Check your understanding', 'Quick check', 'Common mistakes', 'English Grammar Manual'].forEach(function (s) {
    assert.strictEqual(html.indexOf(s), -1, 'unexpected ' + s);
  });
});

test('English pages keep the existing copy', function () {
  const html = M.renderTopicPage(full('en'));
  ['Check your understanding', 'Quick check', 'Common mistakes', 'Memory trick',
    'COSYlanguages · English Grammar Manual, Level A1'].forEach(function (s) {
    assert.ok(html.indexOf(s) !== -1, 'missing ' + s);
  });
});

test('labels are escaped, never injected as markup', function () {
  const html = M.renderMain(full('en', { labels: { quizTitle: '<script>x</script>' } }));
  assert.strictEqual(html.indexOf('<script>x'), -1);
  assert.ok(html.indexOf('&lt;script&gt;x') !== -1);
});

test('templates leave unknown placeholders and fill known ones', function () {
  assert.strictEqual(M.fillTemplate('{a}-{b}', { a: 'x' }), 'x-{b}');
});

test('rendered pages contain no undefined label', function () {
  Object.keys(M.CONTRACT.labels.packs).forEach(function (iso) {
    assert.strictEqual(M.renderTopicPage(full(iso)).indexOf('undefined'), -1, iso);
  });
});

test('the six added packs are translated, not English', function () {
  const expected = {
    ba: 'Һорауҙар', br: 'Amprouadenn hag obererezh', cv: 'Ыйтусем',
    hy: 'Հարցաշար', ka: 'ქვიზი', tt: 'Сораулар'
  };
  Object.keys(expected).forEach(function (iso) {
    const L = M.labelsFor({ iso: iso });
    assert.strictEqual(L.quizTitle, expected[iso], iso);
    assert.notStrictEqual(L.languageName, 'English', iso);
    const html = M.renderTopicPage(full(iso));
    assert.strictEqual(html.indexOf('Quick check'), -1, iso + ' leaked English');
    assert.strictEqual(html.indexOf('Common mistakes'), -1, iso + ' leaked English');
  });
});

console.log('\n' + passed + ' tests passed');
