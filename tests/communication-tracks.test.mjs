import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';

const TRACKS = [
  { hub: 'manuals/it/communication/b1/index.html', level: 'B1', count: 5, levelHub: 'manuals/it/index-b1.html' },
  { hub: 'manuals/el/communication/a2/index.html', level: 'A2', count: 5, levelHub: 'manuals/el/index-a2.html' },
];

for (const track of TRACKS) {
  const dir = path.join(path.dirname(track.hub), 'topics');
  const topics = fs.readdirSync(dir).filter(name => name.endsWith('.html')).sort();
  const hub = fs.readFileSync(track.hub, 'utf8');

  test(`${track.level} communication track has ${track.count} topics`, () => {
    assert.equal(topics.length, track.count);
  });

  test(`${track.level} communication hub links every topic`, () => {
    for (const topic of topics) {
      assert.match(hub, new RegExp(`topics/${topic.replace('.', '\\.')}`), `${track.hub} is missing ${topic}`);
    }
  });

  test(`${track.level} communication topics are complete pages`, () => {
    for (const topic of topics) {
      const html = fs.readFileSync(path.join(dir, topic), 'utf8');
      assert.match(html, new RegExp(`data-level="${track.level}"`), `${topic} has the wrong level`);
      assert.match(html, /class="quiz-panel"/, `${topic} has no quiz`);
      assert.match(html, /class="print-key"/, `${topic} has no print key`);
    }
  });

  test(`${track.level} level hub links the communication track`, () => {
    const html = fs.readFileSync(track.levelHub, 'utf8');
    assert.match(html, new RegExp(path.relative(path.dirname(track.levelHub), track.hub).replace(/\\/g, '/')));
  });
}
