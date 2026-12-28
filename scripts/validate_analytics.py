#!/usr/bin/env python3
"""Check frozen provenance, graph evidence, recommendations and missing-value behavior."""
import hashlib
import json
from model_universe import ROOT,bfs,weighted_jaccard
from compare_artists import compare

def main():
    p=ROOT/'data/analysis';load=lambda n:json.loads((p/(n+'.json')).read_text())
    manifest=json.loads((ROOT/'data/frozen_manifest.json').read_text())
    for name,meta in manifest['files'].items():assert hashlib.sha256((ROOT/'data/processed/core'/name).read_bytes()).hexdigest()==meta['sha256']
    artists=load('artists');edges=load('edges');recs=load('recommendations');by={a['mbid']:a for a in artists}
    assert len(artists)==len(by)==890 and sum(a['core'] for a in artists)==137
    assert all(e['a'] in by and e['b'] in by and e['evidence'] and all(x.get('source') for x in e['evidence']) for e in edges)
    for aid,methods in recs.items():
        for method,items in methods.items():
            ids=[x['artist_mbid'] for x in items]
            assert aid not in ids and len(ids)==len(set(ids)) and len(ids)<=10
            assert all(x in by for x in ids) and all(0<x['score']<=1 for x in items)
            if method=='core_hybrid':assert all(by[x]['core'] for x in ids)
            if not by[aid]['genres'] and method=='genre':assert not items
    assert weighted_jaccard(set(),{'x'},{'x':1}) is None
    adj={x:{} for x in by}
    for e in edges:adj[e['a']].setdefault(e['b'],[]).append(e);adj[e['b']].setdefault(e['a'],[]).append(e)
    isolated=next(x for x in by if not adj[x]);other=next(x for x in by if x!=isolated)
    assert bfs(adj,isolated,other) is None and bfs(adj,isolated,isolated)==[]
    missing=next(a for a in artists if not a['genres']);core=next(a for a in artists if a['core'])
    assert compare(missing['mbid'],core['mbid'],artists,edges)['genre_similarity'] is None
    assert len(load('discography'))==10409 and len(load('tracks'))==31791
    for f in p.glob('*.json'):assert 'labs.api.listenbrainz.org' not in f.read_text().lower()
    print('PASS: frozen hashes, 890 artists, evidence and endpoints, recommendation invariants, missing genres, isolated paths, null comparison, catalogue counts and source boundary')
if __name__=='__main__':main()
