# The Sound Universe — data readiness audit

**Snapshot:** local `data/processed/core/` and `data/cache/pilot/`, audited 28 December 2026. This is a local, read-only assessment of the existing data and scripts; no external requests or downloads were made. Counts describe this snapshot, not the global MusicBrainz catalogue. The project is suitable for a **limited, clearly labeled frontend prototype**, but not yet for a complete 137-artist launch.

## Executive assessment

The strongest existing asset is an MBID-keyed network with source-linked release credits and group memberships. It can power a compelling exploration prototype with an honest explanation for each link. The main gaps are uneven core profiles, a large proportion of release groups whose official status is unverified, and very limited recording-level and audio data. There are no processed genres, listening-derived features, images or popularity measurements.

| Experience | Readiness | Reason |
| --- | --- | --- |
| Artist Galaxy | **Partially Ready** | A connected, typed, evidence-backed graph exists; many core profiles and peripheral identities are thin, and most co-credits depend on unverified release groups. |
| Artist Explorer | **Partially Ready** | All core artists have names and IDs, and some have profiles and release groups. Only 53/137 have acquired profiles; dates and official status need careful labeling. |
| Six Degrees of Music | **Partially Ready** | Shortest paths are computable on the stored graph. Paths mix relationship types unless constrained; release-group co-credit is not necessarily a recording collaboration, and missing paths are not proof of no real connection. |
| Musical DNA | **Not Ready** | The snapshot has no acoustic measurements, processed genre vectors or user taste history. A narrower **connection-based comparison** can be prototyped, but cannot honestly be presented as acoustic DNA. |
| Discover | **Partially Ready** | Explainable graph-neighbor suggestions are possible offline. Coverage, accuracy and diversity need review; no validated audience-based, acoustic or personalized recommender exists. |

These classifications refer to the intended user-facing feature, not whether a developer can draw a mockup. A smaller experience can be built from the available subset once the required labeling and acceptance checks below are in place.

## 1. Artist coverage

| Measure | Local result | Interpretation |
| --- | ---: | --- |
| Artist nodes | **890** | 137 core and 753 frozen peripheral candidates. The peripheral set is not a fully reviewed catalogue. |
| Reviewed core identity IDs | **137 / 137** | Each seed has a distinct MBID and recorded MusicBrainz artist-page source; this is an identity registry, not proof of complete metadata. |
| Acquired core profiles | **53 / 137 (39%)** | An acquired profile means a cached direct artist response exists. **84** core profiles are missing. |
| Peripheral full profiles | **0 / 753** | Peripheral cards are lightweight name/ID entries; most have a type, not full biographies or discographies. |
| Core artists with complete requested release-group browse pages | **47 / 137 (34%)** | **90** are incomplete or unacquired. “Complete” means the cached requested pages reached the reported count, not that the underlying catalogue is complete or current. |
| Core artists credited on at least one included release group | **107 / 137** | Some credits come from another artist's browse response. This does not mean that all 107 have complete discographies or acquired profiles. |
| Core artists credited on at least one group with official-release evidence | **20 / 137** | The positive official-status search was partial. This count understates actual official discography coverage. |

Every processed artist has a name and MBID. Among core artists, **53** have a type, country and life-span object; **52** have a nonempty life-span beginning date. A missing country, date or other value is **unknown**, not evidence that it does not exist. Among peripheral nodes, **740 / 753** have a type; none has a processed country or life-span field. These figures describe the exported fields, not all information available upstream.

The processed artist files contain no aliases or genres. The local cache does contain aliases in **52 of the 53** cached direct-artist responses, but the current build does not export them. They can be considered for a later CC0-only normalization step with provenance; do not equate cached fields with already deployable fields. There are no processed artist photographs, biographies, popularity scores or external social links.

## 2. Releases, songs and attributes

The included, deduplicated dataset has **3,817 release groups**, not 3,817 individual songs or releases:

