# Focused analytical refinement

This refinement uses only the frozen 890-artist dataset and its existing MusicBrainz/Wikidata evidence. It adds interpretable, conservative recommendation options and separately loadable static assets. The original genre/network/hybrid baselines are retained in `data/analysis/recommendations.json` and documented in [analytical_modeling.md](analytical_modeling.md). No audio, audience behavior, popularity measures or new artists are introduced.

**Assessment:** the refined methods reduce connectivity skew and perform slightly better on a small genre-label exercise, at the cost of coverage. They **do not improve the small collaboration holdout** and still yield questionable suggestions. These remain experimental discovery aids, not proven recommendations. Empty results are preferable to claiming that a single broad label establishes a meaningful match.

## What changed

### Genre specificity

The baseline IDF-weighted Jaccard is retained for comparison. The refined genre score discounts labels appearing on at least 15% of the 890 frozen artists to 20% of their original IDF weight in the denominator, and requires at least one shared label below that frequency threshold. The broad labels identified by this dataset-specific rule are `pop music` (211 artists), `hip-hop` (198) and `contemporary r&b` (153). A shared broad label alone does not produce a refined genre recommendation. Remaining weighted overlap is discounted by `sqrt(min(label_count_a, 2) * min(label_count_b, 2)) / 2`, capped at 1, so two one-label profiles do not receive the same confidence as richer profiles.

These are heuristics based on an unevenly labeled catalogue, not a universal genre taxonomy. Missing genre sets remain null; an observed lack of specific overlap scores zero. In particular, NF, Faouzia, Slayyyter and ADÉLA each have only one broad Wikidata label in this snapshot, so they receive no **genre-only** refined results. That is insufficient evidence, not a judgment about the artists or their music.

### Graph similarity and hybrid

The refined graph score requires either a direct eligible edge or at least two shared neighbors. It combines a 0.6 direct-edge indicator and 0.4 hub-discounted shared-neighbor overlap, then divides by `sqrt(1 + 0.05 * candidate_degree)`. This reduces, but cannot eliminate, the tendency to recommend high-degree nodes. It is a **documented-connection signal**, not an acoustic or audience similarity. The eligible graph and evidence policies are unchanged: recording co-credit, official-release-group co-credit and membership remain separate.

If genre and graph both contribute positive evidence, refined hybrid is `0.55 * genre + 0.45 * graph`; if only one contributes, it is multiplied by 0.8 and the response exposes which components were available. No missing component is described as a zero-valued measurement. A core-only variant restricts candidates to the 137 reviewed artists and is available as an editorial option. The score, contributing genres, direct typed edges and up to three shared-neighbor paths are recorded, each connection with source evidence. A future UI should describe the actual evidence rather than display an unexplained similarity percentage.

Results are reranked for diversity with a 0.08 penalty for the largest genre overlap with an already chosen result, from the first 80 candidates. Ordering therefore need not be descending raw score. This is a limited genre-based heuristic; it does not guarantee stylistic, demographic or geographic diversity. The weights and thresholds are hand-chosen and not trained.

## Evaluation: two separate objectives

### Genre-label recovery

For 50 fixed-seed core-artist trials, one non-broad genre label appearing for at least two artists was removed from a seed with at least two labels. We ranked candidates using the remaining seed labels, then checked whether any top-ten candidate carried the withheld label. The baseline genre method hit **24/50 (48%)**; the specificity method hit **27/50 (54%)**. This is a small, transductive tag-co-occurrence exercise: global label frequencies and IDF weights still come from the complete frozen snapshot, labels are incomplete and subjective, and matching one withheld label is not a human relevance judgment. The 3/50 difference is not a statistically established improvement.

### Recording co-credit prediction

For the same fixed-seed set of 30 eligible core/core recording-credit pairs used in the baseline evaluation, each pair's direct edges of **all types** were removed before ranking the other artist among 889 candidates. Top-ten hits were:

| Model | Hits / 30 |
| --- | ---: |
| Baseline genre | 1 |
| Specificity genre | 2 |
| Baseline network | 0 |
| Degree-normalized network | 0 |
| Baseline hybrid | 1 |
| Refined hybrid | 0 |

This is not the same objective as genre similarity or listening relevance. It is a small, selected credit-prediction proxy, ranked before diversification, and cannot validate the recommendations. The refined hybrid **did not improve** this test. Artist-genre recovery and credit prediction should not be conflated or averaged into a single claimed accuracy.

### Coverage, connectivity and diversity

| Mode | Core seeds with results | Mean recommended artist degree | Mean distinct genre IDs in top ten |
| --- | ---: | ---: | ---: |
| Baseline genre | 137 / 137 | 9.72 | 18.15 |
| Refined genre | 122 / 137 | 9.10 | 20.00 |
| Baseline network | 130 / 137 | 21.79 | 28.58 |
| Degree-normalized network | 130 / 137 | 8.85 | 21.16 |
| Baseline hybrid | 137 / 137 | 12.48 | 19.95 |
| Refined hybrid | 136 / 137 | 7.00 | 21.70 |
| Refined core-only hybrid | 136 / 137 | 25.73 | 29.42 |

The mean degree across the complete graph is 5.65. Restricting to the core increases connectivity bias because core artists are more heavily represented in the source. Degree is **not** streaming popularity; there is no popularity ground truth here. Genre-ID coverage also varies by artist, so the diversity column is only a crude tag-count proxy. With the same refined hybrid candidates, diversification increased mean top-ten genre-ID coverage from **20.40 to 21.70**, with 136 core seeds having results in either variant. This does not establish improved user satisfaction or relevance.

## Representative review

