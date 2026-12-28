# Full-catalog acquisition plan

Status: planning only. Do not run a full-catalog acquisition until the pilot's official-status gaps and review decisions are resolved.

## Seed review

`data/core_artists.txt` has 129 lines and 126 distinct trimmed names. `Charli XCX`, `Lana Del Rey`, and `Lorde` each occur twice; ` Alicia Keys` has leading whitespace. Preserve the original file until an editorial seed registry is approved. The 15 pilot identities are reviewed in `data/pilot_artists.json`; the remaining 111 distinct names have not been resolved or verified. Short, shared or mutable names warrant particular care: NF, Drake, Prince, Sia, Zayn, Queen, P!nk, The 1975, Fred again.. and OneRepublic. Confirm each with MusicBrainz disambiguation, aliases, type and an official artist-page URL, never name alone.

Potential additions for editorial consideration, not acquired or automatically included: Dua Lipa's contemporaries ROSÉ, Benson Boone and Hozier; influential pop artists Celine Dion, George Michael and Cher; and contemporary R&B artists Daniel Caesar and Victoria Monét. Membership in this list is a proposal, not a popularity ranking or a decision to expand.

## Proposed stages

1. Finish pilot official-status checks, record which results are incomplete, review the edge taxonomy and validate the publication licence of any audience-derived data.
2. Curate and deduplicate the seed list to 100–150 unique verified MBIDs with review notes, then acquire a small batch at a time. Save per-request data, timestamp and per-artist completeness; resume failures later rather than hammering an overloaded service.
3. Build a core graph using verified release-group co-credits and explicitly typed group memberships. Exclude compilation-derived links and do not infer recording-level credits.
4. Grow toward 500–1,500 total artist nodes selectively: admit a collaborator or member only if supported by a concrete source edge, relevant to the editorial scope and identity-reviewed. Start with a small selection of high-value neighbors and count coverage before fetching more profiles. Some nodes can remain sparse. Never expand automatically to every credit or infer similarity from appearance on the same compilation.
5. Rebuild compact static-oriented outputs offline. Keep raw responses and ListenBrainz-derived similarity in the ignored cache; publish only data with verified licensing. Compare repeated snapshots and review unusual hubs and missing dates.

## Budget and constraints

The 15-artist pilot used 15 direct metadata responses, 32 paginated release-group browse pages and 15 similarity responses (one reused from the earlier sample), plus partial official-index queries. Actual artist counts vary considerably: a large catalogue may require more pages. A rough baseline for 126 artists is 126 artist lookups + approximately 269 browse pages + 126 similarity queries, or roughly 521 successful calls, plus identity searches and official-status searches. At 1.1 seconds between starts, that baseline alone requires at least 9.6 minutes; latency, retries, manual review and potentially hundreds of further official-index pages can push elapsed time to tens of minutes or hours across sessions. Extending profile coverage to 500–1,500 artists adds at least one lookup per new artist, plus selected discographies if desired. These estimates are scaling assumptions, not forecasts or tested service throughput. Follow service limits and stop after bounded retries.

The local 15-artist cache currently occupies roughly 3.5 MiB, including earlier/duplicate experiments and local derived responses; 126 similarly sized artists might require roughly 30 MiB, but high-volume catalogs, search results and variants can increase this significantly. Budget at least 100–500 MiB of working space for the core, monitor actual size, and avoid massive dumps. Full-catalog graph coverage cannot be estimated from the present partial official index.

## Current gate

MusicBrainz search 503s prevented a complete official-status index. The source documentation defines `status:official` for release-group search as the status of any contained release, but the search index can lag the database and pages can shift during acquisition. Resume `python3 scripts/acquire.py --contact 'https://github.com/MiladNooraei/the-sound-universe' --official-index`, then rerun `python3 scripts/build_pilot.py`. The status index is a practical evidence filter, not a legal or editorial guarantee that every variant is official. Decide how to handle live, remixed and soundtrack items and verify results manually before publishing.
