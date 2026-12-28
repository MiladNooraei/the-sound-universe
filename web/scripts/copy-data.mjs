import { cpSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
const from = fileURLToPath(new URL('../../data/analysis/lazy/', import.meta.url));
const to = fileURLToPath(new URL('../public/data/', import.meta.url));
if (!existsSync(from)) throw new Error('Frozen analytical assets are missing.');
mkdirSync(to, { recursive: true });
cpSync(from, to, { recursive: true, force: true });
// Compact release summaries let profiles list dates without loading tracklist shards.
mkdirSync(new URL('../public/data/catalog_summary/', import.meta.url), { recursive: true });
for (const prefix of '0123456789abcdef') {
  const catalog = JSON.parse(readFileSync(new URL(`../public/data/catalog/${prefix}.json`, import.meta.url), 'utf8'));
  const summaries = Object.fromEntries(Object.entries(catalog).map(([id, record]) => [id, record.group]));
  writeFileSync(new URL(`../public/data/catalog_summary/${prefix}.json`, import.meta.url), JSON.stringify(summaries));
}
console.log('Prepared frozen, lazy-loading analytical assets.');