The first three baseline-hybrid and refined-hybrid candidates below are deterministic outputs, not editorial ratings. Evidence for each refined result is in `recommendations_refined.json` and the lazy shards. A documented connection can be useful even when it is not a convincing sound-alike.

| Artist | Baseline hybrid, first three | Refined hybrid, first three |
| --- | --- | --- |
| Ariana Grande | Justin Bieber, will.i.am, John Legend | Justin Bieber, Paris Hilton, Madison Beer |
| Taylor Swift | John Paul White, ADÉLA, Beyoncé | John Paul White, Sugarland, Tim McGraw |
| Billie Eilish | Sia, Dove Cameron, Charlotte Day Wilson | Sia, ROSALÍA, Halsey |
| NF | Emile Haynie, Hoodie Allen, Shaquille O’Neal | Brady Schmitz, Brooke Griffith, Danielle Swift |
| The Weeknd | Sabrina Claudio, Sia, Lily-Rose Depp | Sabrina Claudio, Bulleez n Nerdz, Daniel Lopatin |
| Tame Impala | Oasis, Bootie Brown, Gorillaz | Bootie Brown, Thundercat, Justice |
| Alesso | Sebastian Ingrosso, Dirty South, MEDUZA | Dirty South, CHEN, CORSAK |
| Faouzia | ADÉLA, Madison Love, Ryan Tedder | Kelly Clarkson, John Legend, David Guetta |
| Slayyyter | ADÉLA, Alina Baraz, ALMA | Tommy Genesis, Kesha |
| ADÉLA | Alina Baraz, ALMA, Armaan Malik | No result with the available specific-genre or connection evidence |

This review reveals continuing problems: NF’s connections can surface credited contributors rather than genre peers, and several other results may be poor sound-alike suggestions despite having metadata evidence. ADÉLA’s empty result is an explicit missing-evidence state. The core-only variant changes many of these lists but further increases mean degree. A stratified human relevance review with accepted/rejected reasons is still needed before choosing a production default.

## Galaxy, communities and paths

The existing graph policy remains at 4,318 evidence-bearing typed edges, with 51 components and a largest component of 840 nodes. Seeded modularity communities remain exploratory; their 87.1% two-seed **edge co-assignment agreement** from the baseline is not a guarantee of stable clusters. No community is presented as an authoritative genre or social group.

The first 3D coordinates had **1,546 pairs closer than 0.1 layout units**, with a minimum separation of about 0.0001. A deterministic, bounded local separation pass was added after the existing community-anchor and neighbor-attraction layout. Afterward, the same 3D threshold found **0 pairs** below 0.1, with minimum separation about **0.220**. Median graph-edge distance is **2.386** versus **5.003** for 4,973 sampled non-edges. These are coordinate-level diagnostics only: projection, labels, depth occlusion, interaction, reduced-motion behavior and accessibility still need real visual testing. Layout distance must not be called an acoustic or audience similarity.

Shortest paths still use breadth-first search on selectable edge types, returning typed source evidence per hop. Examples checked include Dua Lipa–Calvin Harris as a recording credit and Harry Styles–One Direction as membership. These paths establish documented credits/membership only, not individual performer roles. The lazy edge index contains an edge ID; its evidence is loaded from `edge_evidence/{edge_id_mod_16_hex}.json`. Full evidence remains in the frozen source dataset.

## Lazy-loading contract

[`data/analysis/lazy/manifest.json`](../data/analysis/lazy/manifest.json) contains source-freeze hashes, file sizes, SHA-256 hashes and path templates. A future static frontend can load:

1. `manifest.json`, then `galaxy_nodes.json` and `galaxy_edges.json`; load `genres.json` when labels or filters are needed. The three data files total **895,672 bytes uncompressed** (about **141,281 bytes** in a local gzip estimate), plus the manifest. No CDN compression is assumed.
2. `artists/{first_mbid_hex}.json` on an artist selection for that artist's profile, observed features, release-group IDs and refined recommendation modes. Empty modes carry `insufficient_specific_genre_or_connections`.
3. `catalog/{first_release_group_mbid_hex}.json` for a selected group and its selected tracks, rather than loading all 31,791 tracks initially.
4. `edge_evidence/{edge_id_mod_16_hex}.json` when a connection or path needs an explanation. Recommendation reasons reference edge IDs, avoiding repeated evidence blobs.

There are 16 deterministic shards in each of the three directories. The largest current uncompressed shard is about **0.95 MB** for artists, **1.28 MB** for catalog, and **0.09 MB** for edge evidence. All generated shard files total about **32.7 MB uncompressed**, with a local independent-gzip estimate of **5.16 MB**; these totals exclude the manifest and depend on current data. No group or track was lost in sharding, and no live backend is required. Browser behavior, caching and hosting headers remain untested because the frontend has not been built.

## Reproduction and validation

Run, in order:

```sh
python3 scripts/model_universe.py
python3 scripts/build_dna_examples.py
python3 scripts/refine_models.py
python3 scripts/prepare_static_assets.py
python3 scripts/validate_analytics.py
python3 scripts/validate_refinement.py
```

The model, refinement and sharding scripts verify the frozen source hashes; fixed seeds control the stochastic steps. A repeated full pipeline produced identical SHA-256 hashes for all **63 generated JSON files**, including lazy shards. Checks cover frozen artist IDs, recommendation uniqueness and evidence, no unsupported broad-only reasons, graph endpoints, evidence shard references, shard hashes/sizes, all 10,409 groups and 31,791 tracks, missing genres and absence of ListenBrainz Labs URLs. These are structural checks, not a manual audit of all MusicBrainz credits or a relevance benchmark.
