# Analytical modeling: frozen Sound Universe snapshot

Data acquisition is concluded for this snapshot. All calculations use the six local files and hashes in [frozen_manifest.json](../data/frozen_manifest.json); no new data, listening histories, audience similarities, popularity values or acoustic features were acquired or fabricated. The source snapshot is MusicBrainz core from 26 December 2026 plus the previously reviewed Wikidata genre extract. Core and peripheral IDs remain frozen at **137 and 753** respectively. The [extraction report](musicbrainz_dump_extraction_report.md) explains selection and source limitations.

**Decision:** these are reproducible and inspectable prototype baselines, not validated relevance models. A small held-out credit test is poor, graph results favor connected artists, and some representative recommendations are questionable. Do not present these as a proven recommendation system without editorial review. The subsequent [focused refinement](analytical_refinement.md) documents the newer recommendations, collision reduction and lazy-loading assets; the baseline methods and evaluation below remain available for comparison.

## Generated static files

All files are generated locally in [`data/analysis/`](../data/analysis/):

| File | Contents |
| --- | --- |
| `artists.json` | Frozen MBID/name/core flag, genre ID vector, component/community IDs, 3D coordinates, degree, weighted degree, sampled betweenness, official-release type/decade counts and missingness status. |
| `genres.json` | Wikidata genre IDs, original and normalized labels, document frequencies and IDF weights. Genre IDs are the joining keys. |
| `edges.json` | Eligible typed graph edges, heuristic strengths and up to three source-evidence examples per edge, plus an evidence count. Full evidence remains in the frozen source export. |
| `recommendations.json` | Ten or fewer results per artist for genre, network, hybrid and core-only hybrid, with score components, shared genres/neighbors and direct edge types. |
| `discography.json`, `tracks.json` | Compact release-group and selected-track records with identifiers, dates/status where available and source links. A track belongs to one selected edition, not necessarily every edition. |
| `evaluation.json`, `dna_examples.json` | Aggregate tests, sample recommendations/paths and three sample metadata comparisons. |

The eight JSON files total approximately **28.6 MB uncompressed**. Individually gzip-compressing them locally produced approximately **4.9 MB**; this is a measurement, not a promise that a future hosting service will compress responses. Load these files separately and test actual browser transfer and memory. The larger 69 MiB processed source export remains a development dataset, not an automatic public bundle. No backend is needed to use the static data.

## Genre vectors and similarity

Each artist's vector is the set of Wikidata P136 genre item IDs. Labels are Unicode NFKC-normalized, case-folded and whitespace-normalized while retaining the original label and source ID; distinct IDs are not merged merely because labels resemble one another. An absent label is retained as null. The 890-artist snapshot has **354 genre IDs**, with at least one genre for **697 / 890 artists**, including **137 / 137 core artists**. The remaining 193 have unknown genre coverage, not a zero-genre identity.

Genre similarity is a weighted Jaccard coefficient: intersection IDF weight divided by union IDF weight, with `idf(g) = 1 + ln((1 + 890) / (1 + number of artists carrying g))`. Common genres receive less weight than rare genres. Empty genre sets yield `null` rather than zero. Broad or sparse source labels still produce ties and potentially misleading similarity; a single shared label can yield 1.0. These vectors describe community-maintained tags, not audio or listening patterns.

## Network and galaxy

The modeling graph uses existing typed evidence. All recording co-credit and group-membership edges are eligible. Release-group co-credit edges require at least one evidence item marked `verified_official`; **154 unverified-only edges are excluded** from these modeling paths and recommendations, not deleted from the frozen source. The resulting graph has **4,318 typed edges**: 2,332 recording co-credit, 1,836 release-group co-credit and 150 membership. It has **51 connected components**, a largest component of **840 artists**, and **50 isolates**, including **7 core artists**. These numbers differ from the source graph because of the stricter edge policy.

