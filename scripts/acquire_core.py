#!/usr/bin/env python3
"""Acquire reviewed core artists in batches; ambiguous identities stay pending."""
import argparse
import datetime
import json
import pathlib
import sys
import time
from acquire import CACHE, ROOT, Client, acquire_artist, url

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--contact', required=True)
    parser.add_argument('--batch', type=int, default=1)
    parser.add_argument('--artist', action='append', help='limit batch to a reviewed artist; may be repeated')
    parser.add_argument('--attempts', type=int, choices=range(1, 4), default=3)
    parser.add_argument('--timeout', type=int, choices=range(3, 26), default=25)
    args = parser.parse_args()
    started = time.monotonic()
    names = list(dict.fromkeys(x.strip() for x in (ROOT / 'data/core_artists.txt').read_text().splitlines() if x.strip()))
    reviewed = {}
    for path in ['data/pilot_artists.json', 'data/core_reviewed_additions.json']:
        for row in json.loads((ROOT / path).read_text()):
            reviewed[row['name']] = row
    CACHE.mkdir(parents=True, exist_ok=True)
    client = Client(args.contact, max_attempts=args.attempts, timeout=args.timeout)
    start = (args.batch - 1) * 25
    results = {}
    consecutive_search_failures = 0
    consecutive_acquisition_failures = 0
    status_name = f'core_batch_{args.batch}' + ('_selected' if args.artist else '')
    for name in names[start:start + 25]:
        if args.artist and name not in args.artist:
            continue
        print('Processing', name, flush=True)
        if name not in reviewed:
            search = url('https://musicbrainz.org/ws/2/artist/', query=f'artist:"{name}"', fmt='json', limit=10)
            candidates = client.get(search)
            results[name] = {'status': 'identity_review_pending', 'candidate_count': len(candidates.get('artists', [])) if candidates else None, 'search_url': search}
            consecutive_search_failures = consecutive_search_failures + 1 if candidates is None else 0
            (CACHE / f'{status_name}_checkpoint.json').write_text(json.dumps(results, indent=2) + '\n')
            if consecutive_search_failures >= 3:
                print('Search service repeatedly unavailable; leaving the rest pending.', flush=True)
                break
            continue
        seed = reviewed[name]
        result = acquire_artist(client, seed, audience=False)
        consecutive_search_failures = 0
        result['mbid'] = seed['mbid']
        result['status'] = 'acquired' if result['artist'] and result['release_groups_complete'] else 'pending'
        results[name] = result
        (CACHE / f'{status_name}_checkpoint.json').write_text(json.dumps(results, indent=2) + '\n')
        consecutive_acquisition_failures = consecutive_acquisition_failures + 1 if result['status'] == 'pending' else 0
        if consecutive_acquisition_failures >= 5:
            print('Five independent artists remain pending; stopping this batch until the service recovers.', flush=True)
            break
    report = {'timestamp': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'batch': args.batch, 'artists': results,
              'elapsed_seconds': round(time.monotonic() - started, 1), 'network_attempts': client.network_requests,
              'cache_hits': client.cache_hits, 'failed_urls': client.failures}
    (CACHE / f'{status_name}.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    if client.failures:
        sys.exit(1)

if __name__ == '__main__':
    main()
