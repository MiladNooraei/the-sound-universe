# The Sound Universe — project scope

## Current status

Data acquisition is **concluded for this project snapshot**. The catalogue is frozen at **890 MusicBrainz artist IDs: 137 core and 753 peripheral**. The source and hashes are recorded in [frozen_manifest.json](../data/frozen_manifest.json). Any future refresh or expansion is a separate decision. The current phase is offline analytical modeling; no frontend or deployment has been built.

The [extraction report](musicbrainz_dump_extraction_report.md) documents the MusicBrainz core snapshot and Wikidata genre provenance. The source contains 10,409 release groups, 31,791 selected track rows and 4,472 typed edges. It includes all 137 core profiles, but not exhaustive peripheral discographies or all core guest appearances. One official edition per eligible core-credited group supplies selected tracklists. Release-group co-credit, recording co-credit and group membership are distinct claims. Some release groups lack positive official-status evidence; unknown is not unofficial.

## Product vision

A visually immersive, approachable static music-discovery site centered on mainstream English-language pop and adjacent R&B, hip-hop, alternative, indie and electronic music, with relevant international and historical artists. This is an exploratory lens, not a music encyclopedia, streaming service or objective ranking of artistic quality.

## Five experiences

- **Artist Galaxy:** visualize the frozen graph using precomputed layout positions and communities. Show connection type and source; support search, focus, filters, reduced motion and an accessible non-3D alternative. Model communities are graph groupings, not verified genres or artist communities.
- **Artist Explorer:** display available identity facts, genres, selected albums, singles, EPs and track credits with sources. Label incomplete profiles, partial dates, selected editions and unverified status.
- **Six Degrees:** shortest paths on an explicitly selected relationship policy, with evidence for every hop. A recording credit does not prove a particular performance role. A missing path is a limitation of the dataset.
- **Musical DNA:** an explainable comparison of genre overlap, observed release patterns and network characteristics. It is a metadata comparison, not an acoustic fingerprint or measurement of mood, personality or taste.
- **Discover:** precomputed genre, graph and hybrid recommendations with visible reasons and coverage. Local artist selections may support browser-only interaction; the site does not infer listening behavior or require a server.

## Data and licence boundaries

MusicBrainz core and Wikidata structured genre statements are CC0; source URLs and snapshot dates should remain inspectable. MusicBrainz supplementary tags, ratings, genres and annotations have separate restrictions and are excluded. Cached ListenBrainz derived output remains excluded because redistribution permissions were not established; never publish listening histories, listener identifiers or timestamps. The dataset contains no defensible acoustic features, streaming popularity or audience behavior. Artist photos, cover art, lyrics and recordings require independently established rights.

Missing data is unknown, not zero. Genres are community statements and may be broad, incomplete or contested. Degree, centrality and recommendation scores depend on the dataset and must not be labeled popularity, influence, quality or audience similarity. Release-group co-credits do not establish a shared recording; recording co-credits do not identify specific performer roles. Dates may be partial, and calculated earliest-known release-event dates are not guaranteed to match upstream first-release dates.

## Delivery boundaries

Generate compact static data with deterministic scripts, source evidence and explicit model versions. Prefer explainable heuristics over production ML infrastructure. Keep raw dumps, caches and staging databases out of Git and public assets. Load data in manageable pieces and test browser performance when frontend work is separately approved. No live backend, paid service, account, data acquisition, catalog expansion, frontend, commit, push or deployment is part of the current analytical phase.

Refer to [analytical methodology](analytical_modeling.md) and the [focused refinement](analytical_refinement.md) for model policies, numerical results, bias checks, lazy-loading instructions and known gaps. Do not present these models as independently validated recommendations until an editorial relevance review has occurred.
