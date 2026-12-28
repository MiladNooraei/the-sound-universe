#!/usr/bin/env python3
"""Build an evidence-linked, pilot-only graph from cached MusicBrainz JSON."""
import collections
import itertools
import json
import pathlib
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parents[1]
CACHE = ROOT / 'data/cache/pilot'
OUT = ROOT / 'data/processed/pilot'

def main():
    seeds = json.loads((ROOT / 'data/pilot_artists.json').read_text())
    ids = {s['mbid'] for s in seeds}
    artists = {s['mbid']: {'mbid': s['mbid'], 'name': s['name'], 'pilot': True} for s in seeds}
    groups, official, relations = {}, {}, []
    for review in json.loads((ROOT / 'data/pilot_official_review.json').read_text()):
        official[review['release_group_mbid']] = review['source']
    for sidecar in sorted(CACHE.glob('*.url')):
        lines = sidecar.read_text().splitlines()
        request = lines[0]
        parsed = urllib.parse.urlparse(request)
        if parsed.netloc != 'musicbrainz.org':
            continue
        file = sidecar.with_suffix('.json')
        if not file.exists():
            continue
        data = json.loads(file.read_text())
        params = urllib.parse.parse_qs(parsed.query)
        if parsed.path.startswith('/ws/2/artist/') and isinstance(data, dict) and data.get('id') in ids:
            aid = data['id']
            artists[aid].update({k: data.get(k) for k in ('name', 'type', 'disambiguation', 'country', 'life-span')})
            for rel in data.get('relations', []):
                if rel.get('type') == 'member of band' and rel.get('artist', {}).get('id'):
                    other = rel['artist']
                    artists.setdefault(other['id'], {'mbid': other['id'], 'name': other['name'], 'pilot': False, 'type': other.get('type')})
                    relations.append((aid, other['id'], rel, request))
        elif parsed.path.rstrip('/') == '/ws/2/release-group' and 'query' in params:
            for group in data.get('release-groups', []):
                official.setdefault(group['id'], request)
        elif parsed.path.rstrip('/') == '/ws/2/release-group' and 'artist' in params:
            for group in data.get('release-groups', []):
                groups.setdefault(group['id'], (group, request))
    releases, edges = [], {}
    excluded = {'Compilation', 'Live', 'Remix', 'DJ-mix', 'Mixtape/Street', 'Demo', 'Interview', 'Spokenword'}
    for gid, (g, source) in sorted(groups.items()):
        if gid not in official or g.get('primary-type') not in ('Album', 'Single', 'EP'):
            continue
        if excluded.intersection(g.get('secondary-types', [])):
            continue
        credit = []
        for item in g.get('artist-credit', []):
            if isinstance(item, dict) and item.get('artist', {}).get('id'):
                a = item['artist']
                credit.append({'mbid': a['id'], 'name': item.get('name') or a.get('name'), 'joinphrase': item.get('joinphrase', '')})
        releases.append({'mbid': gid, 'title': g.get('title'), 'primary_type': g.get('primary-type'),
                         'secondary_types': g.get('secondary-types', []), 'first_release_date': g.get('first-release-date'),
                         'artist_credit': credit, 'source': source, 'official_evidence_query': official[gid]})
        present = sorted({c['mbid'] for c in credit if c['mbid'] in ids})
        for a, b in itertools.combinations(present, 2):
            key = ('release_group_co_credit', a, b)
            edges.setdefault(key, []).append({'release_group_mbid': gid, 'title': g.get('title'),
                                               'source': 'https://musicbrainz.org/release-group/' + gid,
                                               'official_evidence_query': official[gid]})
    for a, b, rel, source in relations:
        lo, hi = sorted((a, b))
        key = ('group_membership', lo, hi)
        evidence = {'source': source, 'type_id': rel.get('type-id'), 'begin': rel.get('begin'), 'end': rel.get('end'),
                    'direction_from_source': rel.get('direction'), 'source_artist_mbid': a}
        if evidence not in edges.setdefault(key, []):
            edges[key].append(evidence)
    edge_list = [{'type': kind, 'source_mbid': a, 'target_mbid': b, 'evidence': evidence}
                 for (kind, a, b), evidence in sorted(edges.items())]
    adjacency = {a: set() for a in artists}
    for e in edge_list:
        adjacency[e['source_mbid']].add(e['target_mbid'])
        adjacency[e['target_mbid']].add(e['source_mbid'])
    remaining, components = set(artists), []
    while remaining:
        start = min(remaining)
        queue, seen = [start], {start}
        for node in queue:
            for nxt in sorted(adjacency[node] - seen):
                seen.add(nxt); queue.append(nxt)
        remaining -= seen
        components.append(sorted(seen))
    metrics = {'nodes': len(artists), 'pilot_nodes': len(ids), 'edges_by_type': dict(collections.Counter(e['type'] for e in edge_list)),
               'components': sorted([len(c) for c in components], reverse=True),
               'degrees': sorted([{'name': artists[k]['name'], 'mbid': k, 'degree': len(v)} for k, v in adjacency.items()], key=lambda x: (-x['degree'], x['name'])),
               'unique_release_groups': len(releases), 'official_index_coverage': len(official)}
    by_name = {a['name']: k for k, a in artists.items()}
    paths = []
    for left, right in [('Ariana Grande', 'Lady Gaga'), ('Shawn Mendes', 'Lady Gaga'), ('Dua Lipa', 'Rihanna'), ('Taylor Swift', 'Drake'), ('Harry Styles', 'One Direction')]:
        if left not in by_name or right not in by_name:
            continue
        start, end = by_name[left], by_name[right]
        queue, previous = [start], {start: None}
        for node in queue:
            if node == end:
                break
            for nxt in sorted(adjacency[node]):
                if nxt not in previous:
                    previous[nxt] = node
                    queue.append(nxt)
        path = []
        if end in previous:
            current = end
            while current is not None:
                path.append({'mbid': current, 'name': artists[current]['name']})
                current = previous[current]
            path.reverse()
        paths.append({'from': left, 'to': right, 'path': path})
    metrics['example_shortest_paths'] = paths
    OUT.mkdir(parents=True, exist_ok=True)
    for name, value in [('artists', list(artists.values())), ('release_groups', releases), ('edges', edge_list), ('metrics', metrics)]:
        (OUT / (name + '.json')).write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')
    print(json.dumps(metrics, indent=2, ensure_ascii=False))

if __name__ == '__main__':
    main()
