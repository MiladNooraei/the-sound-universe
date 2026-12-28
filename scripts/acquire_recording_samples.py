#!/usr/bin/env python3
"""Fetch two reviewed official singles and their first recording relationship data."""
import argparse
import json
import sys
from acquire import CACHE, Client, url

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--contact', required=True)
    parser.add_argument('--release', action='append', help='MusicBrainz release MBID; may be repeated')
    args = parser.parse_args()
    CACHE.mkdir(parents=True, exist_ok=True)
    client = Client(args.contact)
    releases = args.release or ['c80adc92-c63c-4f3e-8bb8-f9a3992631dc', 'e5d3a1de-d9c3-4c7b-b68c-b9e82cef780b']
    for release in releases:
        request = url('https://musicbrainz.org/ws/2/release/' + release, fmt='json', inc='recordings+artist-credits')
        data = client.get(request)
        if not data or data.get('status') != 'Official':
            continue
        recordings = [track.get('recording', {}).get('id') for medium in data.get('media', []) for track in medium.get('tracks', [])]
        if recordings and recordings[0]:
            client.get(url('https://musicbrainz.org/ws/2/recording/' + recordings[0], fmt='json', inc='artist-credits+artist-rels'))
    print(json.dumps({'failed_urls': client.failures, 'network_attempts': client.network_requests, 'cache_hits': client.cache_hits}, indent=2))
    if client.failures:
        sys.exit(1)

if __name__ == '__main__':
    main()
