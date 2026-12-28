import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { compareSets, compareNeighbors } from '../src/dnaMetrics.ts';
const g=compareSets(['pop','rock','pop'],['pop','jazz']);
assert.equal(g.similarity,1/3); assert.deepEqual(g.shared,['pop']); assert.deepEqual(g.onlyA,['rock']); assert.deepEqual(g.onlyB,['jazz']);
assert.equal(compareSets(['pop'],['jazz']).similarity,0);
for(const [a,b] of [[[],[]],[['pop'],[]],[[],['pop']]]){const c=compareSets(a,b);assert.equal(c.similarity,null);assert.equal(c.comparable,false);assert.deepEqual(c.onlyA,[]);assert.deepEqual(c.onlyB,[]);}
const edge=(id,a,b,type='recording_co_credit')=>({id,a,b,type});
const edges=[edge(1,'a','x'),edge(2,'a','x','release_group_co_credit'),edge(3,'b','x','group_membership'),edge(4,'b','y'),edge(5,'a','b')];
let n=compareNeighbors('a','b',edges);assert.equal(n.similarity,.5);assert.deepEqual(n.shared,['x']);
assert.equal(compareNeighbors('a','b',[edge(1,'a','x'),edge(2,'b','y')]).similarity,0);
assert.equal(compareNeighbors('a','b',[edge(1,'a','x')]).similarity,null);
assert.equal(compareNeighbors('a','b',[edge(1,'a','b')]).similarity,null);
assert.equal(compareNeighbors('a','b',[edge(1,'a','b'),edge(2,'b','x')]).similarity,null);
assert.equal(compareNeighbors('a','a',[edge(1,'a','x')]).similarity,1);
const data=JSON.parse(readFileSync('public/data/galaxy_nodes.json','utf8'));const graph=JSON.parse(readFileSync('public/data/galaxy_edges.json','utf8'));const byName=new Map(data.map(x=>[x.name,x.mbid]));
const actual=compareNeighbors(byName.get('Ariana Grande'),byName.get('The Weeknd'),graph);
assert(actual.comparable&&actual.shared.length>0&&actual.similarity>0&&actual.similarity<=1);
for(const id of actual.shared){assert(graph.some(e=>[e.a,e.b].includes(id)&&[e.a,e.b].includes(byName.get('Ariana Grande'))));assert(graph.some(e=>[e.a,e.b].includes(id)&&[e.a,e.b].includes(byName.get('The Weeknd'))));}
console.log(`Passed: genre and neighbor Jaccard, duplicates, zero versus missing, pair exclusion and ${actual.shared.length} evidence-backed mutual Ariana–Weeknd neighbors.`);
