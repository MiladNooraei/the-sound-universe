# Genre and recording enrichment report

Snapshot: 28 December 2026. The frozen artist catalogue was not expanded. This run adds Wikidata genre statements to the existing MusicBrainz-derived core export and evaluates small offline similarity baselines. It does not add acoustic, popularity or listener data.

## Results

| Measure | Result |
| --- | ---: |
| Existing artists | 890: 137 core, 753 peripheral |
| Core artists with exactly one Wikidata item matched by MusicBrainz artist ID (P434) | 137 / 137 |
| Core artists with at least one genre statement (P136) | 137 / 137 |
| Peripheral artists with exactly one item matched | 631 / 753 |
| Peripheral artists with at least one genre statement | 559 / 753 |
| Peripheral artists with no returned item | 121 / 753 |
| Peripheral artists with multiple returned items | 1 / 753 (Tony Bennett; excluded pending review) |
| Unique genre item IDs on core artists | 166 |
| Genre statements with no English label across all artists | 4; item ID retained, label explicitly null |
| New recording co-credit edges | 0 |
| Recording co-credit edges retained | 5 |

Genre coverage counts artists with at least one returned item ID, not necessarily a complete genre profile. Genre and subgenre claims use the same P136 property; Wikidata genre item IDs are preserved rather than inventing a genre hierarchy. Normalization applies Unicode NFKC, case folding and whitespace normalization to English labels. It does not merge distinct Wikidata items or infer a parent/subgenre relationship. Original labels, item IDs, source artist item, P136 and retrieval time are retained. Genres may be broad, incomplete, subjective, inconsistent or change upstream. An absent statement is not a negative genre claim.

Every core match used an existing reviewed MusicBrainz artist MBID rather than a name search. A separate English Wikidata label/alias check against local display names found **112 exact normalized matches**, **12 items with no English label or aliases returned**, and **13 name differences**. Differences include `Billie Eilish` versus the returned `Billie Eillish`, `JAŸ-Z` versus `Jay-Z`, and `Childish Gambino` versus `Donald Glover`; some difference cases returned aliases but no English label. These are review flags, not proof of wrong identities. Matching IDs and label checks are not a manual verification of every Wikidata claim. Genre statements on one-to-one ID matches are exported with these flags; ambiguous peripheral identities get no exported genres. The P434 match and claim sources can be inspected in the locally cached query results.

## Recording acquisition and network

The new targeted workflow selects previously unrepresented pairs of core artists credited on eligible singles, browses releases, selects an `Official` release, and requests its recordings and a recording's artist credits/relationships. It excludes obvious remix titles and keeps recording co-credits distinct from release-group co-credits and group membership. It uses the existing cache, a 2.5-second minimum request interval and at most two attempts per request. The workflow stops after three independent failed targets; saved successful responses remain reusable.

MusicBrainz was unstable. `2U` failed with HTTP 503 and a timeout; a `Deja Vu` attempt was interrupted while connecting. A subsequent short-timeout pass hit timeouts for `Don't Go` and 503s for `Jodeci Freestyle`. For `Know Bout Me`, the release-group browse succeeded and was cached, but the selected official-release lookup failed with 503 and a TLS timeout. No new recording lookup was obtained. The target singles and failed pages remain pending; do not infer that the songs or collaborations do not exist. This was a service/connectivity limitation, not a completed recording acquisition.

The existing network therefore remains **1,479 typed edges**: 1,407 release-group co-credits, 67 group memberships, and 5 recording co-credits. It has 30 connected components; the largest contains 858 / 890 nodes. Release-group co-credits are not proof of a shared recording performance; recording co-credits document a shared recording credit but do not establish individual roles. Membership is a separate relationship. Compilation filters and source evidence remain intact. The network includes unverified release-group credits and inherits the existing sampling bias.

## Similarity evaluation

The reproducible [evaluation](../scripts/evaluate_enrichment.py) ranks other core artists with three simple, separate signals. The [results](../data/processed/core/similarity_evaluation.json) include examples and exact scores.