| Primary type | Groups | With a first-release date |
| --- | ---: | ---: |
| Album | 456 | 441 |
| Single | 3,192 | 3,175 |
| EP | 169 | 167 |
| **Total** | **3,817** | **3,783** |

All 3,817 groups have a nonempty normalized artist-credit list; **34** lack a first-release date. Dates are MusicBrainz first-release dates for the group and may be year-only or otherwise incomplete; they are not necessarily the date of a particular edition. **174** groups have positive evidence that at least one release in the group is official; **3,643** remain `unverified`. An official edition does not make every version in its group official. Do not label unverified groups as bootlegs or as confirmed official releases.

The build separately records **3,061 excluded groups** with source and reason. It excludes Various Artists credits and secondary types such as compilation, live and remix. This is useful but not a complete content classifier: **60 included titles contain “remix” while their secondary types do not include `Remix`**. That is a review flag, not proof that every one is incorrectly classified. Soundtrack-tagged items can remain. A single can contain multiple tracks, a release group can represent many editions, and neither implies a unique canonical song.

There are **five distinct cached MusicBrainz recording responses**: “Rain on Me,” “Monster,” “One Kiss,” “10,000 Hours,” and “Stuck with U.” They support the five recording-credit edges, but the core output does not contain a general song/track catalogue, audio features, playback or comprehensive tracklists. Recording artist credits and relationships are not the same as a complete inventory of every performer or producer. No audio files or lyrics are present or needed for the current prototype.

## 3. Network quality and connectivity

The graph has **1,479 typed edges**: 1,407 `release_group_co_credit`, 67 `group_membership`, and 5 `recording_co_credit`. Distinct edge types may connect the same pair, so these correspond to **1,472 unique undirected artist pairs**. All edges have at least one source URL in their evidence, and all endpoints resolve to a node in this snapshot. Source links make a claim inspectable; they do not independently certify the full graph or the accuracy of each credit.

- A **release-group co-credit** means the artists are named in a shared group-level artist credit. It does not prove they performed on the same recording, and its release status may be unverified.
- A **recording co-credit** means artists are credited together on a particular MusicBrainz recording. It is stronger evidence of a shared recording credit, but does not by itself assign vocal, production or other roles.
- **Group membership** means a MusicBrainz `member of band` relationship. It is a different kind of connection, with source/direction and dates where available.
- Other artist relations, including personal or non-musical relationships, are not automatically exported as collaboration edges.

Of the 1,407 release-group co-credit edges, **90** have at least one evidence item linked to a group with positive official-release evidence; **1,317** have only unverified release-group evidence. The five recording co-credit edges are based on a tiny, selected sample. The underlying [acquisition report](data_acquisition_report.md) documents a small manual review; the entire graph has not been manually validated.

Using all three edge types, the graph has **30 connected components**; the largest contains **858 / 890 nodes**, including **108 / 137 core artists**. There are **28 isolated nodes**, all core artists. These numbers include unverified co-credits and lightweight peripheral candidates. The 137-node **core-only induced graph** has 233 unique artist pairs, 34 components, a largest component of 103 and 32 isolates. If unverified-only release-group edges are excluded while recording co-credits and memberships remain, the full graph has 157 unique pairs and a largest component of 101. These are different policies, not competing claims about the real music world.

Degrees are biased by the breadth and completeness of an artist's browsed credits, duplicate-looking editions and the choice of edge types. In this snapshot the highest core degree is Ye (109), followed by Drake (79), Nicki Minaj (72), Travis Scott (70), Kendrick Lamar (67) and Calvin Harris (61), counting unique neighbors across all edge types. Do not present degree as popularity, influence, collaboration count or quality. A connection to a group member is not automatically a direct collaboration with every other group member.

## 4. Quality and licensing

