'use strict';
/* Run: node tests/test_quiz_data.js
 * data-quiz holds the answer key. quizData() entity-escapes it so it survives a
 * double-quoted attribute; parseQuizData() must accept that form, reject real
 * corruption, and every value shipped under manuals/ must parse. */
const assert = require('assert');
const fs = require('fs');
const path = require('path');
const M = require('../shared/studio/manual-core.js');

let passed = 0;
function test(name, fn) {
  try { fn(); passed++; console.log('ok   ' + name); }
  catch (e) { console.error('FAIL ' + name + '\n  ' + e.message); process.exitCode = 1; }
}

test('parses plain JSON', function () {
  assert.deepStrictEqual(M.parseQuizData('[{"correct":1}]'), [{ correct: 1 }]);
});

test('parses the entity-escaped form quizData emits', function () {
  assert.deepStrictEqual(M.parseQuizData('[{&quot;correct&quot;:2}]'), [{ correct: 2 }]);
});

test('quizData -> parseQuizData round-trips', function () {
  const qs = [{ question: 'a', correct: 1 }, { question: 'b', correct: 0 }];
  assert.deepStrictEqual(M.parseQuizData(M.quizData(qs)), [{ correct: 1 }, { correct: 0 }]);
});

test('empty and null are empty lists', function () {
  assert.deepStrictEqual(M.parseQuizData(''), []);
  assert.deepStrictEqual(M.parseQuizData(null), []);
  assert.deepStrictEqual(M.parseQuizData(undefined), []);
});

test('rejects malformed JSON with context', function () {
  assert.throws(function () { M.parseQuizData('[{nope}]'); }, /Invalid data-quiz JSON/);
});

test('rejects a non-array payload', function () {
  assert.throws(function () { M.parseQuizData('{"correct":1}'); }, /expected an array/);
});

test('rejects an entry without a numeric correct index', function () {
  assert.throws(function () { M.parseQuizData('[{"correct":"x"}]'); }, /Invalid data-quiz entry 1/);
});

test('every shipped data-quiz attribute parses', function () {
  const root = path.join(__dirname, '..', 'manuals');
  const files = [];
  (function walk(dir) {
    for (const name of fs.readdirSync(dir)) {
      const full = path.join(dir, name);
      const stat = fs.statSync(full);
      if (stat.isDirectory()) walk(full);
      else if (name.endsWith('.html')) files.push(full);
    }
  })(root);

  const attr = /data-quiz=(?:"([^"]*)"|'([^']*)')/g;
  const failures = [];
  let total = 0;
  for (const file of files) {
    const source = fs.readFileSync(file, 'utf8');
    let m;
    while ((m = attr.exec(source)) !== null) {
      total++;
      const raw = m[1] !== undefined ? m[1] : m[2];
      try { M.parseQuizData(raw); }
      catch (e) { failures.push(file + ': ' + e.message); }
    }
  }
  assert.strictEqual(failures.length, 0, failures.slice(0, 5).join('\n'));
  assert.ok(total > 4000, 'expected thousands of data-quiz attributes, saw ' + total);
});

test('every module with interactive panels wires the panel types it ships', function () {
  const root = path.join(__dirname, '..', 'manuals');
  const modules = [];
  (function findAssets(dir) {
    for (const name of fs.readdirSync(dir)) {
      const full = path.join(dir, name);
      const stat = fs.statSync(full);
      if (stat.isDirectory()) findAssets(full);
      else if (name === 'app.js' && path.basename(dir) === 'assets') modules.push(path.dirname(dir));
    }
  })(root);

  const failures = [];
  for (const moduleDir of modules) {
    const pages = [];
    (function walk(dir) {
      for (const name of fs.readdirSync(dir)) {
        const full = path.join(dir, name);
        const stat = fs.statSync(full);
        if (stat.isDirectory()) {
          if (name !== 'print') walk(full);
        } else if (name.endsWith('.html')) pages.push(full);
      }
    })(moduleDir);
    const source = pages.map(function (page) { return fs.readFileSync(page, 'utf8'); }).join('\n');
    const engine = fs.readFileSync(path.join(moduleDir, 'assets', 'app.js'), 'utf8');
    if (source.includes('data-quiz') && !engine.includes('data-quiz') && !engine.includes('dataset.quiz')) {
      failures.push(path.relative(root, moduleDir) + ': pages ship data-quiz, app.js ignores it');
    }
    if (source.includes('ccq-panel') && !engine.includes('ccq-panel')) {
      failures.push(path.relative(root, moduleDir) + ': pages ship ccq-panel, app.js ignores it');
    }
  }
  assert.strictEqual(failures.length, 0, failures.slice(0, 8).join('\n'));
});

console.log('\n' + passed + ' tests passed');
