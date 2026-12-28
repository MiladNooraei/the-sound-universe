#!/usr/bin/env python3
"""Check identifiers, provenance, edge evidence and excluded source boundaries."""
import collections
import json
import pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'data/processed/core'
def main():
    artists = json.loads((OUT / 'artists.json').read_text())
    releases = json.loads((OUT / 'release_groups.json').read_text())
    edges = json.loads((OUT / 'edges.json').read_text())
    tracks = json.loads((OUT / 'release_tracks.json').read_text()) if (OUT / 'release_tracks.json').exists() else []
    ids = [a['mbid'] for a in artists]; assert len(ids) == len(set(ids))
    rids = [r['mbid'] for r in releases]; assert len(rids) == len(set(rids))
    valid = set(ids)
    for a in artists:
        assert a['genre_status'] in ('matched', 'matched_reviewed', 'unmatched', 'ambiguous', 'pending')
        if a['genres']: assert a['genre_status'] in ('matched', 'matched_reviewed') and a.get('wikidata_item')
        for g in a['genres']:
            assert g['id'].startswith('http://www.wikidata.org/entity/') and g['source'] == a['wikidata_item']
    for e in edges:
        assert e['source_mbid'] in valid and e['target_mbid'] in valid and e['evidence']
        assert all(x.get('source', '').startswith('https://musicbrainz.org/') for x in e['evidence'])
    track_keys = [(t['release_mbid'], t['medium_position'], t['track_position'], t['track_mbid']) for t in tracks]
    assert len(track_keys) == len(set(track_keys))
    assert all(t['recording_mbid'] and t['source'].startswith('https://musicbrainz.org/') for t in tracks)
    for path in OUT.glob('*.json'):
        assert 'labs.api.listenbrainz.org' not in path.read_text().lower()
    print(json.dumps({'artists':len(artists), 'release_groups':len(releases), 'edges':len(edges), 'release_tracks':len(tracks),
       'genre_status':dict(collections.Counter(a['genre_status'] for a in artists)),
       'checks':'unique identifiers, endpoints, typed evidence, genre provenance and ListenBrainz URL exclusion passed'}, indent=2))
if __name__ == '__main__': main()
