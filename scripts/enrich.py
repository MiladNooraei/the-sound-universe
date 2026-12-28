#!/usr/bin/env python3
"""Incrementally enrich the frozen artist set; cached responses are never overwritten."""
import argparse
import collections
import datetime
import json
import pathlib
import time
from acquire import ROOT, CACHE, Client, url

WD = ROOT / 'data/cache/wikidata'

def genres(client, peripheral_limit):
    artists = json.loads((ROOT / 'data/processed/core/artists.json').read_text())
    selected = [a for a in artists if a['core']] + [a for a in artists if not a['core']][:peripheral_limit]
    WD.mkdir(parents=True, exist_ok=True)
    failures = 0
    for start in range(0, len(selected), 10):
        batch = selected[start:start + 10]
        path = WD / ('batch_' + str(start // 10).zfill(3) + '.json')
        ids = [a['mbid'] for a in batch]
        if path.exists() and json.loads(path.read_text()).get('requested') == ids:
            print('Wikidata cached', start, flush=True); continue
        values = ' '.join(json.dumps(x) for x in ids)
        query = '''SELECT ?mbid ?item ?genre ?genreLabel WHERE {
          VALUES ?mbid { %s }
          ?item wdt:P434 ?mbid .
          OPTIONAL { ?item wdt:P136 ?genre . OPTIONAL { ?genre rdfs:label ?genreLabel . FILTER(LANG(?genreLabel) = "en") } }
        }''' % values
        request = url('https://query.wikidata.org/sparql', query=query, format='json')
        result = client.get(request)
        if result is None:
            failures += 1
            print('Wikidata batch pending', start, flush=True)
            if failures >= 3:
                print('Repeated service failures; stopping Wikidata requests.', flush=True); break
            continue
        failures = 0
        path.write_text(json.dumps({'requested': ids, 'source': request, 'retrieved_at': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'results': result}, ensure_ascii=False) + '\n')
        print('Wikidata acquired', start, len(result.get('results', {}).get('bindings', [])), flush=True)

def recordings(client, limit, skip_titles):
    artists = json.loads((ROOT / 'data/processed/core/artists.json').read_text())
    core = {x['mbid'] for x in artists if x['core']}
    groups = json.loads((ROOT / 'data/processed/core/release_groups.json').read_text())
    edges = json.loads((ROOT / 'data/processed/core/edges.json').read_text())
    existing = {tuple(sorted((e['source_mbid'], e['target_mbid']))) for e in edges if e['type'] == 'recording_co_credit'}
    candidates = []
    for g in groups:
        ids = sorted({c['mbid'] for c in g['artist_credit']} & core)
        if g['primary_type'] != 'Single' or len(ids) != 2 or tuple(ids) in existing or 'remix' in g['title'].lower() or g['title'] in skip_titles:
            continue
        candidates.append((g['status'] != 'verified_official', g['title'], g, tuple(ids)))
    used = set(); done = 0; errors = 0; targets = []
    for _, _, group, pair in sorted(candidates, key=lambda x: (x[0], x[1])):
        if pair in used: continue
        used.add(pair); done += 1
        failures_before = len(client.failures)
        print('Recording target:', group['title'], flush=True)
        browse = client.get(url('https://musicbrainz.org/ws/2/release', **{'release-group':group['mbid'], 'fmt':'json', 'limit':25}))
        if browse is None:
            errors += 1
        else:
            official = next((r for r in browse.get('releases', []) if r.get('status') == 'Official'), None)
            if official:
                release = client.get(url('https://musicbrainz.org/ws/2/release/' + official['id'], fmt='json', inc='recordings+artist-credits'))
                if release is None: errors += 1
                else:
                    track = next((t.get('recording', {}).get('id') for m in release.get('media', []) for t in m.get('tracks', []) if t.get('recording', {}).get('id')), None)
                    if track and client.get(url('https://musicbrainz.org/ws/2/recording/' + track, fmt='json', inc='artist-credits+artist-rels')) is None: errors += 1
        targets.append({'title':group['title'], 'release_group_mbid':group['mbid'], 'core_artist_mbids':pair,
                        'status':'pending_request_failure' if len(client.failures) > failures_before else 'checked',
                        'failed_urls':client.failures[failures_before:]})
        (CACHE / 'enrichment_recording_status.json').write_text(json.dumps(targets, ensure_ascii=False, indent=2) + '\n')
        if done >= limit or errors >= 3: break
    print(json.dumps({'targets_attempted':done, 'errors':errors, 'failures':client.failures}, indent=2))

def identities(client):
    artists = json.loads((ROOT / 'data/processed/core/artists.json').read_text())
    items = sorted({a['wikidata_item'].rsplit('/', 1)[-1] for a in artists if a['core'] and a.get('wikidata_item')})
    for start in range(0, len(items), 40):
        ids = items[start:start + 40]
        path = WD / ('identity_' + str(start // 40).zfill(3) + '.json')
        if path.exists() and json.loads(path.read_text()).get('requested') == ids:
            print('Identity labels cached', start, flush=True); continue
        request = url('https://www.wikidata.org/w/api.php', action='wbgetentities', ids='|'.join(ids), props='labels|aliases', languages='en', format='json')
        data = client.get(request)
        if data:
            path.write_text(json.dumps({'requested':ids, 'source':request, 'results':data}, ensure_ascii=False) + '\n')
            print('Identity labels acquired', start, flush=True)

def main():
    p = argparse.ArgumentParser(); p.add_argument('--contact', required=True); p.add_argument('--peripherals', type=int, default=0); p.add_argument('--recordings', type=int, default=0); p.add_argument('--skip-genres', action='store_true'); p.add_argument('--skip-title', action='append', default=[]); p.add_argument('--timeout', type=int, default=45); p.add_argument('--validate-identities', action='store_true')
    a = p.parse_args(); CACHE.mkdir(parents=True, exist_ok=True)
    client = Client(a.contact, max_attempts=2, timeout=a.timeout)
    if not a.skip_genres: genres(client, a.peripherals)
    if a.recordings: recordings(client, a.recordings, set(a.skip_title))
    if a.validate_identities: identities(client)
    print(json.dumps({'network_attempts':client.network_requests, 'cache_hits':client.cache_hits, 'failed_urls':client.failures}, indent=2))

if __name__ == '__main__': main()
