# Discover methodology

Discover uses the existing frozen 890-artist catalog and the precomputed `hybrid_refined` recommendation lists in the lazy artist shards. It does not use listening histories, acoustic measurements or streaming popularity. Suggestions are experimental, not proven predictions of preference.

## Single-favorite model

The existing refined model is documented in [analytical refinement](../docs/analytical_refinement.md). Its hand-selected weights are:

- **Genre:** IDF-weighted genre overlap with labels present in at least 15% of artists discounted; it requires at least one shared non-broad genre. A sparse-label penalty reduces confidence in thin profiles.
- **Network:** requires a direct documented edge or at least two shared neighbors. It combines a 0.6 direct-edge indicator and 0.4 hub-discounted neighbor overlap, then discounts the candidate's degree. Eligible recording co-credits, official release-group co-credits and group memberships remain distinct.
- **Hybrid:** `0.55 × genre + 0.45 × network` when both components are positive. If only one is positive, `0.8 × that component` is used. These weights favor specific shared genres slightly while retaining connection evidence; they are heuristics, not trained or calibrated probabilities. Missing input is not described as a measured zero.
- **Diversity:** the existing model reranks candidates with a 0.08 genre-overlap penalty against earlier choices. It saves at most ten results per favorite, so their order is not necessarily descending raw hybrid score.

## Combining favorites

For one to five favorites, the interface joins their existing top-ten lists. A candidate gets `1 / (10 + rank)` for each favorite list in which it appears, with rank starting at one; these contributions are summed. This reciprocal-rank fusion combines already-diversified list positions instead of pretending model scores from different artists are calibrated. All selected favorites are excluded, candidates are deduplicated, and ties sort by artist name (case-insensitive English collation) then MBID. At most six are shown.

A candidate needs meaningful supporting evidence for at least one favorite, not support from multiple favorites. Contributions from additional favorites improve its aggregate rank. Only ten candidates per favorite are available, so a missing candidate is not treated as a measured zero or proof of no relationship. Artists with no eligible saved results are identified rather than assigned invented fallbacks.

Before ranking, genre IDs must resolve in the frozen dictionary and network evidence IDs must resolve to graph edges with the expected endpoints. At least one positive specific-genre or valid connection signal is required. The interface states a specific shared genre, a typed direct credit/membership, or a shared artist with two inspectable documented links. It does not turn release-group co-credits into claims about shared recordings or claim any specific performer role. Candidate genres can be missing independently of the recommendation evidence; missing profile loads offer retry.

## Limitations and validation

The weights, specificity threshold, diversity penalty and rank-fusion choices are design heuristics. Coverage and graph degree are uneven; some suggestions may be contributors or weak genre peers. In the existing small 30-pair held-out credit exercise, refined hybrid had 0/30 top-ten hits; this is neither a listening-relevance measure nor proof of quality. The representative review in the refinement report identifies questionable suggestions. Human relevance testing remains necessary. Photo credits use the independently documented Wikimedia Commons manifest.

Run `node scripts/test-discover.mjs` from `web/` after data preparation. It checks ranking, partial artist searches, the five-favorite limit, evidence gating, single-favorite support, selected-artist exclusions, duplicate lists, deterministic ties, and frozen-data examples, including an explicit empty result. The production build and existing graph, DNA, image and routing checks should also pass.
