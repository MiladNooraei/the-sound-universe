# Phase 2 acquisition status

## Requested artist additions — 28 December 2026

The 25 requested artists are all present once in the core seed registry. Eleven were added: Faouzia, ADÉLA, Slayyyter, Zara Larsson, Madison Beer, YUNGBLUD, JENNIE, The Neighbourhood, Twenty One Pilots, Tyla and Charlie Puth. The remaining 14 were already core. Three pre-existing duplicate seed lines were removed, leaving 137 unique reviewed identities. Existing peripheral artists with these MBIDs are promoted to core by the build; cached source data and the frozen peripheral candidate list are preserved.

A single bounded request per missing URL was attempted for all 11 additions. Madison Beer and The Neighbourhood have complete primary-type release-group browse sequences; Faouzia has a profile but its first page failed, while Zara Larsson has a profile and its first page but its second page failed. The other seven profiles remain pending after service HTTP 500/503 errors. Results are cached locally and may be resumed; no result is invented. The rebuilt dataset contains 53 acquired profiles, 47 complete browse sequences, 3,817 included release groups (174 with official-release evidence, 3,643 unverified), and 890 graph nodes. The graph has 67 membership, 1,407 release-group co-credit and 5 recording co-credit edges; its largest component has 858 nodes. Counts include earlier cached data; missing profiles are not claims that those artists are absent from MusicBrainz.

## Core resume — 28 December 2026

**Identity resolution is complete; dataset acquisition is not.** All 126 distinct core names now have distinct MBIDs reviewed against MusicBrainz artist pages, including ambiguous artist and stage names. The reproducible registry and current per-artist state are in `data/processed/core/core_identity_status.json`; the reviewed additions are maintained in `data/core_reviewed_additions.json`. The full core catalogue has not been downloaded.

| Measure | Current snapshot |
| --- | --- |
| Reviewed core IDs | 126/126; no duplicate MBIDs |
| Core profiles | 49/126 acquired; 77 not acquired |
| Complete paginated release-group browse sequences | 45/126; 81 incomplete or not acquired |
| Unique included release groups | 3,699: 174 with positive official-release evidence, 3,525 explicitly unverified |
| Excluded release groups | 2,995, retained as a separate audit list with exclusion reasons |
| Graph nodes | 882: 126 reviewed core IDs, including unacquired profiles, plus 756 frozen peripheral candidates |
| Typed edges | 66 group membership, 1,392 release-group co-credit, 5 recording co-credit; 1,463 total |
| Connectivity | 26 components; the largest contains 854 nodes |
| Storage | approximately 7.2 MiB local source cache and 3.5 MiB compact analytical output |

All graph edges contain MBID/source evidence. Counts are edges by pair and type, not numbers of songs or independent confirmed collaborations. Multiple types can connect the same artist pair. The largest component includes unverified release-group co-credits and lightly reviewed peripheral nodes, so it is not a measure of confirmed musical collaboration coverage. A group may contain official and non-official editions: `verified_official` means evidence exists for at least one official release, not that every edition is official. The 3,525 unverified groups must not be presented as confirmed official.

The latest retry recovered the full previously pending Madonna, John Summit, Lizzo and Kanye West browse sequences and Jay-Z's profile and browse pages. Selena Gomez, J. Cole, Eminem and Nicki Minaj have profiles but still have incomplete release-group pages. Cardi B's profile request exhausted three attempts. The other 76 missing profiles have not been acquired; absence is not evidence that their metadata is unavailable. The four-artist Jay-Z/Eminem/Nicki Minaj/Cardi B attempt took 252.2 seconds and 19 network attempts and ended with three exhausted requests; Selena's selected retry took 70.8 seconds and ended with a failed page. The service returned 503s, connection resets and timeouts despite compliant pacing. Successful responses remain cached, and incomplete pages are marked pending. Batches can be resumed later with `scripts/acquire_core.py`; consecutive independent failures are bounded.

Three targeted official singles were added using `scripts/acquire_recording_samples.py --release <mbid>`: “Stuck with U”, “Monster” and “10,000 Hours”. Together with the two prior samples, the graph contains five `recording_co_credit` edges. These show shared recording artist credits, separate from `release_group_co_credit` and `group_membership`; they do not automatically establish individual performance or production roles. Each selected release was checked for `Official` status by the acquisition script. Additional recording coverage remains small and must not be confused with complete collaborations.

