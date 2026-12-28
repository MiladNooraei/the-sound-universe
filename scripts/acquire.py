#!/usr/bin/env python3
"""Acquire the reviewed 15-artist pilot; raw responses stay in the local cache."""
import argparse
import datetime
import email.utils
import hashlib
import json
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
CACHE = ROOT / 'data/cache/pilot'
SEEDS = ROOT / 'data/pilot_artists.json'
ALGORITHM = 'session_based_days_7500_session_300_contribution_5_threshold_10_limit_100_filter_True_skip_30'

class Client:
    def __init__(self, contact, max_attempts=3, timeout=25):
        self.agent = f'TheSoundUniverse/0.2 ({contact})'
        self.last_request = 0.0
        self.failures = []
        self.network_requests = 0
        self.cache_hits = 0
        self.max_attempts = max_attempts
        self.timeout = timeout

    def get(self, url):
        key = hashlib.sha256(url.encode()).hexdigest()
        path = CACHE / (key + '.json')
        if path.exists():
            self.cache_hits += 1
            return json.loads(path.read_text())
        if url == url_for_legacy_similarity() and (CACHE / 'listenbrainz_taylor_similarity.json').exists():
            self.cache_hits += 1
            return json.loads((CACHE / 'listenbrainz_taylor_similarity.json').read_text())
        for attempt in range(self.max_attempts):
            time.sleep(max(0, 2.5 - (time.monotonic() - self.last_request)))
            self.last_request = time.monotonic()
            self.network_requests += 1
            try:
                request = urllib.request.Request(url, headers={'User-Agent': self.agent, 'Accept': 'application/json'})
                with urllib.request.urlopen(request, timeout=self.timeout) as response:
                    body = response.read()
                data = json.loads(body)
                path.write_bytes(body)
                (CACHE / (key + '.url')).write_text(url + '\n' + datetime.datetime.now(datetime.timezone.utc).isoformat() + '\n')
                return data
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
                print(f'{url}: {error} (attempt {attempt + 1}/{self.max_attempts})', flush=True)
                if isinstance(error, urllib.error.HTTPError) and error.code not in (429, 500, 502, 503, 504):
                    break
                if attempt + 1 < self.max_attempts:
                    retry = error.headers.get('Retry-After', '') if isinstance(error, urllib.error.HTTPError) else ''
                    delay = int(retry) if retry.isdigit() else 0
                    if retry and not retry.isdigit():
                        try:
                            retry_at = email.utils.parsedate_to_datetime(retry)
                            if retry_at.tzinfo is None:
                                retry_at = retry_at.replace(tzinfo=datetime.timezone.utc)
                            delay = max(0, (retry_at - datetime.datetime.now(datetime.timezone.utc)).total_seconds())
                        except (AttributeError, TypeError, ValueError, OverflowError):
                            # A malformed server directive cannot be safely honored.
                            break
                    if delay > 20:
                        break
                    time.sleep(max(2 ** attempt, delay))
        self.failures.append(url)
        return None

def url(base, **params):
    return base + '?' + urllib.parse.urlencode(params)

def url_for_legacy_similarity():
    return url('https://labs.api.listenbrainz.org/similar-artists/json', artist_mbids='20244d07-534f-4eff-b4d4-930878889970', algorithm=ALGORITHM)

def acquire_artist(client, seed, audience=True):
    mbid = seed['mbid']
    artist_url = url('https://musicbrainz.org/ws/2/artist/' + mbid, fmt='json', inc='aliases+artist-rels')
    artist = client.get(artist_url)
    if not artist or artist.get('id') != mbid:
        return {'artist': False, 'release_pages': 0, 'release_groups': 0, 'similarity': False}
    offset, groups, pages, page = 0, [], 0, None
    while True:
        rg_url = url('https://musicbrainz.org/ws/2/release-group', artist=mbid, fmt='json', limit=100,
                     offset=offset, type='album|single|ep', inc='artist-credits')
        page = client.get(rg_url)
        if page is None:
            break
        batch = page.get('release-groups', [])
        groups.extend(batch)
        pages += 1
        offset += len(batch)
        if not batch or offset >= page.get('release-group-count', 0):
            break
    similarity = None
    if audience:
        similar_url = url('https://labs.api.listenbrainz.org/similar-artists/json', artist_mbids=mbid, algorithm=ALGORITHM)
        similarity = client.get(similar_url)
    credits = sum(bool(item.get('artist-credit')) for item in groups)
    dated = sum(bool(item.get('first-release-date')) for item in groups)
    collabs = sum(len([c for c in item.get('artist-credit', []) if isinstance(c, dict) and c.get('artist')]) > 1 for item in groups)
    return {'artist': True, 'name': artist.get('name'), 'release_pages': pages, 'release_groups': len(groups),
            'release_groups_reported': page.get('release-group-count') if page else None,
            'release_groups_complete': page is not None and offset >= page.get('release-group-count', 0),
            'dated': dated, 'with_artist_credits': credits, 'multi_artist_credits': collabs,
            'artist_relationships': len(artist.get('relations', [])),
            'similarity': similarity is not None, 'similarity_rows': len(similarity) if isinstance(similarity, list) else 0}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--contact', required=True, help='real contact URL or email for the User-Agent')
    parser.add_argument('--limit', type=int, choices=range(1, 16), default=15)
    parser.add_argument('--search', choices=[s['name'] for s in json.loads(SEEDS.read_text())], help='inspect cached or live candidates; review identity manually')
    parser.add_argument('--official-index', action='store_true', help='find release groups with at least one Official release using the MusicBrainz search index')
    args = parser.parse_args()
    CACHE.mkdir(parents=True, exist_ok=True)
    client = Client(args.contact)
    if args.search:
        query = url('https://musicbrainz.org/ws/2/artist/', query=f'artist:"{args.search}"', fmt='json', limit=10)
        data = client.get(query)
        print(json.dumps(data, indent=2))
        return
    results = {}
    for seed in json.loads(SEEDS.read_text())[:args.limit]:
        print('Acquiring', seed['name'], flush=True)
        if args.official_index:
            offset, total, pages = 0, None, 0
            while True:
                query = f'arid:{seed["mbid"]} AND status:official AND (primarytype:album OR primarytype:single OR primarytype:ep)'
                index_url = url('https://musicbrainz.org/ws/2/release-group/', query=query, fmt='json', limit=100, offset=offset)
                page = client.get(index_url)
                if page is None:
                    break
                total = page.get('count', 0)
                batch = page.get('release-groups', [])
                offset += len(batch)
                pages += 1
                if not batch or offset >= total or offset >= 1000:
                    break
            results[seed['name']] = {'returned': offset, 'reported': total, 'pages': pages, 'complete': total is not None and offset >= total}
        else:
            results[seed['name']] = acquire_artist(client, seed)
    report = {'generated_at': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'artists': results,
              'network_requests': client.network_requests, 'cache_hits': client.cache_hits, 'failed_urls': client.failures}
    mode = 'official' if args.official_index else 'pilot'
    (CACHE / f'run_status_{mode}_{args.limit}.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2), flush=True)
    if client.failures:
        sys.exit(1)

if __name__ == '__main__':
    main()
