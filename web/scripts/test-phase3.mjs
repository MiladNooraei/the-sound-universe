import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { shortestPath } from '../src/path.ts';
const read = path => JSON.parse(readFileSync(new URL(`../public/data/${path}`, import.meta.url), 'utf8'));
const nodes = read('galaxy_nodes.json');
const edges = read('galaxy_edges.json');
const ids = new Map(nodes.map(x => [x.name, x.mbid]));
assert.equal(nodes.length, 890);
const a = ids.get('Ariana Grande'), b = ids.get('Lady Gaga');
assert(a && b);
const path = shortestPath(a, b, edges);
assert(path && path.length > 0);
let cursor = a;
for (const edge of path) {
  assert(['recording_co_credit', 'group_membership'].includes(edge.type));
  assert(edge.a === cursor || edge.b === cursor);
  cursor = edge.a === cursor ? edge.b : edge.a;
  const evidence = read(`edge_evidence/${(edge.id % 16).toString(16)}.json`)[edge.id];
  assert(evidence?.some(x => x.source));
}
assert.equal(cursor, b);
assert.deepEqual(shortestPath(a, a, edges), []);
const onlyRelease = [{ id: 1, a: 'a', b: 'b', type: 'release_group_co_credit' }];
assert.equal(shortestPath('a', 'b', onlyRelease), null);
assert.equal(shortestPath('a', 'b', onlyRelease, true)?.length, 1);
assert.equal(shortestPath('a', 'z', edges), null);
const shortcuts = [{id:1,a:'a',b:'b',type:'recording_co_credit'}, {id:2,a:'b',b:'c',type:'group_membership'}, {id:3,a:'a',b:'c',type:'recording_co_credit'}];
assert.equal(shortestPath('a', 'c', shortcuts)?.length, 1);
const detail = read(`artists/${a[0]}.json`)[a];
assert(detail.release_group_mbids.length);
for (const id of detail.release_group_mbids) {
  const summary = read(`catalog_summary/${id[0]}.json`)[id];
  assert(summary && summary.mbid === id);
  const original = read(`catalog/${id[0]}.json`)[id];
  assert.deepEqual(summary, original.group);
}
console.log(`Passed: ${nodes.length} artist index, default and optional edge policies, shortest/no/same paths, ${path.length}-hop Ariana–Gaga evidence, and ${detail.release_group_mbids.length} release summaries.`);
