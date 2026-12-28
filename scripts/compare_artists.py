#!/usr/bin/env python3
"""Compare two artists' available metadata; no sound or listening inference."""
import argparse
import collections
import json
import math
from model_universe import ROOT,weighted_jaccard

def cosine(a,b):
    if sum(a.values())<3 or sum(b.values())<3:return None
    keys=set(a)|set(b);den=math.sqrt(sum(a.get(k,0)**2 for k in keys)*sum(b.get(k,0)**2 for k in keys))
    return sum(a.get(k,0)*b.get(k,0) for k in keys)/den if den else None
def compare(left,right,artists,edges):
    by={a['mbid']:a for a in artists};a,b=by[left],by[right]
    frequency=collections.Counter(g for x in artists for g in set(x['genres']))
    idf={g:1+math.log((1+len(artists))/(1+c)) for g,c in frequency.items()}
    genre=weighted_jaccard(set(a['genres']),set(b['genres']),idf)
    adj={n:{} for n in by}
    for e in edges:adj[e['a']].setdefault(e['b'],[]).append(e);adj[e['b']].setdefault(e['a'],[]).append(e)
    na,nb=set(adj[left]),set(adj[right]);shared=na&nb
    den=sum(1/math.log2(2+len(adj[x])) for x in na|nb)
    net=(.8*sum(1/math.log2(2+len(adj[x])) for x in shared)/den+(.2 if right in adj[left] else 0)) if na and nb and den else None
    return {'artists':[{'mbid':x['mbid'],'name':x['name']} for x in (a,b)],
       'genre_similarity':round(genre,5) if genre is not None else None,'shared_genres':sorted(set(a['genres'])&set(b['genres'])),
       'release_type_cosine':cosine(a['official_release_counts'],b['official_release_counts']),
       'release_decade_cosine':cosine(a['release_decades'],b['release_decades']),
       'network_similarity':round(net,5) if net is not None else None,'shared_neighbors':[{'mbid':n,'name':by[n]['name']} for n in sorted(shared,key=lambda n:(len(adj[n]),n))[:10]],
       'direct_edge_types':sorted({e['type'] for e in adj[left].get(right,[])}),
       'release_evidence_counts':[sum(a['official_release_counts'].values()),sum(b['official_release_counts'].values())],
       'note':'Metadata and documented connections only; null means insufficient data. Release comparison requires at least three dated or typed groups per artist.'}
def main():
    p=argparse.ArgumentParser();p.add_argument('first');p.add_argument('second');args=p.parse_args()
    base=ROOT/'data/analysis';artists=json.loads((base/'artists.json').read_text());edges=json.loads((base/'edges.json').read_text())
    def resolve(q):
        match=[a['mbid'] for a in artists if a['mbid']==q or a['name'].casefold()==q.casefold()]
        if len(match)!=1:raise SystemExit('Artist is missing or ambiguous; use an MBID: '+q)
        return match[0]
    print(json.dumps(compare(resolve(args.first),resolve(args.second),artists,edges),ensure_ascii=False,indent=2))
if __name__=='__main__':main()