- **Identity:** the core registry and processed artist list have no duplicate MBIDs; included release groups also have no duplicate MBIDs. MBIDs are the correct primary keys. Artist names can change, be ambiguous or appear under a performance-name entity; retain display aliases and review redirects rather than joining by name alone.
- **Coverage bias:** cached direct profiles and browse pages favor the artists already acquired. A missing profile, edge, date or path is unknown. 142 credited artist IDs in included release groups are outside the current graph, reflecting its deliberately frozen peripheral set; do not silently replace them or create inferred links.
- **Credit semantics:** compilation exclusions reduce misleading links, but imperfect upstream type labels and the 60 remix-title flags warrant sampling. A release-level shared credit may reflect a remix or other relationship rather than shared performance. Keep typed evidence and apply an explicit edge policy.
- **Temporal reproducibility:** request URLs and retrieval timestamps exist in the local cache sidecars. The compact export has source URLs but does not consistently expose per-record snapshot dates. Cached paginated results may span different retrieval times and change upstream; a later refreshed snapshot needs a manifest and completeness checks.
- **MusicBrainz licensing:** factual core metadata and relationships are documented as [CC0](https://musicbrainz.org/doc/MusicBrainz_Database); MusicBrainz supplementary annotations, tags, genres and ratings are [CC BY-NC-SA 3.0](https://musicbrainz.org/doc/Development/JSON_Data_Dumps). The current core build deliberately does not export those supplementary fields. Review provenance and obligations before incorporating them, especially if the site's commercial status is undecided.
- **ListenBrainz:** local cached derived similarity and radio results have not been cleared for redistribution. They are excluded from `data/processed/core/`. CC0 for raw ListenBrainz listening data does not by itself establish the licence of every derived endpoint response. Never publish individual listener IDs, histories or timestamps.
- **Media:** MusicBrainz metadata is not a licence to redistribute music, artist photographs, artwork or lyrics. Provide visuals only with independently checked rights, or use original non-infringing visual assets.

The six core JSON files total approximately **3.71 MB uncompressed**, including the excluded-groups audit file; not every file needs to be shipped to a static site. No browser-side backend is required for this snapshot.

## 5. Practical feature design and methods

### Artist Galaxy — Partially Ready

Use existing MBIDs as nodes and typed, evidence-backed edges. Start with a focused subset, neighborhood expansion and edge-type filters; precompute a layout and fall back to a searchable 2D/list view. Display connection type, evidence and unverified status. Basic degree, connected components and community detection can help layout or navigation, but any clusters reflect the sampled graph and acquisition bias, not objective musical genres. Avoid loading or labeling every node as a fully reviewed profile.

**Essential before a broader launch:** fill or explicitly design around missing core profiles; review high-degree nodes, membership types, peripheral candidates and unverified/remix links. **Optional:** richer artist imagery and animation.

### Artist Explorer — Partially Ready

Show name, MBID, available type/country and a curated selection of albums, singles and EPs with first-release dates and source links. Separate positive official evidence from unverified groups, label incomplete discographies, and show missing data rather than fabricating it. `release_groups.json` is a starting point, not a tracklist or complete discography.

**Essential:** a clear incomplete-profile state for 84 missing profiles and incomplete release groups, plus an editorial rule for selecting representative releases. **Optional:** normalize permitted cached aliases, add independently licensed imagery, and enrich descriptions.

### Six Degrees of Music — Partially Ready

Run breadth-first search on an explicitly selected unweighted edge policy; show each hop and its evidence. Offer separate modes such as “recording credits,” “release credits,” and “include group membership.” A weighted path can be considered later only after defining and testing weights; do not call an arbitrary weighted score a factual degree of collaboration. “No path in this dataset” is a valid result. The recording-only network is especially sparse: five unique pairs across the current graph.

**Essential:** define eligible edge types and validate example paths, including compilation/remix false positives and unverified releases. **Optional:** recording-level role evidence for stronger path explanations.

### Musical DNA — Not Ready

There are no tempo, key, timbre, audio embeddings, genre vectors or listening-history features in the deployable dataset. Do not fabricate radar-chart dimensions or describe network proximity as sound. A **connection profile** could compare shared collaborators, group memberships and release-era distributions where enough evidence exists. Label each dimension and show its missingness; it is an editorial/network view, not a measurement of musical sound or personal taste.

**Essential for an acoustic DNA feature:** a legally usable, adequately covered and validated recording-level acoustic source, plus a clear artist-aggregation method. **Optional for the narrower connection profile:** a small set of independently curated, licensed descriptors.

### Discover — Partially Ready

Start with an offline, explainable baseline: rank direct co-credit or membership neighbors, then optionally use **Jaccard similarity** of distinct, eligible neighbor sets or a weighted shared-neighbor score. Weight recording co-credits separately from release-group credits and memberships; optionally downweight ubiquitous hubs, require evidence, remove the seed artist and deduplicate by MBID. Missing/empty neighborhoods need a labeled fallback such as curated selections, not an invented score. For a user-selected set of artists, aggregate these known connection scores locally in the browser; do not imply collaborative filtering or listening-based personalization.

Evaluate a small hand-reviewed set for relevance, explanation accuracy, duplicate artists, artist diversity and coverage. No offline ground-truth recommendation benchmark was acquired. **Essential:** review candidate and edge quality and define the recommendation policy. **Optional:** licensed, privacy-safe audience aggregates or validated acoustic features after a separate coverage/licence review.

## 6. Essential gaps and realistic sources

| Priority | Gap | Practical next step / source |
| --- | --- | --- |
| Essential | 84 core profiles and 90 incomplete browse sequences | Resume the existing cached, rate-limited [MusicBrainz API](https://musicbrainz.org/doc/MusicBrainz_API) workflow when the service is healthy; preserve per-artist pending state. No global dump is required. |
| Essential | Relationship and release trust | Review high-impact core/core edges, sample remix-title flags, and surface unverified release status. Use existing MusicBrainz evidence before adding more data. |
| Essential | Provenance and static export contract | Add source snapshot dates/manifest and validation for missing IDs, duplicate IDs, field licences, typed edge evidence and no listening identifiers before publication. |
| Essential | A defensible “DNA” definition | Decide whether to ship a labeled network comparison or defer acoustic DNA until an appropriate source is verified. |
| Optional | More genuine recording-level evidence | Use a small, representative set of official single releases and targeted MusicBrainz recording lookups, as demonstrated in the acquisition report; do not scan every recording. |
| Optional | Extra factual background | Evaluate [Wikidata](https://www.wikidata.org/) structured facts by identifier and provenance; factual structured data is CC0, but coverage, matching and individual external media/text rights must be checked before use. |
| Optional | Acoustic measurements | The existing feasibility report identifies [AcousticBrainz](https://acousticbrainz.org/) as CC0 and recording-MBID keyed, but collection stopped in 2022 and source quality/coverage are uneven. Test a small sample and its availability before using it; do not rely on inferred mood/genre as truth. |
| Optional | Audience-based discovery | Evaluate a suitable aggregate source and its exact output licence and bias separately. Existing ListenBrainz derived results are not cleared; do not publish them or raw personal histories. |

No alternative source has been newly queried in this audit. Existing documented source statements should be rechecked at acquisition/publication time, and any project-specific licence decision remains open.

## Recommended next steps

1. Approve a small prototype scope: Galaxy, Explorer and connection-based discovery on the current snapshot, with typed evidence, explicit missingness and a static fallback. Defer acoustic DNA.
2. When MusicBrainz is healthy, resume missing core profiles and browse pages in small cached batches, then regenerate a dated snapshot. Avoid another exhaustive status-search campaign.
3. Manually review a representative sample of high-degree links, core/core paths, unofficial/unverified items and the 60 remix-title flags. Establish a simple edge policy for Six Degrees.
4. Define the export manifest and field-level licence rules; keep ListenBrainz-derived responses and personal listening information out of publishable assets.
5. Validate an explainable graph-neighbor baseline with a small editorial test set before calling it a recommendation system.
