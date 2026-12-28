import assert from 'node:assert/strict';
import { pathPositions, pathFrame } from '../src/pathLayout.ts';
import { shortestPath } from '../src/path.ts';
for (const count of [2, 3, 8, 20, 100, 890]) for (const aspect of [.2, .45, 1, 1.8]) {
  const points=pathPositions(count), fov=42, {center,distance}=pathFrame(points,aspect,fov), tangent=Math.tan(fov*Math.PI/360);
  assert.equal(points.length,count); assert(Number.isFinite(distance));
  for(const [x,y,z] of points){const depth=distance+center[2]-z;assert(depth>0);assert(Math.abs(y-center[1])<depth*tangent);assert(Math.abs(x-center[0])<depth*tangent*aspect);}
}
const edges=[{id:1,a:'a',b:'b',type:'recording_co_credit'},{id:2,a:'b',b:'c',type:'group_membership'},{id:3,a:'a',b:'c',type:'release_group_co_credit'}];
assert.deepEqual(shortestPath('a','c',edges)?.map(e=>e.id),[1,2]);
assert.deepEqual(shortestPath('a','c',edges,true)?.map(e=>e.id),[3]);
assert.equal(shortestPath('a','d',edges),null);
console.log('Passed: constellation framing for 2–890 artists at portrait, square and widescreen aspects; path policies and unavailable paths.');
