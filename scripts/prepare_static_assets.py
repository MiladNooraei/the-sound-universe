#!/usr/bin/env python3
"""Produce independently loadable static shards and audit layout geometry."""
import collections
import gzip
import hashlib
import json
import math
import pathlib
import random
import shutil
import statistics
from model_universe import ROOT,verify_frozen

P=ROOT/'data/analysis';O=P/'lazy'
def read(name):return json.loads((P/(name+'.json')).read_text())
def main():
    verify_frozen()
    nodes=read('artists');edges=read('edges');genres=read('genres');groups=read('discography');tracks=read('tracks');recs=read('recommendations_refined')
    source=json.loads((ROOT/'data/processed/core/artists.json').read_text());source_by={a['mbid']:a for a in source};by={a['mbid']:a for a in nodes}
    if O.exists():shutil.rmtree(O)
    O.mkdir(parents=True)
    def write(name,value):
        path=O/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value,ensure_ascii=False,separators=(',',':'))+'\n')
    node_index=[{k:a[k] for k in ('mbid','name','core','community','component','position_3d','degree')} for a in nodes]
    short_edges=[];edge_details=collections.defaultdict(dict);edge_lookup={}
    for i,e in enumerate(edges):
        edge_lookup[(tuple(sorted((e['a'],e['b']))),e['type'])]=i
        short_edges.append({'id':i,'a':e['a'],'b':e['b'],'type':e['type'],'strength':e['strength'],'evidence_count':e['evidence_count']})
        edge_details[format(i%16,'x')][str(i)]=e['evidence']
    write('galaxy_nodes.json',node_index);write('galaxy_edges.json',short_edges);write('genres.json',genres)
    artist_groups=collections.defaultdict(list)
    for group in groups:
        for artist in set(group['artists']) & set(by):artist_groups[artist].append(group['mbid'])
    artists_shards=collections.defaultdict(dict)
    for a in nodes:
        aid=a['mbid'];orig=source_by[aid]
        compact_recs={}
        for mode,rows in recs[aid].items():
            compact_recs[mode]=[]
            for item in rows:
                target=item['artist_mbid'];row={k:v for k,v in item.items() if k not in ('direct_edges','shared_connections')}
                row['direct_edge_ids']=[edge_lookup[(tuple(sorted((aid,target))),e['type'])] for e in item['direct_edges']]
                row['shared_connections']=[{'artist_mbid':s['artist_mbid'],
                    'from_seed_edge_ids':[edge_lookup[(tuple(sorted((aid,s['artist_mbid']))),e['type'])] for e in s['from_seed']],
                    'to_candidate_edge_ids':[edge_lookup[(tuple(sorted((target,s['artist_mbid']))),e['type'])] for e in s['to_candidate']]}
                    for s in item['shared_connections']]
                compact_recs[mode].append(row)
        artists_shards[aid[0]][aid]={'features':a,'profile':{'type':orig.get('type'),'country':orig.get('country'),
            'disambiguation':orig.get('disambiguation'),'life_span':orig.get('life-span'),'dump_profile':orig.get('dump_artist_profile')},
            'release_group_mbids':sorted(artist_groups[aid]),'recommendations':compact_recs,
            'recommendation_status':{mode:('available' if rows else 'insufficient_specific_genre_or_connections') for mode,rows in recs[aid].items()}}
    group_shards=collections.defaultdict(dict)
    for group in groups:group_shards[group['mbid'][0]][group['mbid']]={'group':group,'tracks':[]}
    orphans=[]
    for track in tracks:
        gid=track.get('release_group_mbid')
        if gid and gid in group_shards[gid[0]]:group_shards[gid[0]][gid]['tracks'].append(track)
        else:orphans.append(track)
    for prefix in '0123456789abcdef':
        write('artists/'+prefix+'.json',artists_shards[prefix]);write('catalog/'+prefix+'.json',group_shards[prefix]);write('edge_evidence/'+prefix+'.json',edge_details[prefix])
    if orphans:write('unassigned_tracks.json',orphans)
    # A distance sanity check is not a perceptual/user-experience evaluation.
    def distance(a,b):return math.sqrt(sum((a['position_3d'][i]-b['position_3d'][i])**2 for i in range(3)))
    edge_d=[distance(by[e['a']],by[e['b']]) for e in edges]
    edge_pairs={tuple(sorted((e['a'],e['b']))) for e in edges};rng=random.Random(42);random_d=[]
    for _ in range(5000):
        a,b=rng.sample(nodes,2)
        if tuple(sorted((a['mbid'],b['mbid']))) not in edge_pairs:random_d.append(distance(a,b))
    overlaps=0;nearest=float('inf')
    for i,a in enumerate(nodes):
        for b in nodes[i+1:]:
            d=distance(a,b);nearest=min(nearest,d);overlaps+=d<.1
    layout={'edge_median_distance':statistics.median(edge_d),'sampled_nonedge_median_distance':statistics.median(random_d),
        'nonedge_sample_count':len(random_d),'pairs_closer_than_0_1':overlaps,'minimum_pair_distance':nearest,
        'note':'Euclidean coordinate checks only; not a visual, perceptual, or accessibility test.'}
    write('layout_quality.json',layout)
    files=[p for p in O.rglob('*.json')]
    manifest={'version':'1','source_freeze':json.loads((ROOT/'data/frozen_manifest.json').read_text()),'initial':['galaxy_nodes.json','galaxy_edges.json','genres.json'],
      'artist_shard':'artists/{first_mbid_hex}.json','catalog_shard':'catalog/{first_release_group_mbid_hex}.json',
      'edge_evidence_shard':'edge_evidence/{edge_id_mod_16_hex}.json','unassigned_track_count':len(orphans),
      'files':{str(p.relative_to(O)):{'bytes':p.stat().st_size,'gzip_bytes_estimate':len(gzip.compress(p.read_bytes(),mtime=0)),
               'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(files)}}
    write('manifest.json',manifest)
    initial=sum((O/x).stat().st_size for x in manifest['initial'])
    print(json.dumps({'initial_uncompressed_bytes':initial,'all_shards_bytes':sum(f.stat().st_size for f in files),
       'all_shards_gzip_estimate':sum(len(gzip.compress(f.read_bytes(),mtime=0)) for f in files),'unassigned_tracks':len(orphans),'layout':layout},indent=2))
if __name__=='__main__':main()
