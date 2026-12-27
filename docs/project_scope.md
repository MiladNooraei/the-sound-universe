# The Sound Universe — proposed scope after Phase 1

## Product statement

The Sound Universe is a static, interactive music-discovery experience about the connections among mainstream English-language pop and adjacent R&B, hip-hop, alternative, indie and electronic artists. It should feel like exploring a living constellation: visually rich, quick to understand and honest about what the underlying data can establish.

It is not a global music database, streaming service, music-player, exhaustive discography project, or research publication.

## Release boundary

### In the first usable release

- A curated **100–150 artist core** with MusicBrainz IDs and human-reviewed identity matching.
- An extended catalogue of up to **500–1,500 artists**, introduced only where they provide a meaningful connection or discovery result. Extended artists may have a reduced card rather than a complete profile.
- Artist Galaxy: a performant 3D/2D hybrid network with filters, search, focus mode and a clear explanation for every visible link.
- Artist Explorer: selected biography metadata, aliases, representative release groups/releases, collaborators and source links. “Discography” means a useful curated/canonical view, not every market edition.
- Six Degrees of Music: shortest paths in the stored collaboration graph, with hop-by-hop credit evidence.
- Musical DNA: an explainable, **metadata/network-based** comparison. Show which signals create similarity; call it a discovery lens, not an objective measurement of musical quality.
- Discover: related artists calculated offline from graph/credit/era and safely licensed metadata features. It can accept local, in-browser taste selections, but sends no profile to a backend.
- A visible methodology, data snapshot date, source attribution and correction/feedback route.

### Explicitly out of scope for Phase 1

- A full mirror/import of MusicBrainz, ListenBrainz or AcousticBrainz.
- Raw ListenBrainz, Last.fm/MHLD+ or any individual listening histories, listener IDs or timestamps.
- Real-time streaming-service APIs, account linking, playback, recommendations trained on private user data, or a permanent backend.
- Audio hosting, audio fingerprinting, audio analysis of copyrighted tracks, lyrics, copyrighted cover-art bundling, or scraping commercial services.
- A claim to quantify influence, popularity, genre or musical similarity as ground truth.
- Nation-based eligibility rules, exhaustive international coverage, or all historical artists.
- Mobile-AR, social accounts, user-submitted edits, production ML training, deployment, commits or pushes during Phase 1.

## Audience and editorial frame

The audience is a curious music fan who wants a delightful starting point for discovery, not an analyst who needs complete factual coverage. The core starts with the representative artists in the brief (for example, Ariana Grande, Taylor Swift, Dua Lipa, Billie Eilish, NF, The Weeknd, Drake, Justin Bieber, Katy Perry, Shawn Mendes, One Direction, Lady Gaga, Rihanna, Beyoncé, Sabrina Carpenter, Tate McRae and Harry Styles), then expands through meaningful verified connections. International and historical artists belong when musically relevant.

Inclusion should be governed by a short editorial rubric: relevance to the target listening universe, reliable MusicBrainz identity, at least one useful verified relationship or discovery role, and enough metadata to make a non-misleading card. Popularity alone is insufficient.

## Data model and provenance

The public build should use compact, generated artefacts rather than query external data at runtime.

| Artefact | Contains | Excludes |
| --- | --- | --- |
| `artists.json` | MBID, display name, aliases, selected area/lifespan facts, source URL, snapshot date | raw service responses; private or uncertain fields |
| `releases.json` | selected release-group/release MBIDs, title, date/type/status where available | every regional format/reissue by default |
| `edges.json` | source/target artist MBID, edge type, evidence MBID, weight/explanation | untraceable “similar artist” assertions |
| `recommendations.json` | precomputed neighbours, score components and a short explanation | opaque model state; user behaviour |
| `methodology.json` / page | source versions, licences, inclusion rules and known limitations | licence ambiguity |

Every display fact needs a source and snapshot date. A relational edge should distinguish **direct collaboration/credit**, **group membership**, **cover/remix/production relationship**, and any other relationship explicitly supported by source data. The interface should not collapse those into a vague line without a label.