The existing peripheral set was frozen before rebuilding in `data/peripheral_candidates.json`. Artists promoted to the reviewed core are no longer counted as peripheral; no new peripheral candidates were introduced during this resume. `scripts/build_core.py` rebuilds the snapshot from cached MusicBrainz data and that fixed list. ListenBrainz-derived outputs remain local in the ignored cache and are not present in the analytical assets.

**Frontend readiness:** the schema, evidence links and a small graph are suitable for a limited internal interaction prototype, with conspicuous incomplete/unverified labels. The full intended experience is not ready to represent the entire 126-artist core: 77 profiles, 81 complete browse sequences, most official-status checks and broad recording-level credits remain outstanding. Continue cached, rate-limited batches when MusicBrainz is healthier; do not present a missing graph path as proof that artists have no connection.

## Previous staged core snapshot — historical record

**Result: partial snapshot; full-catalog acquisition is not complete.** MusicBrainz repeatedly returned HTTP 503 responses, connection resets and timeouts. First-batch acquisition continued through a failed page; the second batch progressed through reviewed IDs, then was interrupted after multiple consecutive search requests exhausted their bounded attempts. Independent direct-ID requests continued for reviewed artists. All successful responses remain in the existing ignored cache. No full-catalog, frontend or deployment claim is implied.

| Measure | Current result |
| --- | --- |
| Core seed names | 126 distinct names; three duplicate lines and one leading space normalized during reading |
| Core identities reviewed | 46/126, with MusicBrainz artist-page sources in `data/processed/core/core_identity_status.json` |
| Reviewed core artist profiles acquired | 45/126 |
| Reviewed core artists with all requested release-group browse pages | 40/126 |
| Included unique release groups | 3,139: **174** with positive official-release evidence and **2,965** status unverified |
| Excluded release groups | 2,556, with reason and source recorded in `excluded_groups.json` |
| Graph | **852** MBID nodes (46 reviewed core and 806 lightweight source-linked peripheral candidates); 61 group-membership edges, 1,170 release-group co-credit edges and 2 recording co-credit edges |
| Connectivity | 3 components; largest component contains 847 nodes |
| Disk | approximately 6.3 MiB local cache, 3.0 MiB compact core output, including excluded-groups audit data |

Network totals and exact elapsed time for every interrupted segment were not captured. The completed first batch recorded 84 network attempts and 39 cache hits; the later six-artist direct-ID segment recorded 25 attempts and three exhausted requests. Its completion followed the first batch's completion by 9 minutes 43 seconds, excluding the first batch's earlier runtime. This is not a complete throughput benchmark. The scripts now record elapsed time on future completed core runs.

The profile/release completeness counts cover cached direct lookup and paginated browse responses, not proof of MusicBrainz catalog completeness. The six reviewed artists with incomplete browse coverage are Selena Gomez, Madonna, John Summit, Lizzo, J. Cole and Kanye West; J. Cole also lacks a successful direct artist profile. For example, Selena's first release-group page, Madonna's offset 300, John Summit's first page, and Kanye West's offset 100 exhausted three attempts; the interrupted second batch had also recorded Lizzo's first page failure in its output. Remaining 80 core names still require identity review and acquisition. The 15-artist pilot is preserved. `core_identity_status.json` records every seed name and current reviewed/profile/page status; rerunning the same batch reuses successful URL-addressed cache files. Previously reviewed SZA and Kendrick Lamar were subsequently acquired using direct MBIDs, without repeating their failed searches.

### Dataset semantics and quality

Rebuild using `python3 scripts/build_core.py`; files are in `data/processed/core/`. `artists.json` distinguishes reviewed core entries from lightweight peripheral candidates; peripheral nodes come from existing credits or memberships and have not all been manually identity- or relevance-reviewed. Their number meets the initial numerical target, **not** a validated 852-artist catalogue. `release_groups.json` stores first-release dates, normalized credits and one of `verified_official` (at least one official release supported by a positive MusicBrainz search or manual review) or `unverified`. Official status belongs to a release, so it does not establish that every release variant in a group is official. `excluded_groups.json` records excluded types and Various Artists groups. The builder excludes compilation, live, remix, DJ-mix, mixtape, demo, interview and spoken-word secondary types from this focused graph; soundtrack-tagged releases can still appear. Metadata and status reflect cached snapshots and can be incomplete or stale.

