import test from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.dirname(path.dirname(fileURLToPath(import.meta.url)));

test('extractor ignores parked and archive curricula', () => {
  const script = [
    'import json, sys',
    'sys.path.insert(0, "scripts")',
    'from extract_manuals import iter_curriculum_files',
    'print(json.dumps([str(f) for f in iter_curriculum_files()]))',
  ].join('\n');
  const result = spawnSync('python3', ['-c', script], { cwd: ROOT, encoding: 'utf8' });
  assert.equal(result.status, 0, result.stderr || result.stdout);
  const files = JSON.parse(result.stdout);
  assert.ok(files.length > 0);
  assert.deepEqual(files.filter(file => file.includes('_out_of_scope')), []);
  assert.ok(files.includes('curriculums/it/general/A2.json'));
});
