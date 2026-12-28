# The Sound Universe

An interactive music discovery experience that follows the connections between artists. Explore a 3D galaxy, open an artist's world and see where documented musical relationships lead.

**Live site:** [The Sound Universe](https://miladnooraei.github.io/the-sound-universe/)

## Experiences

- **Artist Galaxy:** explore a 3D network or use the accessible searchable list, with evidence for documented links.
- **Artist Explorer:** browse available genres, releases, tracklists and connections.
- **Six Degrees of Music:** find a shortest path through recording credits and group memberships, with optional release credits and a text alternative.
- **Musical DNA:** compare shared genres and documented neighbors using Jaccard overlap.
- **Discover:** combine evidence-backed genre and network suggestions for up to five favorite artists.

## Run locally

The static frontend uses React, TypeScript, Vite and Three.js. It loads precomputed JSON assets on demand; no application backend or paid API is needed. Node.js 24 or newer is recommended.

```sh
cd web
npm ci
npm run dev
```

For a production build, run `npm run build` in `web/`. The build prepares lazy-loading assets from the frozen data and uses the GitHub Pages project base path. The frontend validation scripts are documented in [web/README.md](web/README.md).

## Data and methods

The curated, frozen collection contains 890 artists, including 137 core artists. The MusicBrainz core snapshot is dated 26 December 2026; Wikidata genre data was cached on 28 December 2026. MusicBrainz core and Wikidata structured data are CC0. Artist photographs are loaded from Wikimedia Commons and have individual attribution and licensing; see [photo credits](web/PHOTO_CREDITS.md). Raw dumps, caches and individual listening histories are not published.

The graph distinguishes recording credits, release-group credits and group memberships. Musical DNA describes metadata overlap, not acoustic sound. Discover uses an experimental 55/45 genre-and-network hybrid when both signals exist, then combines available favorite lists by rank; it is not a model of audience listening or personal taste. See [Musical DNA](web/MUSICAL_DNA.md), [Discover](web/DISCOVER.md) and the [analytical refinement](docs/analytical_refinement.md) for definitions, evidence and evaluation.

Artist profiles, genre labels, releases, tracklists and connections are incomplete and coverage varies. Some acquisition requests failed; missing information does not mean it does not exist. Release-group credits do not prove a shared recording or identify each artist's role. Suggestions may be weak or surprising and are not validated listening recommendations. No acoustic features, streaming popularity or individual listening behavior are inferred. ListenBrainz-derived outputs with unresolved redistribution terms are excluded.

## Screenshots

Screenshots will be added after the live interface can be visually verified. The project uses original abstract cosmic artwork and individually credited Commons portraits.
