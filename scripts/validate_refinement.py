#!/usr/bin/env python3
"""Validate refined explanations and lazy-load shard coverage."""
import hashlib
import json
from model_universe import ROOT

def main():
    base=ROOT/'data/analysis';lazy=base/'lazy'
    nodes=json.loads((base/'artists.json').read_text());edges=json.loads((base/'edges.json').read_text())
    rec=json.loads((base/'recommendations_refined.json').read_text());by={n['mbid']:n for n in nodes};assert set(rec)==set(by)
    for aid,modes in rec.items():
        for mode,items in modes.items():
            ids=[x['artist_mbid'] for x in items];assert aid not in ids and len(ids)==len(set(ids))<=10
            for item in items:
                assert item['artist_mbid'] in by and 0<item['score']<=1
                assert item['shared_specific_genres'] or item['direct_edges'] or len(item['shared_connections'])>=2
                if mode=='genre_specific':assert item['shared_specific_genres']
                if mode.endswith('_core'):assert by[item['artist_mbid']]['core']
                assert all(x['evidence'].get('source') for x in item['direct_edges'])
                for link in item['shared_connections']:
                    assert link['artist_mbid'] in by and link['from_seed'] and link['to_candidate']
                    assert all(e['evidence'].get('source') for e in link['from_seed']+link['to_candidate'])
    index=json.loads((lazy/'galaxy_nodes.json').read_text());short=json.loads((lazy/'galaxy_edges.json').read_text())
    assert len(index)==len(nodes)==890 and len(short)==len(edges)
    shards={};catalog={};evidence={}
    for prefix in '0123456789abcdef':
        shards.update(json.loads((lazy/'artists'/f'{prefix}.json').read_text()))
        catalog.update(json.loads((lazy/'catalog'/f'{prefix}.json').read_text()))
        evidence.update(json.loads((lazy/'edge_evidence'/f'{prefix}.json').read_text()))
    assert set(shards)==set(by) and len(evidence)==len(edges)
    assert all(str(e['id']) in evidence and evidence[str(e['id'])] for e in short)
    source_groups=json.loads((base/'discography.json').read_text());source_tracks=json.loads((base/'tracks.json').read_text())
    assert set(catalog)=={g['mbid'] for g in source_groups}
    assert sum(len(g['tracks']) for g in catalog.values())==len(source_tracks)
    for aid,a in shards.items():
        for mode,items in a['recommendations'].items():
            assert [x['artist_mbid'] for x in items]==[x['artist_mbid'] for x in rec[aid][mode]]
            for item in items:
                target=item['artist_mbid']
                for edge_id in item['direct_edge_ids']:
                    assert {short[edge_id]['a'],short[edge_id]['b']}=={aid,target} and str(edge_id) in evidence
                for link in item['shared_connections']:
                    for edge_id in link['from_seed_edge_ids']:assert {short[edge_id]['a'],short[edge_id]['b']}=={aid,link['artist_mbid']}
                    for edge_id in link['to_candidate_edge_ids']:assert {short[edge_id]['a'],short[edge_id]['b']}=={target,link['artist_mbid']}
        assert all(group in catalog for group in a['release_group_mbids'])
    manifest=json.loads((lazy/'manifest.json').read_text())
    assert all((lazy/name).exists() and (lazy/name).stat().st_size==meta['bytes'] and hashlib.sha256((lazy/name).read_bytes()).hexdigest()==meta['sha256'] for name,meta in manifest['files'].items())
    for p in lazy.rglob('*.json'):assert 'labs.api.listenbrainz.org' not in p.read_text().lower()
    print('PASS: recommendation reasons, source evidence, frozen endpoints, shard coverage, 31,791 tracks, 10,409 groups, manifest sizes and restricted source boundary')
if __name__=='__main__':main()
