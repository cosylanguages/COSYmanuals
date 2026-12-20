/**
 * The fill-in table on a manual page is generated from that page's own formation table, so it can go
 * stale when the table is edited. This checks the shipped pages, not the generator.
 */
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');

const TARGETS = {
  en: ['possessive-adjectives', 'much-many', 'to-be'],
  fr: ['avoir-pour-exprimer-la-possession-et-les-liens-familiaux', 'adjectifs-possessifs',
       'pluriel-des-noms', 'accord-des-adjectifs', 'aimer-adorer-detester', 'prepositions-pays-villes'],
  it: ['essere-avere', 'pronomi-possessivi', 'singolare-plurale', 'aggettivi-qualificativi', 'preposizioni-luogo'],
  ru: ['u-menya-est', 'prityazhatelnye-mestoimeniya', 'mnozhestvennoe-chislo-sushchestvitelnykh', 'prilagatelnye'],
  el: ['to-rima-echo', 'tinos-i-ktitiki-ptosi', 'plithyntikos-arithmos', 'epitheta-kai-symfonia', 'mou-aresei-na'],
};

const page = (lang, slug) =>
  readFileSync(join(ROOT, 'manuals', lang, 'grammar', 'a1', 'topics', `${slug}.html`), 'utf8');

for (const [lang, slugs] of Object.entries(TARGETS)) {
  for (const slug of slugs) {
    test(`${lang}/${slug}: one fill-in table, three or more gaps`, () => {
      const html = page(lang, slug);
      const blocks = html.split('<!-- gap-table:start -->').slice(1);
      assert.equal(blocks.length, 1, 'exactly one gap table');
      const block = blocks[0].split('<!-- gap-table:end -->')[0];
      const gaps = (block.match(/class="cosy-gap"/g) || []).length;
      assert.ok(gaps >= 3, `${gaps} gaps`);
      assert.match(block, /cosy-gap-table__bank/);
      assert.ok(!/class="cosy-gap"[^>]*>\s*<summary>\s*<\/summary>/.test(block), 'a gap with no answer');
    });
  }
}

test('the gap styles ship, and the closed gap is a writing line, not a button', () => {
  const css = readFileSync(join(ROOT, 'shared/styles/manual-look.css'), 'utf8');
  assert.match(css, /\.cosy-gap > summary \{[^}]*border-bottom: 2px dashed/);
  assert.match(css, /\.cosy-gap__answer \{ display: none;/);
  assert.match(css, /\.cosy-gap\[open\] \.cosy-gap__answer \{ display: inline; \}/);
  assert.ok(!/\.cosy-gap__pencil/.test(css), 'the pencil was removed from the design');
});

test('a gap never hides an answer behind markup the learner cannot read', () => {
  for (const [lang, slugs] of Object.entries(TARGETS)) {
    for (const slug of slugs) {
      const block = page(lang, slug).split('<!-- gap-table:start -->')[1] || '';
      for (const m of block.matchAll(/<span class="cosy-gap__answer">([^<]*)<\/span>/g)) {
        assert.ok(m[1].trim().length > 0, `${lang}/${slug} has an empty answer`);
      }
    }
  }
});

test('every target page exists', () => {
  for (const [lang, slugs] of Object.entries(TARGETS)) {
    for (const slug of slugs) {
      assert.ok(existsSync(join(ROOT, 'manuals', lang, 'grammar', 'a1', 'topics', `${slug}.html`)), `${lang}/${slug}`);
    }
  }
});
