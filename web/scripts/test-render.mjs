import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import React from 'react';
import { renderToString } from 'react-dom/server';
import { createServer } from 'vite';
const nodes=JSON.parse(readFileSync('public/data/galaxy_nodes.json','utf8'));
const first=nodes.find(a=>a.name==='Ariana Grande');
assert(first);
const server=await createServer({server:{middlewareMode:true,hmr:false,ws:false},appType:'custom',logLevel:'error'});
try {
 const [{default:Galaxy},{Explorer},{default:SixDegrees},{default:MusicalDNA},{default:Discover},{default:AboutData}]=await Promise.all([
  server.ssrLoadModule('/src/Galaxy.tsx'),server.ssrLoadModule('/src/phase3.tsx'),server.ssrLoadModule('/src/Constellation.tsx'),server.ssrLoadModule('/src/MusicalDNA.tsx'),server.ssrLoadModule('/src/Discover.tsx'),server.ssrLoadModule('/src/AboutData.tsx')]);
 const cases=[['Galaxy',Galaxy,{artists:nodes,selected:null,select:()=>{}},'ARTIST GALAXY'],['Explorer',Explorer,{artist:first,artists:nodes,onSearch:()=>{}},'Ariana Grande'],['Six Degrees',SixDegrees,{artists:nodes,selected:first,onSelect:()=>{}},'First artist'],['Musical DNA',MusicalDNA,{artists:nodes,selected:first,onSelect:()=>{}},'First artist'],['Discover',Discover,{artists:nodes,selected:first,onSelect:()=>{}},'favorite artist'],['About',AboutData,{},'Data sources']];
 for(const [name,Component,props,expected] of cases){const output=renderToString(React.createElement(Component,props));assert(output.includes(expected),`${name} initial render missing ${expected}`);}
 console.log('Passed: server-side initial rendering of Galaxy, Explorer, Six Degrees, Musical DNA, Discover and About. This does not test browser interactions or WebGL.');
} finally {await server.close();}
