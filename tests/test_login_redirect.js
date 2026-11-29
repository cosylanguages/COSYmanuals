const assert = require('assert');
const fs = require('fs');
const path = require('path');

const root = path.join(__dirname, '..');
const read = (file) => fs.readFileSync(path.join(root, file), 'utf8');

// The public root index no longer starts a sign-in flow: it links to the open
// library. Protected-manual sign-in lives in the studio renderer and the
// publisher, which still must return to the requested manual and bust the
// cached login HTML.
const manualCore = read('shared/studio/manual-core.js');
const generator = read('scripts/manual_to_record.py');

assert.match(manualCore, /redirect=' \+ encodeURIComponent\(manualUrl\) \+ '&v=20261125-1'/);
assert.match(generator, /\+ "&v=20261125-1"/);

console.log('✔ Protected-manual sign-in links return to the requested manual and bust the cached login HTML.');
