import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const curriculumRoot = path.join(root, 'curriculums');
const registry = JSON.parse(fs.readFileSync(path.join(root, 'data/courses/courses.json'), 'utf8'));
const CEFR_ORDER = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2'];

function actualCourses() {
  const actual = new Map();
  for (const entry of fs.readdirSync(curriculumRoot, { withFileTypes: true })) {
    if (!entry.isDirectory() || entry.name.startsWith('_')) continue;
    const byType = {};
    const languageRoot = path.join(curriculumRoot, entry.name);
    for (const typeEntry of fs.readdirSync(languageRoot, { withFileTypes: true })) {
      if (!typeEntry.isDirectory()) continue;
      const levels = fs
        .readdirSync(path.join(languageRoot, typeEntry.name))
        .filter(file => file.endsWith('.json'))
        .map(file => path.basename(file, '.json'))
        .sort((a, b) => CEFR_ORDER.indexOf(a) - CEFR_ORDER.indexOf(b));
      if (levels.length) byType[typeEntry.name] = levels;
    }
    actual.set(entry.name, byType);
  }
  return actual;
}

test('courses.json matches the curriculum folders', () => {
  const actual = actualCourses();
  const registered = new Map(registry.languages.map(language => [language.iso, language]));

  for (const [iso, byType] of actual) {
    const language = registered.get(iso);
    assert.ok(language, `${iso} is in curriculums/ but not data/courses/courses.json`);
    assert.deepEqual(
      [...language.course_types_available].sort(),
      Object.keys(byType).sort(),
      `${iso} course types drift from curriculums/`
    );
    for (const [type, levels] of Object.entries(byType)) {
      assert.deepEqual(
        language.levels_available[type],
        levels,
        `${iso}/${type} levels drift from curriculums/`
      );
    }
  }
});