Edges are deduplicated by artist pair and relationship type and retain source URLs and MBIDs. A `release_group_co_credit` is a co-credit on that release group, not evidence that both people performed together on a specific recording. `group_membership` is separate. The two `recording_co_credit` edges come from targeted official single releases and recording lookups: “One Kiss” (Calvin Harris and Dua Lipa) and “Rain on Me” (Lady Gaga and Ariana Grande). They are actual recording artist credits, not detailed assertions about each person's performance or production role. `scripts/acquire_recording_samples.py` demonstrates four focused release/recording requests instead of exhaustive recording scans; further recording relationships need separate validation. Artist relationship responses include other types, but they are not automatically turned into collaboration edges.

The 852-node graph supports a preliminary Galaxy, profile and exploration prototype, with visible evidence and unverified status labels. Its large component is a property of this provisional credit graph, not proof of complete music-industry connectivity. Six Degrees can compute paths but must distinguish relationship types and incomplete coverage. Musical DNA can compare metadata/network properties; no acoustic comparison has been acquired. Discover can suggest graph neighbors as connection-based recommendations, not listener-based recommendations. Results require editorial quality review before a static release.

ListenBrainz similarity remains in `data/cache/`, ignored by Git and excluded from `data/processed/core/`, until derived-output redistribution is clarified. The same CC0 MusicBrainz credit graph can support a transparent locally computed graph-neighbor score without misrepresenting it as audience similarity.

### Resume

Run `python3 scripts/acquire_core.py --contact 'https://github.com/MiladNooraei/the-sound-universe' --batch N`, with batch numbers 1–6; the last has one artist. Review candidate identities against their MusicBrainz pages before adding them to `data/core_reviewed_additions.json`. `--artist 'Name'` restricts a batch to a reviewed name and can be repeated. Per-artist checkpoints and URL-keyed successful response caches allow resumption. The client spaces starts by 2.5 seconds, uses at most three attempts, and continues past isolated artist/page failures; three consecutive exhausted identity searches stop the batch. Retry pending requests only when the service is healthy. Do not use the pilot's expensive official-index search as a prerequisite for collecting useful metadata.

## Completed initial acquisition and analytical validation — 28 December 2026

The original pilot acquisition now covers **15/15 artist metadata lookups**, **15/15 complete album/single/EP release-group browse sequences**, and **15/15 local audience-similarity responses**. The latest resume used 32 network attempts and 46 cached responses, with no final failures. The 2,526 browsed release-group rows include repeated groups appearing under multiple artists and are not all official releases. No recording-level metadata was fetched.

