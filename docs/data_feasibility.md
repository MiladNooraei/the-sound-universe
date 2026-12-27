# The Sound Universe — Phase 1 data feasibility audit

**Audit date:** 28 December 2026 (Australia/Melbourne)  
**Decision:** feasible without a permanent backend or any global-scale download. Start with a small, versioned, hand-curated catalogue obtained from the MusicBrainz web service. Do **not** download the MusicBrainz PostgreSQL dump, ListenBrainz dump, or AcousticBrainz bulk dumps for the initial product.

## Executive recommendation

The smallest reliable Phase 1 data combination is:

1. A maintained `core_artists` seed list (100–150 MusicBrainz artist IDs, MBIDs).
2. Targeted [MusicBrainz Web Service](https://musicbrainz.org/doc/MusicBrainz_API) responses for those artists: artist identity/aliases, release groups/releases, recordings, and artist/recording/release relationships. Throttle and cache every response; build the final static JSON at development time.
3. A deliberately curated collaboration/credit edge list derived from those responses, with source MBIDs and relationship types retained.
4. Optional: a small, public aggregate-popularity/recommendation table produced offline from **aggregated** ListenBrainz outputs only if a suitable official aggregate export/API is identified and its schema/licence are checked at acquisition time. It must contain no listener names, user IDs, timestamps, or individual listens.

This supports profiles, discographies, relationship views, collaboration paths and explainable recommendations. It avoids publishing personal listening data and keeps a GitHub Pages bundle small. The 2 GiB Canonical MusicBrainz archive may be useful later for robust record-level deduplication; it is not a prerequisite for the first release. AcousticBrainz is a stale, optional enrichment source rather than a product dependency.

## Local capacity and implications

| Check | Observed | Implication |
| --- | --- | --- |
| Workspace free storage | **285 GiB** of 460 GiB | Enough for selected temporary work, but not a safe plan for multiple global dumps plus extraction/database overhead. |
| CPU architecture | Apple Silicon (`arm64`) | Modern local tooling should work, but native compatibility must be checked per tool. |
| RAM / logical CPU count | Not observable: this managed environment denied `sysctl` queries | Do not make memory-dependent import promises; test incrementally on the actual developer machine before any 2+ GiB extraction. |

No large archive was downloaded. Two tiny MusicBrainz artist-search requests were attempted with a descriptive User-Agent and one-second spacing, but the service returned its documented transient “web server is currently busy” error. This is not evidence that the artists are absent. It demonstrates why acquisition must be retryable, rate-limited and cached. Representative matching should be repeated before data freeze for Taylor Swift, Dua Lipa, Ariana Grande, Drake, NF and One Direction, recording the selected MBID plus a disambiguation note.

## Source-by-source findings

### 1. MusicBrainz core PostgreSQL data

**Official download:** [MetaBrainz download index](https://metabrainz.org/datasets/download) → `https://data.metabrainz.org/pub/musicbrainz/data/fullexport/`. The current audit listing dated 26 Dec 2026 showed `mbdump.tar.bz2` at **7 GiB compressed** and `mbdump-derived.tar.bz2` at **516 MiB compressed**. The complete edit history was **16 GiB compressed** and is out of scope. Files are PostgreSQL-oriented table dumps, not a convenient static-site input. MetaBrainz recommends importing them with PostgreSQL/MusicBrainz tooling rather than attempting a custom import.

**Content and coverage:** global, community-maintained metadata for artists, artist credits, release groups, releases, media/tracks, recordings, works, labels, areas, URLs and typed relationships; it also contains historic edits in the separate edit archive. It is excellent canonical metadata but far broader than the proposed catalogue.

**Licence:** core factual data is [CC0](https://creativecommons.org/publicdomain/zero/1.0/). Supplementary data, including user tags, ratings, genres and annotations, is [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/). Do not copy the latter into a potentially commercial GitHub Pages project without accepting attribution, non-commercial and share-alike obligations. Keep per-field provenance/licence flags.

**ID compatibility:** native UUID MBIDs identify artists, recordings, releases, release groups and works. Relationship tables join those IDs. This is the best identity spine for the project.

**Feasibility:** technically possible on available disk, but an extracted PostgreSQL database plus indexes and temporary files have not been sized and could consume substantially more than the compressed 7.5 GiB. It creates unnecessary operational complexity for 100–150 artists. **Reject for Phase 1.** If later approved, import only on a machine with generous headroom and use the derived dump only when its restricted fields are truly needed.

### 2. MusicBrainz JSON dumps

**Official download:** `https://data.metabrainz.org/pub/musicbrainz/data/json-dumps/` (also indexed from the [MusicBrainz JSON dump documentation](https://musicbrainz.org/doc/Development/JSON_Data_Dumps)). Archives are separate `tar.xz` JSONL files by entity type: Area, Artist, Event, Instrument, Label, Place, Recording, Release Group, Release, Series and Work. They update twice weekly. The documentation warns that release-type files can be several GiB and that recording dumps include standalone recordings only; many recordings live inside release records.

**Fields / historical coverage:** each line resembles a web-service entity and can include aliases, annotations, genres, ratings, tags and most relationships. It is a current snapshot, not full edit history. Two relationship edge cases are documented: work links attached to releases/recordings require the work data; recordings on exceptionally large releases can require finding the other relationship endpoint.

**Licence and IDs:** same MBID system and the same mixed licence issue as above. Most content is CC0; annotations, genres, ratings and tags are CC BY-NC-SA 3.0.

**Feasibility:** easier than PostgreSQL for streaming filters, but still requires scanning global archives to find a tiny artist population, and denormalisation duplicates data. **Fallback only:** download a single relevant entity archive only if reproducible offline completeness is more valuable than API-based targeted extraction. Stream it (`xzcat`/iterator), filter by selected MBIDs, and delete the archive after generating a small derived artefact if policy permits.

### 3. Targeted MusicBrainz Web Service (recommended acquisition mechanism)

**Official access:** [Web Service documentation](https://musicbrainz.org/doc/MusicBrainz_API) and [search API](https://musicbrainz.org/doc/MusicBrainz_API/Search). Search returns JSON or XML and accepts artist, recording, release, release-group and related entity queries. Entity lookup with `inc=` can request related data. Respect MusicBrainz’s rate-limit/user-agent guidance; cache, retry exponential-backoff failures, and avoid an interactive browser calling the service directly.

**Why it fits:** resolve a hand-vetted seed list once, fetch only required entities and relationship edges, review ambiguous names, then save a compact versioned snapshot committed to the website repository. It has native MBIDs and current global/historical catalogue coverage without copying global data.

**Known limits:** results change as community metadata changes; relationships and credits are incomplete for some artists/releases; a search name is not an identity. Store source URL, retrieval timestamp, MBID, chosen candidate rationale and raw-response checksum. Never silently match by display name alone.

### 4. ListenBrainz listening data

**Official download:** [ListenBrainz data page](https://listenbrainz.org/data/) and `https://data.metabrainz.org/pub/musicbrainz/listenbrainz/fullexport/`; daily incrementals are at `/incremental/`. Full exports arrive about twice monthly; incrementals are daily. The current 15 Dec 2026 listing contains:

| Archive | Compressed size |
| --- | ---: |
| full listens PostgreSQL dump (`.tar.zst`) | **107 GiB** |
| Spark-oriented full dump (`.tar`) | **111 GiB** |
| statistics dump (`.tar.zst`) | **18 GiB** |

**Content / coverage:** timestamped user listening events, associated metadata/MBIDs where available, plus application data. MetaBrainz describes hundreds of millions of listens. It is powerful for collaborative filtering and popularity trends, but matching is not universal: external scrobbles may lack reliable MBIDs or carry noisy track/artist strings.

**Licence and privacy:** ListenBrainz says user listen data and text are [CC0](https://creativecommons.org/publicdomain/zero/1.0/), and the dump summary lists CC0. That licence does not remove the project’s privacy constraint: do not publish listener identifiers, account names, raw timestamps or reconstructable individual histories. A static site makes removal/revocation especially difficult.

**Feasibility:** raw full data is **not recommended**. Although 107 GiB compressed technically fits today, extraction plus database/index/scratch space is unknown and risks exhausting the 285 GiB free volume. Incrementals cannot substitute for a baseline. The 18 GiB statistics archive is still disproportionate and its fields need inspection before approval. **Use no raw ListenBrainz data in Phase 1.** Later, only use documented public aggregate outputs after schema/privacy review, or compute artist-level aggregates offline and release only thresholded, non-identifying results.

### 5. Canonical MusicBrainz derived data

**Official download:** `https://data.metabrainz.org/pub/musicbrainz/canonical_data/`, documented at [MetaBrainz Derived Dumps](https://metabrainz.org/datasets/derived-dumps). The audit listing dated 17 Dec 2026 exposed `musicbrainz-canonical-dump-20261217-080003.tar.zst`, **2 GiB compressed**.

**Format / fields / coverage:** zstd-compressed CSVs, updated on the 1st and 15th. It supplies artist, recording and release information plus mappings from many MusicBrainz release/recording versions to one representative canonical release/recording. It is specifically designed to reduce duplicate editions, reissues and alternate versions for matching/recommendation tasks.

**Licence and IDs:** CC0; uses MusicBrainz MBIDs, so it joins directly to targeted MusicBrainz responses and can normalize ListenBrainz-associated recording IDs.

**Feasibility:** **optional and reasonable later.** It is far smaller than the global core dump, but its extracted size is unmeasured and it still requires parsing all rows to create a small lookup. Obtain only after the MBID catalogue exists and only if duplicate recording/release variants materially distort recommendations or counts. Keep the filtered mappings, not the archive, in the site build.

### 6. Other MetaBrainz derived data: MHLD+

The [MHLD+ listing](https://metabrainz.org/datasets/derived-dumps) describes more than 27 billion Last.fm-derived timestamped listen logs, cleaned with canonical MusicBrainz data. It is zstd CSV and includes corrected artist/release/recording MBIDs, redirects and canonical recordings. However, it is explicitly **non-commercial only** (the source terms control), has no update cadence, and is much larger than this project needs. **Exclude it** from the recommended stack, including any static redistribution.

### 7. AcousticBrainz (optional only)

**Official access:** [downloads](https://acousticbrainz.org/download) and [data/API description](https://acousticbrainz.org/data). It is organised by MusicBrainz recording MBID and is CC0. It has low-level JSON (loudness, spectral shape/dynamics, rhythm/BPM, tonal/key/scale) and high-level inferred labels (mood, genre, vocal/music type). The public page reports 7,564,215 unique recording IDs and 29,460,584 total submissions, last updated 6 Jul 2022; the project ceased collection in 2022.

**Formats / size:** downloadable JSON dumps exist, with one or more submissions per recording. No current total compressed archive size was asserted in this audit, so do not budget from old estimates. Downloading it would be unnecessary for the selected artist set.

**Feasibility and caution:** it joins cleanly through recording MBID and could make “Musical DNA” more musical (tempo/key/timbre-derived vectors), but it is stale and the project itself warned that some model outputs did not work well enough for broad genre use. Use only targeted API lookups for already-selected recordings, cache the returned CC0 JSON, label it as historical/experimental, and gracefully omit missing recordings. It must not define artist genre or recommendation truth.

## Feature feasibility with the recommended minimum

| Feature | Feasible? | Data-backed first version |
| --- | --- | --- |
| Artist Galaxy | Yes | Curated artist nodes; typed MusicBrainz credit/relationship edges; edge weights based on verified shared credits and selected relationship types. A 3D graph should render a selected subgraph, not all extended nodes at once. |
| Artist Explorer | Yes | MBID, aliases, country/area where present, selected release groups/releases/recordings, collaborators and source links. Release completeness varies by artist. |
| Six Degrees of Music | Yes, bounded | Breadth-first path over the stored collaboration graph; show every edge’s credit/relationship evidence. Do not claim cultural influence unless MusicBrainz explicitly encodes that relationship. |
| Musical DNA | Yes, initially editorial/metadata-based | Transparent vector from genre/role/instrument/credit/network features that are legally safe to use. Present as “metadata DNA,” not audio science. Add targeted AcousticBrainz features only after coverage and quality checks. |
| Discover | Yes, modest | Explainable nearest-neighbour scoring from graph proximity, shared collaborators, release era and safely licensed metadata; optional privacy-safe aggregate popularity later. Avoid claiming personalised recommendations without user-provided local preferences. |

## Acquisition and build strategy

1. Create and review `data/seeds/core_artists.csv` with stable MBIDs, display name, inclusion rationale and human-reviewed disambiguation. Do not infer an MBID solely from a name.
2. Run a rate-limited, resumable fetch script outside the browser. Persist raw responses in a non-deployed cache; write a manifest with request URL, retrieval time, HTTP status, source version and SHA-256.
3. Normalise only needed entities to a small internal schema. Retain source MBIDs and relationship types; do not include raw API blobs in the deployed bundle.
4. Build `public/data/*.json` for the static site: core artist cards, selected canonical releases, collaboration edges, precomputed recommendations and an attribution/licence page. Set a size budget (for example, <= 15 MiB compressed total data) and trim extended data accordingly.
5. Run validation: uniqueness of MBIDs, no unresolved edge endpoint, no accidental individual ListenBrainz fields, no restricted MusicBrainz supplementary fields in commercial-facing artefacts, and manual review of high-degree/cross-artist edges.
6. Refresh deliberately (for example quarterly or per release), not at browser request time. Publish snapshot date and source links.

## Open issues before acquisition

- Decide whether the project may ever be commercial. If yes, exclude MusicBrainz tags/genres/ratings/annotations under CC BY-NC-SA 3.0 from deployed data unless the licensing decision is explicitly accepted; use CC0 core facts or independently curated labels instead.
- Define relationship-type policy: which credits form a collaboration edge, whether group membership is an edge, whether remixes/covers count, and how edge weight is explained.
- Establish an artist inclusion and removal policy; popularity, genre and “mainstream” labels need human governance.
- Confirm whether use of externally hosted cover art is desired. Cover Art Archive links/images have their own image rights and are not required for Phase 1.
- Re-test representative MBID resolution when MusicBrainz service load permits, then make the reviewed seed file the authoritative local identity registry.

## Sources and audit boundaries

Primary references: [MetaBrainz datasets](https://metabrainz.org/datasets), [download locations](https://metabrainz.org/datasets/download), [MusicBrainz database download documentation](https://musicbrainz.org/doc/MusicBrainz_Database/Download), [JSON dump documentation](https://musicbrainz.org/doc/Development/JSON_Data_Dumps), [canonical/MHLD+ documentation](https://metabrainz.org/datasets/derived-dumps), [ListenBrainz data downloads](https://listenbrainz.org/data/), and [AcousticBrainz overview](https://acousticbrainz.org/). Archive sizes are directory-listing observations on the audit date, not contractual guarantees. No claimed coverage rate, matching accuracy, recommendation quality, or audio-feature result was fabricated or measured.
