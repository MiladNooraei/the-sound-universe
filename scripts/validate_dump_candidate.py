#!/usr/bin/env python3
"""Fail closed on identity, provenance, licensing and prior-evidence regressions."""
import collections
import json
from dump_extract import ROOT, RAW
P=RAW/'candidate'
def load(base,name):return json.loads((base/(name+'.json')).read_text())
def main():
    before=ROOT/'data/processed/core';old=load(before,'artists');artists=load(P,'artists');groups=load(P,'release_groups');tracks=load(P,'release_tracks');edges=load(P,'edges');relations=load(P,'relations')
    old_by={a['mbid']:a for a in old}; by={a['mbid']:a for a in artists}
    assert len(artists)==len(by)==890 and set(by)==set(old_by) and sum(a['core'] for a in artists)==137
    for mbid,a in by.items():
        assert a.get('genres')==old_by[mbid].get('genres')
        assert a.get('core')==old_by[mbid].get('core')
    assert len({g['mbid'] for g in groups})==len(groups)
    for g in groups:
        assert g['status'] in ('unverified','verified_official')
        if g['status']=='verified_official':
            assert g.get('status_evidence')
            if not g.get('retained_from_previous_snapshot'):assert any(e['status']=='Official' for e in g['editions'])
        assert g['source'].startswith('https://musicbrainz.org/') and g['artist_credit']
    edge_by_key={(e['type'],e['source_mbid'],e['target_mbid']):e for e in edges};keys=set(edge_by_key)
    assert len(keys)==len(edges)
    for e in edges:
        assert e['source_mbid'] in by and e['target_mbid'] in by and e['evidence']
        assert all(x.get('source','').startswith('https://musicbrainz.org/') for x in e['evidence'])
    for e in load(before,'edges'):
        assert (e['type'],e['source_mbid'],e['target_mbid']) in keys
        target=edge_by_key[(e['type'],e['source_mbid'],e['target_mbid'])]
        assert all(evidence in target['evidence'] for evidence in e['evidence'])
    assert len({(t['release_mbid'],t['track_mbid']) for t in tracks})==len(tracks)
    assert all(t['recording_mbid'] and t['source'].startswith('https://musicbrainz.org/') for t in tracks)
    assert all(r['artist_mbid'] in by and r.get('target_mbid') and r['source'].startswith('https://musicbrainz.org/') for r in relations)
    for path in P.glob('*.json'):
        assert 'labs.api.listenbrainz.org' not in path.read_text().lower()
    print(json.dumps({'artists':len(artists),'groups':len(groups),'tracks':len(tracks),'relations':len(relations),
       'edges':len(edges),'status':dict(collections.Counter(g['status'] for g in groups)),'result':'structural checks passed; editorial review and coverage assessment still required'},indent=2))
if __name__=='__main__':main()
