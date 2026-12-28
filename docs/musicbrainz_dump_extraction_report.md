# MusicBrainz core dump extraction report

Snapshot: 26 December 2026; extraction completed 28 December 2026. The original 890-node catalogue is unchanged. The candidate passed structural validation and was adopted; the entire prior processed export is preserved locally under ignored `data/raw/musicbrainz/20261226-002605/processed_core_before_dump/`.

## Source and verification

The downloaded, retained [official MusicBrainz core archive](https://data.metabrainz.org/pub/musicbrainz/data/fullexport/20261226-002605/mbdump.tar.bz2) is 7,893,776,518 bytes. Its SHA-256 matched the official published checksum: `d1dc8b31acdb7f6ff2de41c3e9483e6696752911ef89c85374fc7dfe649071c0`. The snapshot reports schema sequence 31. The checksum file was retrieved from the official server; its PGP signature was not independently verified. MusicBrainz lists the core archive as [CC0](https://musicbrainz.org/doc/MusicBrainz_Database/Download). Neither the separately licensed derived archive nor ListenBrainz audience results were imported. Existing Wikidata CC0 genres remain attached by artist MBID. No audio, artwork, lyrics or individual listening histories were acquired.

## Coverage before and after

| Measure | Before | After |
| --- | ---: | ---: |
| Frozen artist nodes | 890 | 890 |
| Core artist profiles | 59 / 137 | 137 / 137 |
| Core artists with at least one included release group | Not remeasured in this run | 137 / 137 |
| Included unique release groups | 4,025 | 10,409 |
| Groups with positive official-release evidence | 174 | 9,026 |
| Groups without positive official-release evidence | 3,851 | 1,383 |
| Included groups with a date value | Not remeasured in this run | 10,318 / 10,409 |
| Release-track rows | 5 | 31,791 |
| Recording co-credit edges | 5 | 2,332 |
| Release-group co-credit edges | 1,458 | 1,990 |
| Group membership edges | 72 | 150 |
| Largest graph component | 862 / 890 | 884 / 890 |
| Core artists with Wikidata genre statements | 137 / 137 | 137 / 137 |

The 21,524 core-credited release groups found before filtering included non-album/single/EP types and excluded secondary types. The final groups contain 8,411 singles, 1,413 albums and 585 EPs, including previously validated groups retained from the earlier snapshot. A group marked `verified_official` has at least one MusicBrainz edition with `Official` status; that does not certify all editions. `unverified` means no positive official evidence was selected, not necessarily that a release is unofficial. The filtered data retains MusicBrainz release-level status and provenance.

The release scan staged 62,804 editions and 316,222 date-event rows for core-credited groups. The track selection uses **one official release edition per eligible group**, chosen deterministically by release MBID. It staged 31,787 tracks and 27,602 distinct recordings; four additional earlier track rows were retained, producing 31,791 rows. Release dates in new groups are the earliest known CC0 release-event dates in the selected snapshot, preserving year/month/day precision. Sorting a partial date before a more precise date with the same prefix is an explicit policy, not proof of MusicBrainz's exact precomputed first-release date. **91 groups lack a date**, and 1,372 exported track rows lack duration.

The credits stage found 28,277 credits involving core artists and retained all their members. The selected release/track/recording credits referenced 9,150 artists, all resolved to MBIDs; names outside the frozen 890 remain credit evidence and do not become nodes. The relationship pass retained 26,818 typed rows: 229 artist–artist and 26,589 artist–recording. These rows are not all collaborations. The exported graph distinguishes `recording_co_credit`, `release_group_co_credit` and `group_membership`. An artist credit demonstrates a shared credit, not which person performed, sang or produced. `relations.json` contains separately typed source relationships and available attributes.

## Validation and reliability

The candidate was built separately and checked for 890 unique frozen artist IDs, 137 core flags, unchanged Wikidata genre arrays, unique release groups and track keys, valid graph endpoints, source-bearing edge evidence, positive official-status support, preservation of all prior graph evidence, and exclusion of ListenBrainz Labs URLs. Python scripts compiled successfully. Existing cached examples were reviewed against the candidate: Lady Gaga/Ariana Grande on “Rain on Me”, Calvin Harris/Dua Lipa on “One Kiss”, Justin Bieber/Shawn Mendes on “Monster”, and One Direction/Harry Styles membership. These are spot checks, not a manual audit of every edge. The original exporter validation also passed after adoption.

Compilation, live, remix, DJ-mix, mixtape, demo, spoken-word and similar secondary group types are excluded from newly selected group/track data, as are Various Artists credits. MusicBrainz community metadata may have incomplete or incorrect types; filtering cannot prove every retained item is a studio release or exclude every misleading connection. Some prior validated records and edges were preserved from the earlier snapshot, even when not reselected by this dump pass. Duplicate evidence for different recording MBIDs, releases or snapshots is retained rather than interpreted as separate collaborations.

## Remaining limits

- Core profiles matched 137 / 137 and all 890 frozen IDs matched directly, but missing optional facts in MusicBrainz remain unknown; the dump does not guarantee complete real-world discographies.
- **Guest-only appearances on other artists' releases were not comprehensively scanned.** The group selection starts from release-group artist credits containing a core artist. Tracklists use one official edition per group, so alternative mixes, editions, nonofficial releases and some tracks are deliberately absent. Do not describe this as an exhaustive recording catalogue.
- The 753 peripheral artists have profile facts and existing genres/relationships where available, but full peripheral discographies were not acquired. No artists were added.
- Relationship row/link IDs are snapshot-local. Recording-credit edges are evidence of credits, not validated individual roles; explicit artist–recording role rows remain separate.
- There are no acoustic-feature, audience-similarity or popularity values in the MusicBrainz core import. ListenBrainz derived results remain excluded until their redistribution terms are resolved.
- The processed directory is approximately **69 MiB uncompressed**. Before static deployment, decide which fields and edition evidence to ship and measure browser load; do not treat this development export as a final web bundle.

## Resource use and reproducibility

The download took approximately 91 minutes 20 seconds at the observed variable connection speed. The eight completed extraction checkpoints total **1,589 seconds (26 minutes 29 seconds)**, excluding checksum verification, candidate building, validation and an earlier interrupted group scan. The highest reported process peak RSS was **56,295,424 bytes (about 54 MiB)**; staging SQLite is approximately **58 MiB**. The volume had approximately **277 GiB free** after extraction. The archive is preserved in ignored raw storage; the database, logs, checkpoints, candidate and prior export are also outside Git tracking.

The stages, in dependency order, are `artists`, `credits`, `groups`, `releases`, `tracks`, `credit_details`, `relationships` and `artist_details` in [dump_extract.py](../scripts/dump_extract.py). Each checks the archive checksum, records the frozen input hash and checkpoints completed work. [build_dump_candidate.py](../scripts/build_dump_candidate.py) constructs an isolated candidate; [validate_dump_candidate.py](../scripts/validate_dump_candidate.py) checks it against the previous data; [adopt_dump_candidate.py](../scripts/adopt_dump_candidate.py) backs up and installs a validated candidate. The existing metadata/graph similarity evaluation was rerun after adoption. The former API-cache-only `build_core.py` does not include dump results; do not use it alone to refresh this snapshot.

## Feature readiness

| Experience | Readiness | Basis and remaining work |
| --- | --- | --- |
| Artist Galaxy | **Partially Ready** | 890 nodes and 4,472 typed, evidenced edges support exploration; review representative high-degree links and package a smaller browser asset. |
| Artist Explorer | **Partially Ready** | All core profiles, 10,409 selected groups and 31,791 track rows offer much better coverage. Guest-only tracks, other editions, unknown dates and peripheral discographies remain incomplete. |
| Six Degrees of Music | **Partially Ready** | 2,332 recording co-credit edges and 150 membership edges permit evidence-linked paths. Keep relationship types selectable and do not call co-credit proof of a specific performance. |
| Musical DNA | **Partially Ready for metadata comparisons** | Wikidata genres, dates and documented connections support a labeled metadata comparison. Acoustic DNA remains **Not Ready** without valid sound measurements. |
| Discover | **Partially Ready** | Genre and graph baselines can be recomputed from the enriched data. Relevance and bias need editorial evaluation, and the results must not be represented as audience or acoustic similarity. |
