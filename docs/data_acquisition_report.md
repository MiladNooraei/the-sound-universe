# Phase 2 acquisition status

28 December 2026. Pilot validation is **blocked, not complete**. The official MusicBrainz search endpoint returned HTTP 503 with `Retry-After: 1` when tested. No MBIDs have been verified, and no artist metadata, discographies or collaboration records were acquired. Matching accuracy, field completeness, coverage, acquisition time and storage cannot be measured from this attempt. Do not expand acquisition or treat the seed names as resolved identities.

The proposed seed list is in `data/core_artists.txt`. It requires deduplication and review before use. `scripts/acquire.py` uses Python's standard library, pauses between requests, caches successful search responses and retries failures. Supply a real contact with `python3 scripts/acquire.py --contact 'your contact email or URL'`. Search results are candidates, not verified identity matches. The script currently retrieves search candidates only; metadata, release-group pagination, relationships and validation remain to be implemented after access works.

## Lightweight audience signals

[ListenBrainz Labs similar-artists](https://github.com/metabrainz/listenbrainz-server/blob/master/listenbrainz/labs_api/labs/api/similar_artists.py) implements precomputed artist similarity for MBIDs and exposes algorithm selection. The [ListenBrainz similarity implementation](https://github.com/metabrainz/listenbrainz-server/blob/master/listenbrainz_spark/similarity/artist.py) describes session-based listening similarity. The [LB Radio API](https://listenbrainz.readthedocs.io/en/latest/users/api/core.html) documents an artist endpoint returning similar artist and recording MBIDs with aggregate listen counts. These offer a potentially small audience-based source, but current endpoint availability, seed coverage, exact algorithm provenance and redistribution terms for the generated outputs remain unverified. ListenBrainz states that user listen data is CC0; that statement alone does not establish the licence of every derived API output. No listening histories or individual identifiers should be published. MHLD+ is non-commercial and its redistribution terms need separate verification; it is not recommended.

Audience co-listening similarity, MusicBrainz collaboration/credit relationships and metadata similarity measure different things. Keep them separate and label their source and method. Coverage for all five features remains unmeasured until pilot data can be collected and reviewed.

## Next validation steps

Resolve and manually review 10–15 artist identities, including ambiguous names; fetch paginated release groups and relevant relationships; compare against a hand-reviewed reference sample; report numerator/denominator for matching and coverage. Test ListenBrainz responses for the same MBIDs, their licence and missingness. Only then estimate full-catalog request count, time and storage and decide whether to expand.
