#!/usr/bin/env python3
"""Build deterministic, explainable static analytics from the frozen local snapshot."""
import collections
import hashlib
import json
import math
import pathlib
import random
import unicodedata

ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE=ROOT/'data/processed/core'; OUT=ROOT/'data/analysis'
SEED=42

def read(name):return json.loads((BASE/(name+'.json')).read_text())
def dump(name,value):(OUT/(name+'.json')).write_text(json.dumps(value,ensure_ascii=False,separators=(',',':'))+'\n')
def stable_fraction(s):return int(hashlib.sha256(s.encode()).hexdigest()[:12],16)/float(16**12)
def verify_frozen():
    manifest=json.loads((ROOT/'data/frozen_manifest.json').read_text())
    for name,meta in manifest['files'].items():
        if hashlib.sha256((BASE/name).read_bytes()).hexdigest()!=meta['sha256']:raise RuntimeError('Frozen input changed: '+name)
    return manifest
def bfs(adjacency,start,end,types=None):
    if start not in adjacency or end not in adjacency:return None
    todo=collections.deque([start]); parent={start:None}
    while todo:
        node=todo.popleft()
        if node==end:break
        for nxt in sorted(adjacency[node]):
            if nxt not in parent and (types is None or any(e['type'] in types for e in adjacency[node][nxt])):
                parent[nxt]=node;todo.append(nxt)
    if end not in parent:return None
    path=[];node=end
    while parent[node] is not None:
        prior=parent[node];edges=[e for e in adjacency[prior][node] if types is None or e['type'] in types]
        chosen=sorted(edges,key=lambda e:(-e['strength'],e['type']))[0]
        path.append({'from':prior,'to':node,'type':chosen['type'],'evidence':chosen['evidence'][0]});node=prior
    return list(reversed(path))

def components(adj):
    pending=set(adj);groups=[]
    while pending:
        first=min(pending);seen={first};todo=[first]
        for node in todo:
            for nxt in adj[node].keys()-seen:seen.add(nxt);todo.append(nxt)
        pending-=seen;groups.append(seen)
    return sorted(groups,key=lambda x:(-len(x),min(x)))

def communities(adj,seed):
    # Local modularity improvement; unlike plain label propagation, penalizes oversized clusters.
    labels={v:v for v in adj};rng=random.Random(seed);order=sorted(adj)
    degree={v:sum(sum(e['strength'] for e in edges) for edges in adj[v].values()) for v in adj}
    total=dict(degree);twom=sum(degree.values())
    for _ in range(30):
        changed=0;rng.shuffle(order)
        for node in order:
            k=degree[node]
            if not k:continue
            old=labels[node];total[old]-=k;counts=collections.defaultdict(float)
            for nbr,edges in adj[node].items():counts[labels[nbr]]+=sum(e['strength'] for e in edges)
            choices=set(counts)|{old};values={c:counts[c]-k*total.get(c,0)/twom for c in choices}
            maximum=max(values.values());pick=old if abs(values[old]-maximum)<1e-12 else min(c for c in choices if abs(values[c]-maximum)<1e-12)
            labels[node]=pick;total[pick]=total.get(pick,0)+k
            if pick!=old:changed+=1
        if not changed:break
    sizes=collections.Counter(labels.values());rank={label:i for i,(label,_) in enumerate(sorted(sizes.items(),key=lambda x:(-x[1],x[0])))}
    return {n:rank[x] for n,x in labels.items()},sizes