Official status is a property of a release, not the release group itself. A second pass queried the [MusicBrainz release-group search index](https://musicbrainz.org/doc/MusicBrainz_API/Search) for groups containing at least one `status:official` release. This pass hit persistent search-service HTTP 503s: only Billie Eilish's official-index pages completed; Drake and Justin Bieber each have the first page; the other 12 artists have no official-index pages. Fourteen artist queries have at least one pending page after three bounded attempts; the script continued to other artists. Cached positive matches and two independently reviewed official MusicBrainz pages form a **partial** positive-evidence subset, not a complete official discography. Search-index lag and changing pagination also limit completeness. No missing group is evidence of absence.

### Reproducible analytical dataset

Run `python3 scripts/build_pilot.py` after acquisition. It reads only local MusicBrainz cache responses and the reviewed sources in `data/pilot_official_review.json`, deduplicates artists and release groups by MBID, normalizes credits, excludes compilation/live/remix and other non-core secondary types, and emits:

- `data/processed/pilot/artists.json`: 15 pilot artists plus directly linked group members/groups, keyed by MBID.
- `data/processed/pilot/release_groups.json`: 174 unique album/single/EP groups with positive official-release evidence, artist credits and source URLs. A group having an official release does not make all its release variants official. This file is incomplete and does not prove that all items are studio recordings; soundtrack-tagged singles can remain.
- `data/processed/pilot/edges.json`: undirected, typed edges with source evidence. `release_group_co_credit` means a shared release-group artist credit, not confirmed recording-level collaboration; `group_membership` is a different relationship. No ListenBrainz responses are included.
- `data/processed/pilot/metrics.json`: degrees, components and sample breadth-first shortest paths.

### Graph validation

The resulting graph has **30 unique nodes** (15 pilot, 15 membership neighbors), **20 typed edges**: 15 membership and 5 release-group co-credit. It has **10 connected components**, with sizes 8, 7, 4, 3, 2, 2, 1, 1, 1, 1. Unique-neighbor degree is highest for One Direction (7), followed by Ariana Grande and Justin Bieber (3 each); all individual degrees appear in `metrics.json`. One Direction's degree includes other MusicBrainz group-membership links as well as its five members and is not an influence score. Billie Eilish, Katy Perry, NF and Rihanna are isolated in this partial graph; this is not a claim they lack musical connections.

Sample shortest paths in the current graph are Ariana Grande → Lady Gaga (one **release-group co-credit** hop), Shawn Mendes → Justin Bieber → Ariana Grande → Lady Gaga (three release-group co-credit hops), and Harry Styles → One Direction (one **membership** hop). No path was found for Dua Lipa → Rihanna or Taylor Swift → Drake in this partial graph. These are shortest paths only within this selected graph; a different edge policy or a more complete dataset can change them.

Manual review checked [Rain on Me](https://musicbrainz.org/release-group/06c74f2f-e1ee-4c32-aee0-3bbbbb02bd11) (Lady Gaga and Ariana Grande), [One Kiss](https://musicbrainz.org/release-group/83a4bd1f-b5c3-4604-9132-38c1d1d75583) (Calvin Harris and Dua Lipa), and [Stuck with U](https://musicbrainz.org/release-group/db98bbfd-90ef-433d-926d-b57cd88f026b) (Justin Bieber and Ariana Grande): their MusicBrainz pages show the named credits and at least one official release. [One Direction's relationship page](https://musicbrainz.org/artist/1a425bbd-cca4-4b2c-aeb7-71cb176c828a/relationships) supports its membership links. These checks validate a small representative sample, not all 20 edges. Connections should be presented with their evidence and relationship type.

This graph demonstrates usable exploration and paths for some artists, but is **too sparse and incomplete** to evaluate overall discovery quality or claim broad six-degree coverage. Completing official-status checks and validating scope before expansion is necessary.

### Licensing and expansion

ListenBrainz-derived similarity and radio responses remain under ignored `data/cache/` and are absent from `data/processed/`. Official documentation confirms CC0 for raw ListenBrainz dumps but does not clearly license the derived endpoint outputs; obtain MetaBrainz clarification before redistribution. MusicBrainz-only graph features do not depend on that answer. A lightweight alternative is to compute and publish a clearly labeled **metadata/network similarity** score from CC0 MusicBrainz credits and membership edges; it is not an audience-based measure. Alternatively compute aggregate audience statistics locally from CC0 raw listen data only with a separately approved privacy-preserving, resource-bounded input and thresholding plan; no raw histories or user identifiers may be published.

The [full-catalog plan](full_catalog_plan.md) reviews the 126-name seed, estimates resource needs and describes a staged route to 500–1,500 evidence-linked artists. It is a plan only; no full-catalog acquisition has been run.

## Previous resumable pipeline run — historical record

**Status: partial, resumable; 15-artist acquisition not complete.** All 15 requested MBIDs in `data/pilot_artists.json` were selected by inspecting their official MusicBrainz artist pages. In particular, [NF is Nathan Feuerstein](https://musicbrainz.org/artist/5660a8c7-d0d9-4181-89b4-8e125328e31e), [Drake is the Canadian rapper](https://musicbrainz.org/artist/9fff2f8a-21e6-47de-a2b8-7f449929d43f), and [One Direction is the English-Irish group](https://musicbrainz.org/artist/1a425bbd-cca4-4b2c-aeb7-71cb176c828a). Sources for every ID are the corresponding `https://musicbrainz.org/artist/<mbid>` page. The API returned the expected ID and display name for all 12 artists reached in this run; this is not an independently measured error rate.

| Measurement | Result |
| --- | --- |
| Reviewed pilot identities | 15/15 via official artist pages |
| Direct artist metadata retrieved in this run | 12/15 |
| Complete paginated album/single/EP browse results | 11/15 |
| Audience-similarity responses | 11/15, each 100 rows; Taylor reused the earlier cached response |
| Release-group rows returned | 1,737 across 12 artists, including Lady Gaga's first 100; 1,712 have first-release dates, 1,737 have artist credits, 549 have multiple credited artists |
| Final failed request | Lady Gaga release-group offset 100: three HTTP 503 responses; Rihanna, Michael Jackson and Calvin Harris were not reached |
| Local cache | 1,836 KiB on disk, including previous samples, URL sidecars and run status |

Counts are per artist browse, not deduplicated: jointly credited release groups can appear more than once. Browse filters primary type, not official status or studio-only release; results can include remix, compilation, live, soundtrack, unofficial or other secondary types. They are a source pool requiring editorial filtering, not a verified official discography. A release-group date is the first known release date, possibly incomplete. Multiple artist credits indicate a joint credit, not necessarily a direct recording-level collaboration or proof of equal roles. Artist relationships include unrelated types; memberships and musical relationships must be selected by type. A zero relation count, as observed for NF, is not proof of no collaborators. Recording-level performer/producer credits were not acquired.

The run made 86 network attempts (including transient retries), reused one earlier similarity cache entry, and stopped on the first exhausted request. Repeated service 503s make extrapolation uncertain. At 1.1 seconds between request starts, even the 86 attempts have a theoretical minimum of about 95 seconds; a comparable 100–150-artist run could take roughly 15–40 minutes or longer with pagination, latency and repeated failures. This is a rough planning range, not a benchmark. The current 1.8 MiB cache suggests tens of MiB for a core catalogue, but per-artist releases and relationship density vary greatly. No global archive is needed.

### Running and resuming

`python3 scripts/acquire.py --contact 'https://github.com/MiladNooraei/the-sound-universe'` resumes the fixed pilot using URL-hashed JSON cache entries and `.url` sidecars with retrieval timestamps. It requests artist aliases and artist relationships, paginates album/single/EP release groups with artist credits, and fetches audience-based Labs similarity. It requires only the Python standard library. `--search 'NF'` retrieves name-search candidates for manual review; it does not silently accept an ambiguous match. The curated IDs are cross-checked against the direct lookup response. The client spaces requests by at least 1.1 seconds and uses up to three attempts with bounded exponential backoff; it stops rather than continuing when an endpoint remains unavailable. Cached responses are reused; the earlier Taylor similarity sample is also reused. A nonzero exit signals an exhausted request. The cache is ignored by Git and contains raw source responses, including artist relationship types that should not all be published.

The acquisition script does not currently normalize a deployable dataset, choose only official studio releases, resolve artists outside the reviewed pilot, or fetch recording-level credits. It preserves raw pages so later processing can apply those rules without another request. Browse pages may shift as the live database changes, so a long interrupted run should be refreshed deliberately before treating pagination as a frozen snapshot.

### Derived data and licence decision

The official [MetaBrainz dataset hoster](https://labs.api.listenbrainz.org/) supplies precomputed artist similarity via small MBID queries, avoiding a full listen dump. The returned session-based scores describe audience co-listening, not acoustic similarity or actual collaboration. Its algorithm/version and retrieval date must accompany any later use. Radio returns recording suggestions and aggregate counts; similarity returns artist pairs and scores. These are separate products from raw individual histories.

The official [ListenBrainz dump documentation](https://metabrainz.org/datasets/postgres-dumps) identifies the ListenBrainz data dump as CC0, while [the similarity endpoint source](https://github.com/metabrainz/listenbrainz-server/blob/master/listenbrainz/labs_api/labs/api/similar_artists.py) documents the implementation but does not state an explicit licence for its generated response. The [radio endpoint documentation](https://listenbrainz.readthedocs.io/en/latest/users/api/core.html) describes the response but likewise does not state its redistribution licence. The repository's software licence is not a data-output grant. **Redistribution of either derived response remains unconfirmed**; obtain clarification from MetaBrainz before publishing their results. Source data being CC0 does not by itself establish output licensing. Canonical MusicBrainz is useful for recording/release deduplication but its approximately 2 GiB archive is unnecessary for this small pilot.

### Feature assessment

- **Artist Galaxy:** feasible as a bounded graph from reviewed multi-artist release credits and carefully typed membership links; raw relationship counts are not a collaboration graph.
- **Artist Explorer:** 11 artists have complete browse pages for the requested primary types, subject to status/secondary-type filtering and source gaps. Profiles and dates are available; official studio discography accuracy has not been measured.
- **Six Degrees:** technically possible after building and validating a credit graph; actual connectivity and shortest-path coverage have not been measured.
- **Musical DNA:** audience-neighbour or metadata/network comparisons are possible with explicit labels; no acoustic measurements were acquired.
- **Discover:** 11 audience similarity lists are available locally for research; publication depends on the unresolved licence and further coverage/bias evaluation.

Next: resume the same command after service load subsides, complete the last four artists and the remaining Lady Gaga page, then assess official-status selection, artist-relationship types, cross-artist graph connectivity and response licence before publishing or expanding.

## Earlier retry and partial pilot — historical record

**Status: incomplete.** MusicBrainz search returned intermittent HTTP 503 responses with `x-ratelimit-zone: search`, `x-ratelimit-who: search-shed` and `Retry-After: 1`; a direct lookup also initially returned 503 with the global rate-limit zone. These headers indicate service-side load shedding/rate limiting, not evidence that the artists are missing. The identified client was `TheSoundUniverse/0.1 (https://github.com/MiladNooraei/the-sound-universe)`. The bounded script retried Ariana Grande twice before succeeding, and Taylor Swift once before succeeding; Dua Lipa failed all four attempts, stopping the run. A subsequent direct Taylor Swift lookup and one release-group request succeeded. No restrictions were bypassed.

- Two of 15 search responses were cached: Ariana Grande and Taylor Swift. Their matching MusicBrainz artist pages identify the intended performers: [Ariana Grande](https://musicbrainz.org/artist/f4fdbb4c-e4b7-47a0-b83b-d91bbfcfa387) and [Taylor Swift](https://musicbrainz.org/artist/20244d07-534f-4eff-b4d4-930878889970). This is 2/15 resolved, **not** an accuracy estimate. The other 13 require identity review, especially ambiguous names such as NF and Drake.
- The direct Taylor lookup contains 42 artist relationships. These include various relationship types and should not all be treated as collaborations. The first release-group page has 100 entries of a reported 422; 100/100 on that page have first-release dates. The page contains no `artist-credit` fields with this query, and the remaining 322 groups were not fetched. This does not establish discography completeness or collaboration coverage.
- Six cached JSON responses (two MusicBrainz searches, one direct artist, one release-group page and two ListenBrainz samples) total 92,832 bytes, excluding URL sidecars. They remain in the ignored `data/cache/pilot/` directory. The one-page sample is insufficient to estimate full acquisition time or storage reliably; at least 15 artist lookups and 15 release-group requests are required after identification, plus pagination, search and recording/credit requests. A minimum 1.1-second interval per MusicBrainz request implies at least 33 seconds for those 30 requests alone, excluding network latency, retries and additional pages.

### ListenBrainz: measured sample

Both tests used Taylor Swift's verified MBID. [LB Radio](https://listenbrainz.readthedocs.io/en/latest/users/api/core.html) returned HTTP 200 with four artist-keyed entries: the seed plus three other artists, each with one recording MBID, similar artist MBID/name and total listen count. The query included `mode=easy`, `max_similar_artists=3`, `max_recordings_per_artist=1`, `pop_begin=0`, and `pop_end=100`; without the popularity bounds it returned HTTP 400. [Labs similarity](https://labs.api.listenbrainz.org/similar-artists/) returned HTTP 200 and 100 rows, each containing `artist_mbid`, `name`, `comment`, `type`, `gender`, `score`, and `reference_mbid`. The older [official example](https://musicbrainz.wordpress.com/2023/08/28/gsoc-23-artist-similarity-graph/) uses `artist_mbid`, but the current endpoint requires `artist_mbids`. The tested algorithm was `session_based_days_7500_session_300_contribution_5_threshold_10_limit_100_filter_True_skip_30`. The [implementation](https://github.com/metabrainz/listenbrainz-server/blob/master/listenbrainz_spark/similarity/artist.py) describes listener-session-based co-occurrence; its scores are not acoustic measurements or proof of collaboration.

Coverage is **1/15 queried**, so no general availability or representativeness can be inferred. An offline precomputed neighbour list looks technically possible without raw listens, subject to multi-artist coverage, bias, refresh cadence and privacy checks. ListenBrainz's user listen data is described as CC0, but the precise redistribution terms for these generated API results have not been verified; resolve this before publishing them. The responses contain artist and recording identifiers, not individual listening histories. MHLD+ remains non-commercial and is unsuitable as an assumed freely redistributable source. No large archive was downloaded.

### What the acquired data supports today

| Experience | Evidence and limitation |
| --- | --- |
| Artist Galaxy | Taylor's 42 typed artist relationships can seed an exploratory graph, but edge types require filtering and the other 14 artists lack comparable data. |
| Artist Explorer | One confirmed artist record and a partial release-group page support a prototype card; the discography is incomplete. |
| Six Degrees | Not validated: no pilot-wide credit graph or path coverage was acquired. |
| Musical DNA | Not validated: no consistent multi-artist feature set or acoustic data was acquired. ListenBrainz similarity is audience-based. |
| Discover | The Taylor sample demonstrates audience-based neighbours, but 15-artist coverage and redistribution remain unverified. |

Resume later with the same bounded cached client, review candidate identities against official artist pages, paginate all release groups with artist credits, and acquire evidence-bearing recording/release relationships. Query similarity for the 15 verified IDs, document response dates, check licence terms, and measure missingness before proposing expansion. The present script searches only; it does not yet implement this full pipeline.

## Earlier attempt (superseded by the retry above)

The initial pilot was blocked by HTTP 503 responses before any identities or metadata were acquired. The retry above records the subsequent partial recovery and current measurements.

The proposed seed list is in `data/core_artists.txt`. It requires deduplication and review before use. `scripts/acquire.py` uses Python's standard library, pauses between requests, caches successful search responses and retries failures. Supply a real contact with `python3 scripts/acquire.py --contact 'your contact email or URL'`. Search results are candidates, not verified identity matches. The script currently retrieves search candidates only; metadata, release-group pagination, relationships and validation remain to be implemented after access works.

## Earlier assessment of lightweight audience signals

[ListenBrainz Labs similar-artists](https://github.com/metabrainz/listenbrainz-server/blob/master/listenbrainz/labs_api/labs/api/similar_artists.py) implements precomputed artist similarity for MBIDs and exposes algorithm selection. The [ListenBrainz similarity implementation](https://github.com/metabrainz/listenbrainz-server/blob/master/listenbrainz_spark/similarity/artist.py) describes session-based listening similarity. The [LB Radio API](https://listenbrainz.readthedocs.io/en/latest/users/api/core.html) documents an artist endpoint returning similar artist and recording MBIDs with aggregate listen counts. These offer a potentially small audience-based source, but current endpoint availability, seed coverage, exact algorithm provenance and redistribution terms for the generated outputs remain unverified. ListenBrainz states that user listen data is CC0; that statement alone does not establish the licence of every derived API output. No listening histories or individual identifiers should be published. MHLD+ is non-commercial and its redistribution terms need separate verification; it is not recommended.

Audience co-listening similarity, MusicBrainz collaboration/credit relationships and metadata similarity measure different things. Keep them separate and label their source and method. Coverage for all five features remains unmeasured until pilot data can be collected and reviewed.

## Next validation steps

Resolve and manually review 10–15 artist identities, including ambiguous names; fetch paginated release groups and relevant relationships; compare against a hand-reviewed reference sample; report numerator/denominator for matching and coverage. Test ListenBrainz responses for the same MBIDs, their licence and missingness. Only then estimate full-catalog request count, time and storage and decide whether to expand.
