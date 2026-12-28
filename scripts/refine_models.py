#!/usr/bin/env python3
"""Evaluate cautious genre and graph refinements against frozen baselines."""
import collections
import json
import math
import pathlib
import random
from model_universe import ROOT,weighted_jaccard,verify_frozen

P=ROOT/'data/analysis';EXAMPLES=['Ariana Grande','Taylor Swift','Billie Eilish','NF','The Weeknd','Tame Impala','Alesso','Faouzia','Slayyyter','ADÉLA']
def read(n):return json.loads((P/(n+'.json')).read_text())
def main():
    verify_frozen()
    artists=read('artists');edges=read('edges');genres=read('genres')['values'];old=read('recommendations')
    by={a['mbid']:a for a in artists};sets={a['mbid']:set(a['genres']) for a in artists};weights={g['id']:g['idf'] for g in genres}
    frequency={g['id']:g['document_frequency'] for g in genres};broad={g for g,c in frequency.items() if c/len(artists)>=.15}
    adj={n:{} for n in by}
    for e in edges:adj[e['a']].setdefault(e['b'],[]).append(e);adj[e['b']].setdefault(e['a'],[]).append(e)
    degree={n:len(adj[n]) for n in by};core={a['mbid'] for a in artists if a['core']}
    def genre_score(a,b,override=None):
        x=sets[a] if override is None else override;y=sets[b]
        if not x or not y:return None
        shared=(x&y)-broad
        if not shared:return 0.0
        adjusted={g:weights[g]*(.2 if g in broad else 1) for g in x|y}
        value=sum(adjusted[g] for g in shared)/sum(adjusted.values())
        return value*min(1,math.sqrt(min(len(x),2)*min(len(y),2))/2)
    def net_score(a,b,network=adj):
        na=set(network[a]);nb=set(network[b])
        if not na or not nb:return None
        shared=na&nb;direct=b in network[a]
        if not direct and len(shared)<2:return 0.0
        union=na|nb; den=sum(1/math.log2(2+len(network[x])) for x in union)
        overlap=sum(1/math.log2(2+len(network[x])) for x in shared)/den if den else 0
        return (.6*int(direct)+.4*overlap)/math.sqrt(1+.05*len(network[b]))
    def baseline_net(a,b,network):
        na=set(network[a]);nb=set(network[b])
        if not na or not nb:return None
        union=na|nb;den=sum(1/math.log2(2+len(network[x])) for x in union)
        return .8*sum(1/math.log2(2+len(network[x])) for x in na&nb)/den+(.2 if b in network[a] else 0) if den else None
    def ranked(a,method,network=adj,override=None,core_only=False):
        rows=[]
        for b in by:
            if b==a or (core_only and b not in core):continue
            raw=weighted_jaccard(sets[a] if override is None else override,sets[b],weights)
            g=genre_score(a,b,override);n=net_score(a,b,network);baseline=baseline_net(a,b,network)
            if method=='baseline_genre':score=raw
            elif method=='baseline_network':score=baseline
            elif method=='baseline_hybrid':
                parts=[v for v in (raw,baseline) if v is not None];score=sum(parts)/len(parts) if parts else None
            elif method=='genre_specific':score=g
            elif method=='network_normalized':score=n
            else:
                parts=[v for v in (g,n) if v is not None and v>0]
                score=(.55*g+.45*n) if g is not None and n is not None and g>0 and n>0 else (.8*parts[0] if parts else None)
            if score is not None and score>0:rows.append((score,b,g,n))
        rows.sort(key=lambda x:(-x[0],by[x[1]]['name'].casefold(),x[1]));return rows
    def select(rows,diversify=True):
        pool=rows[:80];chosen=[]
        while pool and len(chosen)<10:
            if diversify:
                ix=max(range(len(pool)),key=lambda i:(pool[i][0]-.08*max((weighted_jaccard(sets[pool[i][1]],sets[c[1]],weights) or 0 for c in chosen),default=0),-i))
            else:ix=0
            chosen.append(pool.pop(ix))
        return chosen
    result={};modes=('genre_specific','network_normalized','hybrid_refined','hybrid_refined_core')
    for a in sorted(by):
        result[a]={}
        for mode in modes:
            ranked_rows=ranked(a,mode,core_only=mode.endswith('_core'))
            chosen=select(ranked_rows)
            result[a][mode]=[{'artist_mbid':b,'score':round(s,6),'genre_score':round(g,6) if g is not None else None,
                'network_score':round(n,6) if n is not None else None,'shared_specific_genres':sorted((sets[a]&sets[b])-broad),
                'shared_broad_genres':sorted((sets[a]&sets[b])&broad),
                'direct_edges':[{'type':e['type'],'evidence':e['evidence'][0]} for e in adj[a].get(b,[])],
                'shared_neighbors':sorted(set(adj[a])&set(adj[b]),key=lambda q:(degree[q],q))[:3],
                'shared_connections':[{'artist_mbid':q,
                    'from_seed':[{'type':e['type'],'evidence':e['evidence'][0]} for e in adj[a][q]],
                    'to_candidate':[{'type':e['type'],'evidence':e['evidence'][0]} for e in adj[b][q]]}
                    for q in sorted(set(adj[a])&set(adj[b]),key=lambda q:(degree[q],q))[:3]],
                'confidence':'limited' if min(len(sets[a]),len(sets[b]))<2 else 'metadata_only'} for s,b,g,n in chosen]
    byname={a['name'].casefold():a['mbid'] for a in artists};review={}
    for name in EXAMPLES:
        a=byname.get(name.casefold())
        if a:review[name]={'genre_labels':[next(g['label'] for g in genres if g['id']==i) for i in sorted(sets[a])],
           'baseline_hybrid':[by[x['artist_mbid']]['name'] for x in old[a]['hybrid'][:5]],
           'refined_hybrid':[by[x['artist_mbid']]['name'] for x in result[a]['hybrid_refined'][:5]],
           'refined_genre':[by[x['artist_mbid']]['name'] for x in result[a]['genre_specific'][:5]],
           'refined_network':[by[x['artist_mbid']]['name'] for x in result[a]['network_normalized'][:5]],
           'refined_core':[by[x['artist_mbid']]['name'] for x in result[a]['hybrid_refined_core'][:5]]}
    pairs=sorted({tuple(sorted((e['a'],e['b']))) for e in edges if e['type']=='recording_co_credit' and e['a'] in core and e['b'] in core and degree[e['a']]>1 and degree[e['b']]>1})
    held=random.Random(42).sample(pairs,min(30,len(pairs)));link_methods=['baseline_genre','genre_specific','baseline_network','network_normalized','baseline_hybrid','hybrid_refined'];link={m:[] for m in link_methods}
    for a,b in held:
        local=dict(adj);local[a]=dict(adj[a]);local[b]=dict(adj[b]);local[a].pop(b,None);local[b].pop(a,None)
        for m in link:link[m].append(int(b in {x[1] for x in ranked(a,m,local)[:10]}))
    # Predict one withheld non-broad genre from neighbor labels, never from the seed's withheld tag.
    genre_trials=[]
    for a in sorted(core):
        eligible=sorted(g for g in sets[a]-broad if frequency[g]>=2)
        if len(sets[a])>=2 and eligible:
            target=eligible[int(a.replace('-','')[:8],16)%len(eligible)];genre_trials.append((a,target))
    genre_trials=random.Random(42).sample(genre_trials,min(50,len(genre_trials)));genre_test={m:[] for m in ('baseline_genre','genre_specific')}
    for a,target in genre_trials:
        remaining=sets[a]-{target}
        for m in genre_test:
            top=ranked(a,m,override=remaining)[:10];genre_test[m].append(int(any(target in sets[x[1]] for x in top)))
    summary={'broad_threshold':'genre frequency >= 15% of frozen artists','broad_genres':[{'id':g['id'],'label':g['label'],'count':g['document_frequency']} for g in genres if g['id'] in broad],
       'examples':review,'genre_label_holdout_trials':len(genre_trials),'genre_label_holdout_hit_at_10':{m:sum(v)/len(v) if v else None for m,v in genre_test.items()},
       'recording_pair_holdout_trials':len(held),'recording_pair_holdout_hit_at_10':{m:sum(v)/len(v) if v else None for m,v in link.items()}}
    for mode in modes:
        lists=[result[a][mode] for a in sorted(core)];present=[x for x in lists if x];flat=[v for x in present for v in x]
        summary[mode]={'core_seeds_with_results':len(present),'mean_result_degree':sum(degree[x['artist_mbid']] for x in flat)/len(flat) if flat else None,
           'mean_genre_ids_in_top10':sum(len(set().union(*(sets[x['artist_mbid']] for x in rows))) for rows in present)/len(present) if present else None}
    # Diversity comparison with identical raw refined scores and candidate pool.
    for variant in (False,True):
        all_rows=[select(ranked(a,'hybrid_refined'),variant) for a in sorted(core)]
        valid=[r for r in all_rows if r]
        summary['diversified' if variant else 'undiversified']={'coverage':len(valid),'mean_genre_ids_in_top10':sum(len(set().union(*(sets[x[1]] for x in r))) for r in valid)/len(valid) if valid else None}
    (P/'recommendations_refined.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n')
    (P/'refinement_evaluation.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