1. **Genre:** Jaccard overlap of Wikidata genre item IDs.
2. **Network:** Jaccard overlap of distinct graph-neighbor MBIDs, using all existing typed edges, including unverified release-group co-credits. It measures shared network neighbors, not direct collaboration, audience overlap or acoustic sound.
3. **Hybrid:** equal mean of genre and network Jaccard where both signals are available. It does not substitute zero for a missing genre set or empty network neighborhood; it is an illustrative baseline, not a fitted model.

Genre produced at least one positive-scoring core candidate for **137 / 137** seeds; network produced one for **107 / 137**, and the hybrid for **109 / 137**. The hybrid count can exceed the network count because a nonempty network can yield a valid zero overlap for a pair while its genre score is positive. For the 107 artists with nonempty positive genre and network rankings, the average overlap of their top-five lists was **0.27 artists**, a descriptive disagreement measure, not a relevance or accuracy score. Ties are ordered by name, so coarse genre sets can generate arbitrary-looking rankings. A single broad shared `pop` statement can yield a perfect genre score; it is not evidence of identical sound. The hybrid's equal weights are arbitrary and genre often dominates. No editorial ground truth, held-out relevance labels, acoustic features or listening data were available, so none of these methods is validated as a quality recommender.

For a future usable Discover feature, start with genre overlap and a separate evidence-backed graph-neighbor explanation; downweight ubiquitous genres, diversify candidates and review examples before selecting or tuning a hybrid. For artists without a network neighborhood, fall back to genre-only suggestions and label the reason. Do not label metadata or graph similarity as audience similarity.

## Readiness of the five experiences

| Experience | Readiness | What is supported and what remains |
| --- | --- | --- |
| Artist Galaxy | **Partially Ready** | The existing graph and sourced genre filters support a prototype. Many edges are release-group credits of unverified status; lightweight peripheral identities need review and network coverage is uneven. |
| Artist Explorer | **Partially Ready** | Genre claims can enrich all core cards. Only 53 / 137 core profiles and 47 complete release-group browse sequences were previously acquired; dates, release status and missing tracklists need honest labels. |
| Six Degrees of Music | **Partially Ready** | Typed, source-linked paths are possible; recording-only coverage remains five edges. Missing paths are not proof of no relationship, and group membership/release-level credits must be shown distinctly. |
| Musical DNA | **Partially Ready, for a metadata-only version** | Genre, release-era and connection comparisons are now possible. There are no validated acoustic measurements, mood/energy scores or taste histories; an acoustic DNA experience remains **Not Ready**. |
| Discover | **Partially Ready** | Offline genre and graph baselines have measurable coverage and explanations. Candidate relevance, genre weighting, tie handling and diversity require editorial evaluation; there is no cleared audience-similarity source. |

## Reproduction and validation

After network access is authorized, run `python3 scripts/enrich.py --contact <contact-url-or-email> --peripherals 753` to resume Wikidata batches; successful cached responses are reused. Run `python3 scripts/build_core.py` followed by `python3 scripts/enrich.py --contact <contact> --skip-genres --validate-identities` to acquire core English identity labels, then rebuild again. Optional targeted recording attempts use `--skip-genres --recordings 12 --timeout 10`. The MusicBrainz service should be retried only when healthy. The script accepts `--skip-title` for known failed targets. Targeted recording completion remains subject to source availability and response contents.

Then run `python3 scripts/build_core.py`, `python3 scripts/evaluate_enrichment.py`, and `python3 scripts/validate_enrichment.py`. The final checks passed for unique artist and release IDs, graph endpoints, source-bearing edge evidence, genre provenance and exclusion of ListenBrainz Labs URLs from processed JSON. The scripts also passed Python compilation. These automated checks do not certify the correctness of every external claim or prove the absence of every conceivable restricted value; the builder only reads MusicBrainz core responses and Wikidata genre/identity data.

Wikidata structured data is [CC0](https://www.wikidata.org/wiki/Wikidata:Licensing); MusicBrainz core data is [CC0](https://musicbrainz.org/doc/MusicBrainz_Database). No MusicBrainz supplementary tags/genres were imported. ListenBrainz derived results remain excluded pending verified redistribution terms, and individual listening histories are not exported. The additional Wikidata query/identity cache uses approximately **1.1 MiB** locally; the complete processed core directory is approximately **4.2 MiB**, including audit and evaluation files. No large archive was downloaded. The previous [readiness audit](data_readiness_audit.md) is a historical pre-enrichment snapshot.
