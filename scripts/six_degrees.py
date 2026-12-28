#!/usr/bin/env python3
"""Find a shortest path with evidence from the generated frozen graph."""
import argparse
import json
from model_universe import ROOT,bfs

def main():
    p=argparse.ArgumentParser();p.add_argument('start');p.add_argument('end')
    p.add_argument('--mode',choices=['recording','recording-and-membership','all'],default='all');args=p.parse_args()
    base=ROOT/'data/analysis';artists=json.loads((base/'artists.json').read_text());edges=json.loads((base/'edges.json').read_text())
    by={a['mbid']:a for a in artists}
    def resolve(query):
        if query in by:return query
        found=[a['mbid'] for a in artists if a['name'].casefold()==query.casefold()]
        if len(found)!=1:raise SystemExit('Name not unique or not found; use the artist MBID: '+query)
        return found[0]
    a,b=resolve(args.start),resolve(args.end);adj={x:{} for x in by}
    for e in edges:adj[e['a']].setdefault(e['b'],[]).append(e);adj[e['b']].setdefault(e['a'],[]).append(e)
    modes={'all':None,'recording':{'recording_co_credit'},'recording-and-membership':{'recording_co_credit','group_membership'}}
    path=bfs(adj,a,b,modes[args.mode]);print(json.dumps({'start':by[a]['name'],'end':by[b]['name'],'mode':args.mode,'path':path,
       'note':'No path means no path in this dataset and selected edge policy.'},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
