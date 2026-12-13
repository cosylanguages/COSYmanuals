import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const MANUALS = [
  { dir: 'manuals/it/general/a2', lang: 'it', level: 'A2', teacher: 'manuals/it/teacher-access.html' },
  { dir: 'manuals/it/general/b1', lang: 'it', level: 'B1', teacher: 'manuals/it/teacher-access.html' },
  { dir: 'manuals/el/general/a2', lang: 'el', level: 'A2', teacher: 'manuals/el/teacher-access.html' },
];
const PAGES = ['grammar', 'vocabulary', 'communication'];

for (const manual of MANUALS) {
  test(`${manual.lang} general ${manual.level} manual is complete`, () => {
    for (const page of PAGES) {
      for (const ext of ['html', 'md']) {
        assert.ok(fs.existsSync(path.join(manual.dir, `${page}.${ext}`)), `missing ${page}.${ext}`);
      }
      const html = fs.readFileSync(path.join(manual.dir, `${page}.html`), 'utf8');
      assert.match(html, new RegExp(`<html lang="${manual.lang}"`), `${page}.html has the wrong lang`);
      assert.match(html, new RegExp(`data-level="${manual.level}"`), `${page}.html has the wrong level`);
      assert.match(html, /manual-look\.css/, `${page}.html has no manual styling`);
      assert.match(html, /rel="canonical"/, `${page}.html has no canonical URL`);
      assert.match(html, /rel="icon"/, `${page}.html has no favicon`);
    }
    assert.ok(fs.existsSync(path.join(manual.dir, 'index.html')));
  });

  test(`${manual.lang} teacher access links the ${manual.level} general manual`, () => {
    const html = fs.readFileSync(manual.teacher, 'utf8');
    const link = `${manual.dir.split('/').slice(2).join('/')}/index.html`;
    assert.match(html, new RegExp(link.replace(/\./g, '\\.')));
  });
}