## Experience principles

1. **Spectacle serves orientation.** The galaxy should have a simple starting view, legend, search, reduced-motion mode and a usable non-WebGL fallback.
2. **Every insight is inspectable.** A click on a connection or recommendation reveals the evidence and source link.
3. **Curated density beats global clutter.** Prefer a clear 300-node view with meaningful clusters over an unreadable global graph.
4. **No hidden personal data.** Local interactions remain in the browser; analytics, if introduced later, must be optional and privacy-reviewed.
5. **Accessibility is a feature.** Keyboard search/navigation, semantic artist pages, contrast-safe labels, textual alternatives and motion controls are required, not polish.

## Feature definition and acceptance criteria

| Feature | First-version definition | Acceptance check |
| --- | --- | --- |
| Artist Galaxy | Browse/filter a precomputed graph; select a node to focus its neighbourhood. | Every visible edge has type and evidence; initial render works with the core catalogue. |
| Artist Explorer | Artist card plus selected releases, connections and sources. | An artist page never presents an uncertain match as certain; source/snapshot visible. |
| Six Degrees | Client-side shortest path across precomputed edges. | Path reveals each hop and labels relationship type; “no path” is a valid result. |
| Musical DNA | Compare two artists across transparent metadata/network dimensions. | No unsupported audio/psychological claim; missing values are shown rather than invented. |
| Discover | Precomputed related artists plus optional local preference controls. | Each suggestion includes a human-readable reason; no user account or external call is needed. |

## Recommended technical shape

- Static build output suitable for GitHub Pages; no runtime database or server.
- Build-time extraction/normalisation scripts with pinned source snapshot metadata and deterministic output.
- Compact JSON split by feature/artist neighbourhood, lazy-loaded where useful. Target <= 15 MiB compressed site data before media.
- Precompute graph layout seeds and recommendations during builds so the browser only renders/filters/searches.
- Use a stable MBID as the primary key everywhere; names are labels only.
- Keep raw caches and source manifests outside the deployed `public/` directory. Do not publish raw listening data.

## Delivery sequence after approval

1. Approve licence posture and relationship taxonomy.
2. Create/review the core MBID seed list and fetch a small source snapshot with retryable, rate-limited tooling.
3. Build validation and the compact static data artefacts; audit privacy and licences.
4. Prototype the graph and explorer against a small subset (roughly 20 artists), then validate interaction and performance.
5. Expand to the approved core and only then assess whether canonical mappings or targeted AcousticBrainz enrichment add enough value.

## Risks and guardrails

| Risk | Guardrail |
| --- | --- |
| Ambiguous artist names / duplicate recordings | MBID-first identity registry, human review, canonical mapping only if needed. |
| Incomplete credits and uneven metadata | Show sources/limitations; design for missing values; curate high-value edges. |
| Licence contamination through MusicBrainz supplementary fields | Separate CC0 core facts from CC BY-NC-SA tags/genres/ratings/annotations; obtain explicit decision before deployment. |
| Raw-listen privacy leakage | Do not acquire or deploy raw histories; threshold and aggregate any later popularity data. |
| Visual graph becomes unusable | Small core, progressive disclosure, filtering, focus mode and 2D/accessibility fallback. |
| Scope creep | Treat all runtime APIs, user accounts, full global catalogues and production ML as post-Phase-1 proposals. |

## Review decisions requested

- Confirm whether the eventual site could be commercial; this determines whether restricted MusicBrainz supplementary fields may appear.
- Approve the initial relationship types/weights and whether group membership, covers, remixes and producer credits count as a “degree.”
- Approve a seed-list workflow and a refresh cadence.
- Decide whether “Musical DNA” should launch as clearly labelled metadata/network similarity, with audio-derived features deferred.

The Phase 1 recommendation is deliberately small: it preserves the project’s visual ambition while making the published experience reproducible, sourceable and viable as a static site.
