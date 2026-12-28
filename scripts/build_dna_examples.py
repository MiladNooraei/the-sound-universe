#!/usr/bin/env python3
"""Create sample comparisons from generated features, using no new data."""
import json
from compare_artists import compare
from model_universe import ROOT

def main():
    path=ROOT/'data/analysis';artists=json.loads((path/'artists.json').read_text());edges=json.loads((path/'edges.json').read_text())
    by={a['name'].casefold():a['mbid'] for a in artists}
    pairs=[('Ariana Grande','Dua Lipa'),('Tame Impala','NF'),('Tyla','Faouzia')]
    rows=[compare(by[a.casefold()],by[b.casefold()],artists,edges) for a,b in pairs if a.casefold() in by and b.casefold() in by]
    (path/'dna_examples.json').write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':'))+'\n')
    print('Wrote',len(rows),'metadata comparisons')
if __name__=='__main__':main()
