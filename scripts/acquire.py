#!/usr/bin/env python3
"""Fetch small MusicBrainz search results; candidates always require human review."""
import argparse
import hashlib
import json
import pathlib
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]

def fetch(url, cache, agent):
    key = hashlib.sha256(url.encode()).hexdigest()
    path = cache / (key + '.json')
    if path.exists():
        return
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': agent, 'Accept': 'application/json'})
            with urllib.request.urlopen(req, timeout=30) as response:
                body = response.read()
            json.loads(body)
            path.write_bytes(body)
            (cache / (key + '.url')).write_text(url + '\n')
            return
        except (urllib.error.URLError, TimeoutError) as error:
            print(f'{url}: {error}; attempt {attempt + 1}/5', flush=True)
            time.sleep(min(2 ** attempt, 16))
    raise RuntimeError('Request failed; rerun to resume cached results')

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--contact', required=True, help='real contact URL or email for MusicBrainz User-Agent')
    p.add_argument('--limit', type=int, default=12)
    args = p.parse_args()
    cache = ROOT / 'data' / 'cache' / 'pilot'
    cache.mkdir(parents=True, exist_ok=True)
    names = list(dict.fromkeys(x.strip() for x in (ROOT / 'data/core_artists.txt').read_text().splitlines() if x.strip()))
    for name in names[:args.limit]:
        query = urllib.parse.urlencode({'query': f'artist:"{name}"', 'fmt': 'json', 'limit': 10})
        fetch('https://musicbrainz.org/ws/2/artist/?' + query, cache, f'TheSoundUniverse/0.1 ({args.contact})')
        time.sleep(1.1)

if __name__ == '__main__':
    main()