For visualization only, initial relationship strengths are 3.0 for recording co-credit, 1.5 for official release-group co-credit and 1.0 for membership. Credit edges receive a capped, logarithmic increase from distinct cited recording/release IDs; membership is counted once per pair to avoid boosting duplicate sources. These are design heuristics, not measured interaction strength, influence or popularity. Evidence is inspectable on every edge; a recording artist credit is not proof of any specific performance or production role.

Degree counts unique graph neighbors; weighted degree sums typed edge strengths. Betweenness is an approximate unweighted Brandes calculation using **48 randomly sampled source nodes**, fixed seed 42, scaled to the full graph. It is useful for navigation experiments but is not a popularity or influence ranking. The highest observed core degrees include Ye (115), Drake (93), Nicki Minaj (90), Travis Scott (80) and David Guetta (79); these reflect the dataset and collection policy.

Communities use a seeded local weighted-modularity improvement algorithm (no graph coarsening), with deterministic tie handling. It produced **136 communities**, largest **36 artists**, with weighted modularity about **0.330**. A second seed gave **87.1% agreement on whether each existing edge's endpoints share a community**. That is a limited edge-based stability check, not a proof of stable communities; other seeds, resolutions or missing credits can change assignments. An initial label-propagation experiment collapsed 722 artists into one cluster and was replaced for that reason.

3D positions are deterministic layout seeds: community centers are distributed on a sphere, artist IDs supply small reproducible offsets, and 45 rounds of weighted neighbor attraction blend with community-center anchors. The later refinement adds a bounded coordinate-separation pass. They are not audio embeddings, physical distances or evidence of musical influence. Screen-space label collision handling and interactive rendering have not been verified; a frontend must handle overlaps and offer a 2D/text alternative.

## Six Degrees

[six_degrees.py](../scripts/six_degrees.py) runs breadth-first search for the fewest hops on the generated graph. `--mode recording` uses recording co-credit only; `recording-and-membership` adds group membership; `all` also adds verified-official release-group co-credit. For a pair with multiple edge types, the strongest eligible type supplies an example explanation for that hop. This does **not** optimize total path strength among all equally short paths.

For example, Dua Lipa → Calvin Harris is one recording-credit hop with “One Kiss” evidence; Harry Styles → One Direction is one membership hop. Full examples, including an NF → Taylor Swift path, are in `evaluation.json`. A path is evidence of the displayed sequence of MusicBrainz credits or memberships, not proof that every artist performed together. A null path means no path under the selected policy in this snapshot. The static `edges.json` supplies the same source-bearing adjacency information to a future browser implementation.

## Musical DNA

[compare_artists.py](../scripts/compare_artists.py) compares genre Jaccard, official-release type distribution cosine, dated-release decade distribution cosine, and the network score defined below. Release distributions require at least three observed groups for **each** artist; otherwise that component is null. Missing genre/network evidence is also null, never silently zero. It returns the shared genre IDs, sample shared neighbors, direct edge types and the release evidence counts. It does not combine the dimensions into an opaque single personal-taste score.

`dna_examples.json` includes Ariana Grande/Dua Lipa, Tame Impala/NF and Tyla/Faouzia as examples. Their release-pattern similarity describes the selected, unevenly acquired groups and can be dominated by the common single/album mix. It is not an acoustic, mood or listener comparison. A future frontend can calculate comparisons from the static artist and graph files; no live model or backend is necessary.

## Discover methods

The script produces four transparent modes; each excludes the seed artist, deduplicates MBIDs, and returns up to ten candidates. `null` is used where a signal is unavailable.

1. **Genre:** IDF-weighted genre Jaccard as above.
2. **Network:** 0.8 times a hub-discounted shared-neighbor Jaccard plus 0.2 for a direct eligible graph connection, capped at 1. Neighbor contribution is `1 / log2(2 + neighbor degree)`. If either artist has no graph neighbors, the network score is unknown.
3. **Hybrid:** arithmetic mean of available genre and network scores, falling back to the available component when the other is missing. This changes confidence and must be disclosed; a missing component is not set to zero.
4. **Core hybrid:** the same hybrid restricted to the 137 reviewed core artists. This improves editorial control, but the restriction also changes representation and can favor better-connected core artists.