def centrality(adj):
    # Approximate unweighted betweenness with a fixed, uniformly sampled set of sources.
    nodes=sorted(adj);rng=random.Random(SEED);samples=rng.sample(nodes,min(48,len(nodes)));score=dict.fromkeys(nodes,0.0)
    for source in samples:
        stack=[];pred={n:[] for n in nodes};sigma=dict.fromkeys(nodes,0.0);sigma[source]=1.0;dist={source:0};q=collections.deque([source])
        while q:
            v=q.popleft();stack.append(v)
            for w in adj[v]:
                if w not in dist:dist[w]=dist[v]+1;q.append(w)
                if dist[w]==dist[v]+1:sigma[w]+=sigma[v];pred[w].append(v)
        delta=dict.fromkeys(nodes,0.0)
        while stack:
            w=stack.pop()
            for v in pred[w]:delta[v]+=(sigma[v]/sigma[w])*(1+delta[w])
            if w!=source:score[w]+=delta[w]
    scale=len(nodes)/len(samples)/((len(nodes)-1)*(len(nodes)-2)) if len(nodes)>2 else 0
    return {n:round(v*scale,7) for n,v in score.items()},len(samples)

def weighted_jaccard(a,b,weights):
    if not a or not b:return None
    union=a|b;den=sum(weights[g] for g in union)
    return sum(weights[g] for g in a&b)/den if den else None

def separate_positions(pos,iterations=30,minimum=.22):
    """Reduce coordinate collisions without implying that distance measures similarity."""
    ids=sorted(pos)
    for _ in range(iterations):
        grid=collections.defaultdict(list)
        for aid in ids:grid[tuple(math.floor(v/minimum) for v in pos[aid])].append(aid)
        delta={aid:[0.0,0.0,0.0] for aid in ids};overlaps=0
        for aid in ids:
            cell=tuple(math.floor(v/minimum) for v in pos[aid])
            for dx in (-1,0,1):
                for dy in (-1,0,1):
                    for dz in (-1,0,1):
                        for b in grid.get((cell[0]+dx,cell[1]+dy,cell[2]+dz),[]):
                            if b<=aid:continue
                            diff=[pos[aid][k]-pos[b][k] for k in range(3)];distance=math.sqrt(sum(v*v for v in diff))
                            if distance>=minimum:continue
                            if distance<1e-12:
                                diff=[stable_fraction(aid+b+str(k))-.5 for k in range(3)];distance=math.sqrt(sum(v*v for v in diff)) or 1
                            shift=.45*(minimum-distance)/distance;overlaps+=1
                            for k in range(3):delta[aid][k]+=diff[k]*shift;delta[b][k]-=diff[k]*shift
        if not overlaps:break
        for aid in ids:
            length=math.sqrt(sum(v*v for v in delta[aid]));scale=min(1,.12/length) if length else 1
            for k in range(3):pos[aid][k]+=delta[aid][k]*scale
    return pos

