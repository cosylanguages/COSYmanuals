import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const ROOTS = ['manuals', 'library'];
const A0 = /(?<![A-Za-z0-9])(?:A0|Α0)(?![A-Za-z0-9])/;

function htmlFiles(dir) {
  const out = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) out.push(...htmlFiles(full));
    else if (entry.name.endsWith('.html')) out.push(full);
  }
  return out;
}

function visibleText(html) {
  return html
    .replace(/<style\b[^>]*>[\s\S]*?<\/style>/gi, ' ')
    .replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, ' ')
    .replace(/\sstyle="[^"]*"/gi, '')
    .replace(/<[^>]+>/g, ' ');
}

test('user-facing HTML has no CEFR A0 labels', () => {
  const offenders = [];
  for (const root of ROOTS) {
    for (const file of htmlFiles(root)) {
      if (A0.test(visibleText(fs.readFileSync(file, 'utf8')))) offenders.push(file);
    }
  }
  assert.deepEqual(offenders, [], `A0 labels found in:\n${offenders.join('\n')}`);
});