For each mode a greedy diversification step considers the first 80 ranked candidates and subtracts 0.15 times the largest genre Jaccard to an already chosen result. This is an experimental, genre-based diversity heuristic; it can suppress related artists and does not guarantee demographic, geographic or musical diversity. Each result exposes its component scores, shared genres, sample shared-neighbor IDs and direct edge types. The full graph provides the supporting edge evidence. Weights were chosen for transparency, not trained or statistically tuned.

## Evaluation and bias

| Measure | Genre | Network | Hybrid | Core hybrid |
| --- | ---: | ---: | ---: | ---: |
| Core seeds with at least one positive candidate | 137 / 137 | 130 / 137 | 137 / 137 | 137 / 137 |
| Mean graph degree of recommended artists | 9.72 | 21.79 | 12.48 | 26.71 |
| Mean distinct genre IDs represented in top ten | 18.15 | 28.58 | 19.95 | 27.83 |

The mean degree over **all** artists is **5.65**, so all four candidate sets, especially network/core-only results, skew toward connected nodes. This is a **connectivity bias**, not a measured popularity bias: the project contains no streaming or popularity ground truth. Distinct genre-ID counts are a rough catalogue-diversity proxy sensitive to unequal labeling, not proof of good musical diversity.

For a simple leakage-controlled link-prediction check, 30 seeded core/core recording-credit pairs were sampled from artists with degree greater than one. For each pair, **all direct edge types for that pair** were removed, and the other artist's rank was evaluated among the 889 candidates before diversification. Recall at 10 was **1/30 for genre, 0/30 for network and 1/30 for hybrid**. These are not listening relevance labels; credit prediction is only a proxy, the sample is small and non-random with respect to the full universe, and the result does not establish the quality of core-only mode. Still, the weak result is a warning against claiming high predictive performance.

For eight representative artists across pop, hip-hop, indie, electronic, newer artists and groups, one fixed-seed perturbation removed 20% of typed graph edges. Mean overlap between the original and perturbed network **top-five lists was 0.775**. This is not a confidence interval or validation of relevance; it uses one perturbation and pre-diversification lists. Community agreement across two seeds was assessed separately as described above.

The representative top-five lists are stored in `evaluation.json`. They show both useful-looking and questionable matches: Tame Impala's core hybrid includes Oasis and Arctic Monkeys, while NF's core hybrid includes Chris Brown and JENNIE. Sparse or broad genre labels, arbitrary ties, uneven release coverage, hub structure and a name-sorted tie-breaker help explain such outcomes. These observations are a face-value review, not human relevance scores. A future editorial panel should rate a stratified set of recommendations across genres and connectivity levels, audit examples and measure diversity before production use.

## Validation and reproducibility

Run `python3 scripts/model_universe.py`, `python3 scripts/build_dna_examples.py` and `python3 scripts/validate_analytics.py`. Use `python3 scripts/six_degrees.py 'Dua Lipa' 'Calvin Harris' --mode recording` or `python3 scripts/compare_artists.py 'Ariana Grande' 'Dua Lipa'` for specific examples. The model checks every frozen source hash before reading; output uses fixed seeds and MBIDs. A full repeated run produced identical SHA-256 hashes for all eight final JSON files.

Checks covered frozen IDs, source hashes, evidence and endpoint validity, no self/duplicate recommendations, core-only targets, null missing-genre comparisons, isolated-node paths, catalogue counts, source boundaries and Python compilation. These are structural checks, not an audit of all upstream claims. Raw dumps and local caches remain outside public outputs and Git. No frontend, commit, push or deployment was performed.
