#!/usr/bin/env python3
"""Review flagged exact-MBID Wikidata matches using English and multilingual labels."""
import datetime
import json
import unicodedata
from acquire import ROOT, CACHE, Client, url

def key(value):
    return ''.join(c for c in unicodedata.normalize('NFKD', value).casefold() if c.isalnum() and not unicodedata.combining(c))

def main():
    artists = json.loads((ROOT / 'data/processed/core/artists.json').read_text())
    flagged = [a for a in artists if a.get('wikidata_identity_check') in ('review_name_difference','label_or_alias_unavailable')]
    ids = [a['wikidata_item'].rsplit('/', 1)[-1] for a in flagged]
    client = Client('https://github.com/MiladNooraei/the-sound-universe', max_attempts=2, timeout=15)
    request = url('https://www.wikidata.org/w/api.php', action='wbgetentities', ids='|'.join(ids), props='labels|aliases', languages='en|mul', format='json')
    result = client.get(request)
    if not result:
        print(json.dumps({'failed': client.failures}, indent=2)); return
    rows = []
    for a in flagged:
        qid = a['wikidata_item'].rsplit('/', 1)[-1]
        entity = result.get('entities', {}).get(qid, {})
        labels = [x['value'] for x in entity.get('labels', {}).values()]
        aliases = [v['value'] for values in entity.get('aliases', {}).values() for v in values]
        names = labels + aliases
        rows.append({'mbid':a['mbid'], 'name':a['name'], 'wikidata_item':a['wikidata_item'],
                     'labels':labels, 'aliases':aliases,
                     'status':'name_matches' if key(a['name']) in {key(x) for x in names} else 'review_pending',
                     'source':request})
    out = ROOT / 'data/wikidata_identity_review.json'
    out.write_text(json.dumps({'retrieved_at':datetime.datetime.now(datetime.timezone.utc).isoformat(), 'artists':rows}, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps({'total':len(rows), 'matches':sum(x['status']=='name_matches' for x in rows),
                      'pending':[(x['name'], x['labels']) for x in rows if x['status']=='review_pending'],
                      'attempts':client.network_requests, 'cache_hits':client.cache_hits}, ensure_ascii=False, indent=2))
if __name__ == '__main__': main()
