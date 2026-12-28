# Acquisition resume report

Snapshot: 28 December 2026. This resumes the [previous enrichment](data_enrichment_report.md) without expanding the 890-artist set. MusicBrainz was intermittently available and repeatedly returned HTTP 503 or timed out; the run was stopped after bounded attempts and partial results were preserved. Coverage below is measured from the rebuilt local export, not inferred upstream completeness.

## Before and after

| Measure | Before | After |
| --- | ---: | ---: |
| Core / peripheral artist nodes | 137 / 753 | 137 / 753 |
| Core Wikidata identity flags from English-only comparison | 25 | 0 unresolved from the multilingual label/alias check |
| Core profiles acquired | 53 / 137 | 59 / 137 |
| Core artists with completed requested release-group pagination | 47 / 137 | 49 / 137 |
| Included unique album, single and EP release groups | 3,817 | 4,025 |
| Groups with positive official-release evidence | 174 | 174 |
| Groups with unverified status | 3,643 | 3,851 |
| Peripheral artists with genre statements | 559 / 753 | 560 / 753 |
| Release-group co-credit / group membership / recording co-credit edges | 1,407 / 67 / 5 | 1,458 / 72 / 5 |
| Largest graph component | 858 / 890 | 862 / 890 |

All 137 core artists retain an exact MusicBrainz-ID match to one Wikidata item and at least one P136 genre statement. The 25 flagged core items all matched a Wikidata English or multilingual label/alias under Unicode, case, punctuation and diacritic normalization. The previous check omitted the `mul` language. The review stores the returned names and request URL in [wikidata_identity_review.json](../data/wikidata_identity_review.json); an exact MBID and name check is useful evidence, not an independent audit of every genre statement.

