import { cpSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
const from = fileURLToPath(new URL('../../data/analysis/lazy/', import.meta.url));
const to = fileURLToPath(new URL('../public/data/', import.meta.url));
if (!existsSync(from)) throw new Error('Frozen analytical assets are missing.');
mkdirSync(to, { recursive: true });
cpSync(from, to, { recursive: true, force: true });
const read = path => JSON.parse(readFileSync(new URL(`../public/data/${path}`, import.meta.url), 'utf8'));
const nodes = read('galaxy_nodes.json');
const edges = read('galaxy_edges.json');
const manifest = read('manifest.json');
const artistIds = new Set(nodes.map(node => node.mbid));
const coreCount = nodes.filter(node => node.core).length;
if (artistIds.size !== nodes.length || nodes.length !== manifest.source_freeze.artist_count || coreCount !== manifest.source_freeze.core_count) throw new Error('Frozen artist index does not match its manifest.');
let releaseGroups = 0;
let genreCoverage = 0;
const seenArtists = new Set();
// Compact release summaries let profiles list dates without loading tracklist shards.
mkdirSync(new URL('../public/data/catalog_summary/', import.meta.url), { recursive: true });
for (const prefix of '0123456789abcdef') {
  const catalog = read(`catalog/${prefix}.json`);
  const summaries = Object.fromEntries(Object.entries(catalog).map(([id, record]) => [id, record.group]));
  releaseGroups += Object.keys(summaries).length;
  writeFileSync(new URL(`../public/data/catalog_summary/${prefix}.json`, import.meta.url), JSON.stringify(summaries));
  const artists = read(`artists/${prefix}.json`);
  for (const [id, artist] of Object.entries(artists)) {
    if (!artistIds.has(id) || seenArtists.has(id)) throw new Error(`Unexpected artist in shard: ${id}`);
    seenArtists.add(id);
    if (artist.features.genres.length) genreCoverage++;
  }
}
if (seenArtists.size !== nodes.length) throw new Error('Artist shards do not cover the frozen index.');
const snapshot = manifest.source_freeze.source_snapshot;
const about = {
  artists: nodes.length,
  core_artists: coreCount,
  typed_connections: edges.length,
  release_groups: releaseGroups,
  artists_with_genres: genreCoverage,
  frozen_at_utc: manifest.source_freeze.frozen_at_utc,
  musicbrainz_snapshot: snapshot.match(/MusicBrainz core (\d{4}-\d{2}-\d{2})/)?.[1] || null,
  wikidata_snapshot: snapshot.match(/Wikidata cache (\d{4}-\d{2}-\d{2})/)?.[1] || null,
};
writeFileSync(new URL('../public/data/about.json', import.meta.url), JSON.stringify(about));
console.log('Prepared frozen, lazy-loading analytical assets and dataset statistics.');
