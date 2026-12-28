import assert from 'node:assert/strict';
import { panelFor } from '../src/routes.ts';
assert.equal(panelFor('/'), null);
assert.equal(panelFor('/galaxy'), null);
for (const path of ['/artist','/connect','/dna','/discover','/about']) assert.equal(panelFor(path), path);
assert.equal(panelFor('/artist/f4fdbb4c-e4b7-47a0-b83b-d91bbfcfa387'), '/artist');
assert.equal(panelFor('/not-found'), null);
console.log('Passed: in-page navigation, artist deep-link mapping, and non-panel routes.');