def main():
    verify_frozen()
    artists=read('artists');edges=read('edges');releases=read('release_groups');tracks=read('release_tracks');by={a['mbid']:a for a in artists}
    if len(by)!=890 or sum(a['core'] for a in artists)!=137:raise RuntimeError('Frozen artist boundary violated')
    OUT.mkdir(parents=True,exist_ok=True)
    genre_sets={};genre_labels={};docfreq=collections.Counter()
    for a in artists:
        genres=set()
        for g in a.get('genres',[]):
            gid=g['id'];label=g.get('normalized_label')
            if label:label=' '.join(unicodedata.normalize('NFKC',label).casefold().split())
            genre_labels.setdefault(gid,{'id':gid,'label':label,'original_label':g.get('original_label')})
            genres.add(gid)
        genre_sets[a['mbid']]=genres;docfreq.update(genres)
    idf={g:1+math.log((1+len(artists))/(1+c)) for g,c in docfreq.items()}
    adj={n:{} for n in by};eligible=[];excluded_edges=0
    base={'recording_co_credit':3.0,'release_group_co_credit':1.5,'group_membership':1.0}
    for edge in edges:
        kind=edge['type'];evidence=edge['evidence']
        if kind not in base:continue
        if kind=='release_group_co_credit':evidence=[x for x in evidence if x.get('release_status')=='verified_official']
        if not evidence:excluded_edges+=1;continue
        unique={x.get('recording_mbid') or x.get('release_group_mbid') or x.get('relationship_id') or x.get('source') for x in evidence}
        unique.discard(None);weight=base[kind]*(1+min(math.log1p(max(0,len(unique)-1)),1.5)*0.2)
        if kind=='group_membership':unique={'membership'};weight=base[kind]
        compact=[]
        for e in evidence:
            source=e.get('source')
            if not source:continue
            item={k:e[k] for k in ('source','title','recording_mbid','release_group_mbid','release_mbid','relationship_type','begin','end','release_status') if e.get(k) is not None}
            if item not in compact:compact.append(item)
            if len(compact)==3:break
        if not compact:continue
        x={'a':edge['source_mbid'],'b':edge['target_mbid'],'type':kind,'strength':round(weight,4),'evidence_count':len(unique),'evidence':compact}
        eligible.append(x);adj[x['a']].setdefault(x['b'],[]).append(x);adj[x['b']].setdefault(x['a'],[]).append(x)
    degrees={a:len(adj[a]) for a in adj};weighted={a:sum(e['strength'] for v in adj[a].values() for e in v) for a in adj}
    comm,sizes=communities(adj,SEED);alternate,_=communities(adj,SEED+1)
    # Pair agreement based on actual edges, robust to arbitrary community label numbers.
    same=lambda labels,e:labels[e['a']]==labels[e['b']]
    stability=sum(same(comm,e)==same(alternate,e) for e in eligible)/len(eligible) if eligible else None
    bet,sampled=centrality(adj); comps=components(adj)
    component_id={node:i for i,group in enumerate(comps) for node in group}
    total_weight=sum(e['strength'] for e in eligible)
    within_weight=sum(e['strength'] for e in eligible if comm[e['a']]==comm[e['b']])
    community_degrees=collections.defaultdict(float)
    for aid,w in weighted.items():community_degrees[comm[aid]]+=w
    modularity=(within_weight/total_weight-sum((v/(2*total_weight))**2 for v in community_degrees.values())) if total_weight else None
    # Fixed centres on a sphere; deterministic artist jitter and neighbor attraction preserve group separation.
    ncom=len(sizes);centres={}
    for c in range(ncom):
        z=1-2*(c+.5)/ncom;phi=c*math.pi*(3-math.sqrt(5));r=math.sqrt(max(0,1-z*z));centres[c]=(8*r*math.cos(phi),8*r*math.sin(phi),8*z)
    pos={}
    for aid in sorted(by):
        centre=centres[comm[aid]];pos[aid]=[centre[i]+2*(stable_fraction(aid+str(i))-.5) for i in range(3)]
    for _ in range(45):
        updated={}
        for aid in sorted(by):
            centre=centres[comm[aid]];neighbors=adj[aid];total=sum(sum(e['strength'] for e in es) for es in neighbors.values())
            if not total:updated[aid]=pos[aid];continue
            mean=[sum(pos[n][k]*sum(e['strength'] for e in es) for n,es in neighbors.items())/total for k in range(3)]
            updated[aid]=[.86*pos[aid][k]+.09*mean[k]+.05*centre[k] for k in range(3)]
        pos=updated
    pos=separate_positions(pos)
    # Only positive official releases inform release-pattern comparisons.
    release_counts={n:collections.Counter() for n in by};decades={n:collections.Counter() for n in by}
    for group in releases:
        if group.get('status')!='verified_official':continue
        year=(group.get('first_release_date') or '')[:4];decade=(int(year)//10)*10 if year.isdigit() else None
        for aid in {x['mbid'] for x in group.get('artist_credit',[]) if x.get('mbid') in by}:
            release_counts[aid][group['primary_type']]+=1
            if decade is not None:decades[aid][str(decade)]+=1
    # Unweighted graph neighborhoods use hub-discounted shared neighbors and an explicit direct-credit component.
    def graph_score(a,b,network=adj):
        na=set(network[a]);nb=set(network[b])
        if not na or not nb:return None
        shared=na&nb;den=sum(1/math.log2(2+len(network[x])) for x in na|nb)
        local=sum(1/math.log2(2+len(network[x])) for x in shared)/den if den else 0
        return min(1.0,.8*local+(.2 if b in network[a] else 0.0))
    def rankings(a,method,network=adj,core_only=False):
        result=[]
        for b in by:
            if b==a:continue
            if core_only and not by[b]['core']:continue
            g=weighted_jaccard(genre_sets[a],genre_sets[b],idf);n=graph_score(a,b,network)
            if method=='genre':score=g
            elif method=='network':score=n
            else:
                available=[x for x in (g,n) if x is not None];score=sum(available)/len(available) if available else None
            if score is not None and score>0:result.append((score,b,g,n))
        result.sort(key=lambda x:(-x[0],by[x[1]]['name'].casefold(),x[1]));return result
    recommendations={};methods=('genre','network','hybrid')
    for a in sorted(by):
        recommendations[a]={}
        for method in (*methods,'core_hybrid'):
            candidates=rankings(a,'hybrid' if method=='core_hybrid' else method,core_only=(method=='core_hybrid'));chosen=[]
            # Greedy diversification penalizes genre similarity to previously selected candidates.
            while candidates and len(chosen)<10:
                best=max(range(min(80,len(candidates))),key=lambda i:(candidates[i][0]-.15*max((weighted_jaccard(genre_sets[candidates[i][1]],genre_sets[x[1]],idf) or 0 for x in chosen),default=0),-i))
                chosen.append(candidates.pop(best))
            recommendations[a][method]=[{'artist_mbid':b,'score':round(s,5),'genre_score':round(g,5) if g is not None else None,
              'network_score':round(n,5) if n is not None else None,'shared_genres':sorted(genre_sets[a]&genre_sets[b]),
              'shared_neighbors':sorted(set(adj[a])&set(adj[b]),key=lambda x:(degrees[x],x))[:3],
              'direct_edge_types':sorted({e['type'] for e in adj[a].get(b,[])})} for s,b,g,n in chosen]
    nodes=[]
    for a in artists:
        aid=a['mbid'];nodes.append({'mbid':aid,'name':a['name'],'core':a['core'],'genres':sorted(genre_sets[aid]),
           'degree':degrees[aid],'weighted_degree':round(weighted[aid],3),'betweenness_estimate':bet[aid],'component':component_id[aid],'community':comm[aid],
           'position_3d':[round(x,4) for x in pos[aid]],'official_release_counts':dict(release_counts[aid]),'release_decades':dict(decades[aid]),
           'release_pattern_status':'available' if release_counts[aid] else 'unknown'})
    core=[a for a in artists if a['core']];examples=['Ariana Grande','Taylor Swift','NF','Tame Impala','Calvin Harris','Faouzia','Tyla','One Direction']
    name_to_id={a['name'].casefold():a['mbid'] for a in artists};example_results={}
    for name in examples:
        aid=name_to_id.get(name.casefold())
        if aid:example_results[name]={m:[by[r['artist_mbid']]['name'] for r in recommendations[aid][m][:5]] for m in (*methods,'core_hybrid')}
    pairs=[('Ariana Grande','Lady Gaga'),('Dua Lipa','Calvin Harris'),('Harry Styles','One Direction'),('NF','Taylor Swift')]
    paths=[]
    for x,y in pairs:
        if x.casefold() in name_to_id and y.casefold() in name_to_id:
            a=name_to_id[x.casefold()];b=name_to_id[y.casefold()];paths.append({'from':x,'to':y,'hops':bfs(adj,a,b),'mode':'all_evidence_types'})
    rng=random.Random(SEED);removed={(e['a'],e['b'],e['type']) for e in eligible if rng.random()<.2};perturbed={a:{} for a in by}
    for e in eligible:
        if (e['a'],e['b'],e['type']) in removed:continue
        perturbed[e['a']].setdefault(e['b'],[]).append(e);perturbed[e['b']].setdefault(e['a'],[]).append(e)
    robustness=[]
    for name in examples:
        aid=name_to_id.get(name.casefold())
        if not aid:continue
        before={x[1] for x in rankings(aid,'network')[:5]};after={x[1] for x in rankings(aid,'network',perturbed)[:5]}
        if before and after:robustness.append(len(before&after)/5)
    core_ids={a['mbid'] for a in core}
    pairs_core=sorted({tuple(sorted((e['a'],e['b']))) for e in eligible if e['type']=='recording_co_credit' and e['a'] in core_ids and e['b'] in core_ids and degrees[e['a']]>1 and degrees[e['b']]>1})
    held=random.Random(SEED).sample(pairs_core,min(30,len(pairs_core)));holdout={m:[] for m in methods}
    for a,b in held:
        # Remove every relationship type for the evaluated pair to avoid direct-edge leakage.
        local=dict(adj);local[a]=dict(adj[a]);local[b]=dict(adj[b]);local[a].pop(b,None);local[b].pop(a,None)
        for method in methods:
            rank=rankings(a,method,local);top={x[1] for x in rank[:10]};holdout[method].append(int(b in top))
    summary={'artists':len(artists),'core':len(core),'genre_coverage':sum(bool(x) for x in genre_sets.values()),
       'genre_core_coverage':sum(bool(genre_sets[a['mbid']]) for a in core),'genre_count':len(genre_labels),
       'eligible_edges':len(eligible),'excluded_unverified_edges':excluded_edges,'edge_types':dict(collections.Counter(e['type'] for e in eligible)),
       'components':len(comps),'largest_component':len(comps[0]),'isolates':sum(degrees[x]==0 for x in by),
       'communities':len(sizes),'community_largest':max(sizes.values()),'weighted_modularity':modularity,'edge_community_agreement_two_seeds':stability,
       'betweenness_sources':sampled,'representative_recommendations':example_results,'example_paths':paths,
       'network_top5_overlap_after_20_percent_edge_dropout_mean':sum(robustness)/len(robustness) if robustness else None,'dropout_artists_evaluated':len(robustness)}
    summary['held_out_core_recording_pairs']=len(held)
    summary['held_out_recall_at_10']={m:sum(v)/len(v) if v else None for m,v in holdout.items()}
    summary['mean_all_artist_degree']=sum(degrees.values())/len(degrees)
    for method in (*methods,'core_hybrid'):
        lists=[recommendations[a['mbid']][method] for a in core]; nonempty=[x for x in lists if x]
        flat=[r for group in nonempty for r in group]
        summary[method+'_coverage_core']=len(nonempty)
        summary[method+'_mean_recommended_degree']=sum(degrees[r['artist_mbid']] for r in flat)/len(flat) if flat else None
        summary[method+'_mean_distinct_genres_top10']=sum(len(set().union(*(genre_sets[r['artist_mbid']] for r in group))) for group in nonempty)/len(nonempty) if nonempty else None
    for gid,item in genre_labels.items():item['document_frequency']=docfreq[gid];item['idf']=round(idf[gid],7)
    dump('genres',{'source':'Wikidata P136; CC0','values':sorted(genre_labels.values(),key=lambda x:x['id'])})
    dump('artists',nodes);dump('edges',eligible);dump('recommendations',recommendations);dump('evaluation',summary)
    edition_groups={e['mbid']:g['mbid'] for g in releases for e in g.get('editions',[]) if e.get('mbid')}
    compact_groups=[{'mbid':g['mbid'],'title':g['title'],'type':g['primary_type'],'earliest_known_date':g.get('first_release_date'),
       'status':g['status'],'source':g['source'],'artists':[c['mbid'] for c in g['artist_credit']]} for g in releases]
    compact_tracks=[{'track_mbid':t['track_mbid'],'title':t['track_title'],'recording_mbid':t['recording_mbid'],
       'release_mbid':t['release_mbid'],'release_group_mbid':edition_groups.get(t['release_mbid']),
       'position':t['track_position'],'medium_position':t['medium_position'],'length_ms':t.get('length_ms'),
       'recording_artists':[c['mbid'] for c in t['recording_artist_credit']] if t.get('recording_artist_credit') is not None else None,
       'source':t['source']} for t in tracks]
    dump('discography',compact_groups);dump('tracks',compact_tracks)
    print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
