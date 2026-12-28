#!/usr/bin/env python3
"""Evaluate simple explainable similarity baselines on the frozen core graph."""
import collections
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'data/processed/core'
def jaccard(a, b):
    return len(a & b) / len(a | b) if a and b else None
def main():
    artists = json.loads((OUT / 'artists.json').read_text())
    edges = json.loads((OUT / 'edges.json').read_text())
    core = [a for a in artists if a['core']]
    neighbors = {a['mbid']: set() for a in artists}
    for e in edges:
        a, b = e['source_mbid'], e['target_mbid']
        neighbors[a].add(b); neighbors[b].add(a)
    genre = {a['mbid']: {g['id'] for g in a['genres']} for a in core}
    scores = {m: {} for m in ('genre', 'network', 'hybrid')}
    for a in core:
        aid = a['mbid']
        for b in core:
            bid = b['mbid']
            if aid == bid: continue
            g = jaccard(genre[aid], genre[bid]); n = jaccard(neighbors[aid], neighbors[bid])
            if g is not None and g > 0: scores['genre'].setdefault(aid, []).append((g, b['name']))
            if n is not None and n > 0: scores['network'].setdefault(aid, []).append((n, b['name']))
            # Hybrid comparisons need both signals: no missing-as-zero or changing weights.
            if g is not None and n is not None and g + n > 0: scores['hybrid'].setdefault(aid, []).append(((g+n)/2, b['name']))
    for method in scores:
        for aid in scores[method]: scores[method][aid].sort(key=lambda x: (-x[0], x[1]))
    comparisons = []
    for a in core:
        aid = a['mbid']
        if all(aid in scores[m] for m in scores):
            x = {name for _, name in scores['genre'][aid][:5]}; y = {name for _, name in scores['network'][aid][:5]}
            comparisons.append(len(x & y))
    sample = {}
    for name in ['Ariana Grande', 'Taylor Swift', 'Dua Lipa', 'Faouzia', 'Tyla']:
        a = next((x for x in core if x['name'] == name), None)
        if a: sample[name] = {method: [{'artist': n, 'score': round(s, 4)} for s, n in scores[method].get(a['mbid'], [])[:5]] for method in scores}
    result = {'method': {'genre':'Jaccard over Wikidata genre item IDs', 'network':'Jaccard over all typed graph neighbors; includes unverified release-group credits', 'hybrid':'equal mean where both signals exist', 'ties':'artist name'},
              'core_count':len(core), 'core_with_genre':sum(bool(genre[a['mbid']]) for a in core),
              'core_with_network':sum(bool(neighbors[a['mbid']]) for a in core),
              'artists_with_positive_candidates':{m:len(rows) for m, rows in scores.items()},
              'genre_network_top5_mean_overlap':sum(comparisons)/len(comparisons) if comparisons else None,
              'genre_network_comparison_artists':len(comparisons), 'sample':sample,
              'limitations':'Descriptive comparison only; no relevance labels, popularity, acoustic or listener data. Hybrid requires both signals; graph is incomplete and contains unverified credits.'}
    (OUT / 'similarity_evaluation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))
if __name__ == '__main__': main()
