#!/usr/bin/env python3
"""Build a compact, evidence-linked core graph from cached MusicBrainz responses."""
import collections
import itertools
import json
import pathlib
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parents[1]
CACHE = ROOT / 'data/cache/pilot'
OUT = ROOT / 'data/processed/core'
EXCLUDE = {'Compilation', 'Live', 'Remix', 'DJ-mix', 'Mixtape/Street', 'Demo', 'Interview', 'Spokenword'}
VARIOUS = '89ad4ac3-39f7-470e-963a-56509c546377'

def main():
    seeds = sum((json.loads((ROOT / x).read_text()) for x in ('data/pilot_artists.json', 'data/core_reviewed_additions.json')), [])
    core = {s['mbid']: s for s in seeds}
    by_seed_name = {s['name']: s['mbid'] for s in seeds}
    requested_names = list(dict.fromkeys(x.strip() for x in (ROOT / 'data/core_artists.txt').read_text().splitlines() if x.strip()))
    artists = {i: {'mbid': i, 'name': s['name'], 'core': True, 'profile_acquired': False} for i, s in core.items()}
    official = {r['release_group_mbid']: r['source'] for r in json.loads((ROOT / 'data/pilot_official_review.json').read_text())}
    groups, membership, recordings, counts, candidates, coverage = {}, [], [], collections.Counter(), {}, {}
    for sidecar in sorted(CACHE.glob('*.url')):
        request = sidecar.read_text().splitlines()[0]
        parsed, file = urllib.parse.urlparse(request), sidecar.with_suffix('.json')
        if parsed.netloc != 'musicbrainz.org' or not file.exists():
            continue
        data = json.loads(file.read_text())
        params = urllib.parse.parse_qs(parsed.query)
        if parsed.path.startswith('/ws/2/artist/') and isinstance(data, dict) and data.get('id') in core:
            aid = data['id']
            artists[aid].update({k: data.get(k) for k in ('name', 'type', 'country', 'disambiguation', 'life-span')})
            artists[aid]['profile_acquired'] = True
            for rel in data.get('relations', []):
                other = rel.get('artist', {})
                if rel.get('type') == 'member of band' and other.get('id') and other['id'] != VARIOUS:
                    candidates.setdefault(other['id'], other)
                    counts[other['id']] += 1
                    membership.append((aid, other['id'], rel, request))
        elif parsed.path.rstrip('/') == '/ws/2/release-group' and 'query' in params and 'status:official' in params['query'][0]:
            for g in data.get('release-groups', []):
                official.setdefault(g['id'], request)
        elif parsed.path.rstrip('/') == '/ws/2/release-group' and 'artist' in params and params['artist'][0] in core:
            aid = params['artist'][0]
            cov = coverage.setdefault(aid, {'offsets': {}, 'reported': data.get('release-group-count')})
            cov['offsets'][int(params.get('offset', ['0'])[0])] = len(data.get('release-groups', []))
            for g in data.get('release-groups', []):
                groups.setdefault(g['id'], (g, request))
        elif parsed.path.startswith('/ws/2/recording/') and isinstance(data, dict) and data.get('id'):
            recordings.append((data, request))
    releases, excluded = [], []
    for gid, (g, request) in sorted(groups.items()):
        has_various = any(isinstance(c, dict) and c.get('artist', {}).get('id') == VARIOUS for c in g.get('artist-credit', []))
        if has_various or g.get('primary-type') not in ('Album', 'Single', 'EP') or EXCLUDE.intersection(g.get('secondary-types', [])):
            excluded.append({'mbid': gid, 'title': g.get('title'), 'reason': 'various_artists' if has_various else 'excluded_type',
                             'secondary_types': g.get('secondary-types', []), 'source': request})
            continue
        credit = []
        for c in g.get('artist-credit', []):
            if not isinstance(c, dict) or not c.get('artist', {}).get('id'):
                continue
            a = c['artist']
            if a['id'] == VARIOUS:
                continue
            credit.append({'mbid': a['id'], 'name': c.get('name') or a.get('name'), 'joinphrase': c.get('joinphrase', '')})
            if a['id'] not in core:
                candidates.setdefault(a['id'], a)
                counts[a['id']] += 1
        releases.append({'mbid': gid, 'title': g.get('title'), 'primary_type': g.get('primary-type'),
                         'secondary_types': g.get('secondary-types', []), 'first_release_date': g.get('first-release-date'),
                         'artist_credit': credit, 'status': 'verified_official' if gid in official else 'unverified',
                         'status_evidence': official.get(gid), 'source': request})
    frozen = set(json.loads((ROOT / 'data/peripheral_candidates.json').read_text()))
    selected = [x for x, n in sorted(counts.items(), key=lambda t: (-t[1], t[0])) if x not in core and x in frozen]
    for aid in selected:
        a = candidates[aid]
        artists[aid] = {'mbid': aid, 'name': a.get('name'), 'type': a.get('type'), 'core': False, 'profile_acquired': False}
    edges = {}
    for r in releases:
        relevant = sorted({c['mbid'] for c in r['artist_credit'] if c['mbid'] in artists})
        for a, b in itertools.combinations(relevant, 2):
            if not (a in core or b in core):
                continue
            key = ('release_group_co_credit', a, b)
            edges.setdefault(key, []).append({'release_group_mbid': r['mbid'], 'title': r['title'],
                                              'source': 'https://musicbrainz.org/release-group/' + r['mbid'],
                                              'release_status': r['status']})
    for a, b, rel, source in membership:
        if b not in artists:
            continue
        key = ('group_membership', *sorted((a, b)))
        evidence = {'source': source, 'type_id': rel.get('type-id'), 'begin': rel.get('begin'), 'end': rel.get('end'),
                    'source_artist_mbid': a, 'direction_from_source': rel.get('direction')}
        if evidence not in edges.setdefault(key, []):
            edges[key].append(evidence)
    for recording, source in recordings:
        credited = sorted({c['artist']['id'] for c in recording.get('artist-credit', []) if isinstance(c, dict)
                           and c.get('artist', {}).get('id') in artists})
        for a, b in itertools.combinations(credited, 2):
            if a not in core and b not in core:
                continue
            key = ('recording_co_credit', a, b)
            evidence = {'recording_mbid': recording['id'], 'title': recording.get('title'), 'source': source}
            if evidence not in edges.setdefault(key, []):
                edges[key].append(evidence)
    edge_list = [{'type': k[0], 'source_mbid': k[1], 'target_mbid': k[2], 'evidence': v} for k, v in sorted(edges.items())]
    adjacency = {k: set() for k in artists}
    for e in edge_list:
        a, b = e['source_mbid'], e['target_mbid']
        adjacency[a].add(b); adjacency[b].add(a)
    components, unseen = [], set(artists)
    while unseen:
        start = min(unseen); todo = [start]; seen = {start}
        for node in todo:
            for nxt in sorted(adjacency[node] - seen):
                seen.add(nxt); todo.append(nxt)
        unseen -= seen; components.append(len(seen))
    metrics = {'reviewed_core': len(core), 'core_profiles': sum(a['profile_acquired'] for a in artists.values() if a['core']),
               'release_groups': len(releases), 'release_status': dict(collections.Counter(r['status'] for r in releases)),
               'excluded_groups': len(excluded), 'nodes': len(artists), 'peripheral_nodes': len(selected),
               'edges_by_type': dict(collections.Counter(e['type'] for e in edge_list)),
               'components': len(components), 'largest_component': max(components, default=0)}
    def complete(aid):
        cov = coverage.get(aid)
        if not cov or cov['reported'] is None:
            return False
        next_offset = 0
        while next_offset in cov['offsets'] and cov['offsets'][next_offset] > 0:
            next_offset += cov['offsets'][next_offset]
        return next_offset >= cov['reported']
    identities = [{'seed_name': name, 'mbid': by_seed_name.get(name),
                   'identity_status': 'reviewed' if name in by_seed_name else 'pending',
                   'source': 'https://musicbrainz.org/artist/' + by_seed_name[name] if name in by_seed_name else None,
                   'profile_acquired': artists[by_seed_name[name]]['profile_acquired'] if name in by_seed_name else False,
                   'release_groups_complete': complete(by_seed_name[name]) if name in by_seed_name else False}
                  for name in requested_names]
    OUT.mkdir(parents=True, exist_ok=True)
    for filename, data in [('core_identity_status', identities), ('artists', list(artists.values())), ('release_groups', releases), ('excluded_groups', excluded), ('edges', edge_list), ('metrics', metrics)]:
        (OUT / (filename + '.json')).write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n')
    print(json.dumps(metrics, indent=2))

if __name__ == '__main__':
    main()
