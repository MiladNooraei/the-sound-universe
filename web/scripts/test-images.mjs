import assert from 'node:assert/strict';
import fs from 'node:fs';
const artists=JSON.parse(fs.readFileSync('../data/processed/core/artists.json','utf8'));
const photos=JSON.parse(fs.readFileSync('public/artist-images.json','utf8'));
const lookup=new Map(artists.map(a=>[a.mbid,a]));
for (const [id,p] of Object.entries(photos)) {
  const artist=lookup.get(id); assert(artist,`Unknown artist ${id}`); assert.equal(artist.wikidata_item.split('/').at(-1),p.wikidata);
  assert(p.author&&p.attribution&&p.file.startsWith('File:'));
  assert.equal(new URL(p.source).hostname,'commons.wikimedia.org');
  assert(['upload.wikimedia.org','thumb.wikimedia.org'].includes(new URL(p.thumbnail).hostname));
  assert(/^(CC BY(?:-SA)? [234]\.0|CC0|Public domain)/i.test(p.license));
  if(p.license_url) assert.equal(new URL(p.license_url).protocol,'https:');
}
console.log(`Passed: ${Object.keys(photos).length} mapped Commons photo records, identities, URLs and attribution/license fields.`);