The previously ambiguous peripheral Tony Bennett match was reviewed: [MusicBrainz's artist](https://musicbrainz.org/artist/8be0594f-8c13-46bb-ab06-f93ffba5c776) and [Wikidata Q296729](https://www.wikidata.org/wiki/Q296729) identify the singer, whereas the other item [Q4349](https://www.wikidata.org/wiki/Q4349) identifies actor Jimmy Bennett. The selected item and evidence are retained in [wikidata_identity_overrides.json](../data/wikidata_identity_overrides.json); the two source genre statements are now included. No inference was made for other unmatched peripheral names.

The new [release_tracks.json](../data/processed/core/release_tracks.json) exports **five track rows from five previously cached official releases** with their MusicBrainz recording IDs and source URLs. This is an improved export of existing evidence, not five newly acquired tracks. Recording co-credit edges remain five; a shared recording artist credit does not establish individual performance roles. The graph separates these edges from release-group co-credits and group membership.

## Requests and pending work

- One Wikidata API request succeeded and returned English/multilingual labels and aliases for all 25 flagged core items; no matching request was retried. Original Wikidata genre response caches were retained.
- The MusicBrainz core batch checkpoint records nine completed artist attempts: **two fully acquired** (Tyler, the Creator and Chris Brown) and **seven pending**. Successful cached responses increased the export by six core profiles and completed four release-group pages across those two artists. Some of those pages include releases already present from other artists, so their row counts are not equivalent to 208 newly unique release groups. Seven artist-level attempts remained pending after their respective profile or page request exhausted retries: Megan Thee Stallion, Lil Nas X, Kid Cudi, Childish Gambino, Usher, Mariah Carey and Whitney Houston. A subsequent Janet Jackson request was interrupted when the batch was stopped. The checkpoint is local at `data/cache/pilot/core_batch_3_checkpoint.json`.
- The batch was interrupted instead of waiting through further repeated errors, so its final aggregate request counter was not written. The snapshot proves **at least ten successful new MusicBrainz responses** (six new profiles and four completed pagination pages); it does not establish a precise total attempt count. Seven artist-level results in the checkpoint are pending, but that count is not the number of HTTP attempts. Transient 503s also occurred before some successes.
- A separate targeted official-status search and a previously pending `Know Bout Me` release lookup made **four network attempts**, two per request; both requests failed with HTTP 503 and/or TLS timeout. Their failed URLs and counts are in `data/cache/pilot/resume_target_status.json`. No recording lookup could follow the failed release lookup. Missing recordings are pending, not evidence that a collaboration does not exist.
- The client uses a 2.5-second minimum between request starts, a contact URL in its User-Agent, up to two attempts in this run, exponential backoff, and cached response reuse. Retry-After seconds and HTTP dates are respected; if the instructed delay exceeds the bounded wait, the client stops rather than retrying early. Each successful response is cached immediately, and the batch checkpoints after each completed artist.

## Remaining gaps and causes

| Gap | Cause and interpretation |
| --- | --- |
| 78 missing core profiles; 88 incomplete requested release-group sequences | Partial acquisition: repeated 503/timeouts, plus artists not yet attempted in this resumed run. An incomplete browse is not evidence that a discography is unavailable. |
| 3,851 groups with unverified status | Official-status lookups were partial and the targeted search failed. An unverified group is neither confirmed official nor confirmed unofficial. The 174 positive results mean at least one edition is official, not that every edition is. |
| Only five cached release-track rows and five recording co-credit edges | Targeted acquisition is sparse and the release lookup failed; no complete track catalogue or exhaustive collaboration coverage is implied. |
| 121 peripheral artists without a returned Wikidata item, and 72 matched peripheral artists without genre statements | No item was returned by the exact P434 query for the former; this does not establish that no Wikidata item exists. The latter had no returned P136 statement in the snapshot. Names alone are insufficient for safe matching. |
| Audience similarity and some supplementary metadata not publishable | ListenBrainz derived-output redistribution remains unconfirmed; MusicBrainz supplementary tags/genres have separate noncommercial/share-alike terms. They are excluded, not unavailable due to a MusicBrainz 503. |
| Acoustic features and complete popularity metrics | No suitable validated, licensed data has been acquired. No values were fabricated. |

## Official alternatives

MetaBrainz publishes [entity-specific JSON dumps](https://data.metabrainz.org/pub/musicbrainz/data/json-dumps/20261226-001001/). The 26 December listing shows `artist.tar.xz` at approximately 2 GB, `release-group.tar.xz` at 1 GB, `release.tar.xz` at 22 GB, and `recording.tar.xz` at 34 MB, all compressed and rounded. [MusicBrainz documentation](https://musicbrainz.org/doc/Development/JSON_Data_Dumps) says the small recording dump only contains standalone recordings; recordings attached to releases are in the much larger release dump. The dumps also contain separately licensed supplementary fields, so any future import must filter them. These are official options, but none was downloaded: the larger files would be disproportionate for this focused run. When service health improves, resume the cached, paginated API workflow; if a bulk alternative is later approved, measure storage and process only needed entities without importing restrictive fields.

## Experience readiness

| Experience | Readiness | Reason |
| --- | --- | --- |
| Artist Galaxy | **Partially Ready** | Typed evidence-backed network and genre filters support a prototype, but graph completeness and release-status confidence remain uneven. |
| Artist Explorer | **Partially Ready** | Genres cover the core, but 78 profiles and 88 requested browse sequences are incomplete and only five release-track rows are present. |
| Six Degrees of Music | **Partially Ready** | Typed source-linked graph paths are possible; recording-only evidence remains sparse, and release co-credits and membership must remain distinct. |
| Musical DNA | **Partially Ready for metadata comparisons** | Genre, release-era and connection comparisons are possible. Acoustic DNA is **Not Ready** because measured acoustic features have not been acquired. |
| Discover | **Partially Ready** | Genre and graph baselines can produce explainable candidates, but recommendation relevance, diversity and bias need evaluation; audience similarity is not cleared for publication. |

## Validation and reproducibility

Rebuilt with `python3 scripts/build_core.py` and `python3 scripts/evaluate_enrichment.py`; `python3 scripts/validate_enrichment.py` passed checks for artist/release identifiers, track-row uniqueness, graph endpoints, source-bearing edge evidence, genre provenance and absence of ListenBrainz Labs URLs in processed JSON. The modified scripts passed Python compilation. These checks do not validate every upstream claim. Run `python3 scripts/review_identities.py` to reproduce the cached multilingual identity review and use the existing `scripts/acquire_core.py` batches to resume missing MusicBrainz data when the service is healthy. No large dataset was downloaded, and no frontend or deployment was created.
