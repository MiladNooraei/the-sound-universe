<div align="center">

# ✦ The Sound Universe

**A musical universe built for curious listeners.**

[![Explore The Sound Universe](https://img.shields.io/badge/Explore-The%20Sound%20Universe-9b7bff?style=for-the-badge)](https://miladnooraei.github.io/the-sound-universe/)
[![My portfolio](https://img.shields.io/badge/Visit-My%20Portfolio-ec8fcf?style=for-the-badge)](https://miladnooraei.github.io/milad-portfolio/)

![React](https://img.shields.io/badge/React-202335?style=flat-square&logo=react&logoColor=8acfff)
![TypeScript](https://img.shields.io/badge/TypeScript-202335?style=flat-square&logo=typescript)
![Three.js](https://img.shields.io/badge/Three.js-202335?style=flat-square&logo=threedotjs)
![Python](https://img.shields.io/badge/Python-202335?style=flat-square&logo=python)
![GitHub Pages](https://img.shields.io/badge/Hosted_on-GitHub%20Pages-202335?style=flat-square&logo=github)

</div>

## 🌌 The story

I love discovering music: finding an artist I haven't heard before, following a collaboration, and realizing that two artists I enjoy are connected in a way I never expected. That curiosity made me wonder: **how far could one favorite artist take me?**

I built The Sound Universe to explore that question. It brings together my love of music and data science in a place designed to be explored—a galaxy of artists, releases and documented connections, rather than a traditional analytical dashboard. I wanted the data to invite curiosity while making it clear what each connection actually means.

**[Enter The Sound Universe ↗](https://miladnooraei.github.io/the-sound-universe/)**

## ✨ Find your way around

- **Artist Galaxy** — Travel through an interactive 3D network of artists. Select a star to see its documented connections, or use the searchable list view if you prefer a different way to explore.
- **Artist Explorer** — Get to know an artist's corner of the universe through available genres, releases, tracklists and connections.
- **Six Degrees of Music** — Pick two artists and follow a shortest path between them. Each step can be inspected, from a shared recording credit to a group membership.
- **Musical DNA** — Compare two artists through their recorded genres and mutual connections. The visualization is inspired by DNA; it does not measure how the music sounds.
- **Discover** — Choose up to five favorites and find suggestions supported by shared genres or documented connections. Each recommendation comes with a reason you can explore.

## 🔭 A snapshot of the universe

The project uses a curated, frozen dataset—not a complete or live music database.

| In this collection | Count |
| --- | ---: |
| Artists | **890** |
| Core artists | **137** |
| Typed artist connections | **4,318** |
| Release groups | **10,409** |
| Artists with at least one genre label | **697** |
| Track rows | **31,791** |

A pair of artists can have more than one connection type. Release groups include selected albums, singles and EPs; the track rows come from selected editions and are not a complete discography. These figures come from the [validated analytical data](data/analysis/) and [frozen snapshot manifest](data/frozen_manifest.json).

## 🪐 Turning music data into an experience

The data work starts with **MusicBrainz IDs**: stable identifiers that let me connect artist profiles, releases, recording credits and relationships. I kept recording co-credits, release-group co-credits and group memberships separate, with source evidence attached to the graph. A shared credit does not tell us each artist's role, and a shared release credit does not prove that two artists appear together on a particular recording.

For **Musical DNA**, I use Jaccard overlap to compare genre identifiers and distinct artist neighbors. If the information needed for a comparison is missing, the experience says so instead of presenting a misleading zero.

For **Discover**, I use a refined, evidence-backed mix of genre and network signals. When both contribute, the existing model weights them **55% and 45%** respectively—an experimental, hand-selected split that has not been empirically optimized. It also discounts broad genres and highly connected candidates. For multiple favorites, I combine their saved recommendation ranks and exclude the artists already selected. These are practical heuristics, not predictions of what someone will enjoy.

The site is built with **React, TypeScript, Vite and Three.js**. I used **Python and SQLite** for the data extraction and processing, and prepared compact JSON assets that load as needed. The finished frontend is static and hosted on **GitHub Pages**, with no permanent application backend.

## 📡 Working with the data

MusicBrainz's API was useful for the initial targeted collection, but repeated service errors made it unreliable for finishing the full core catalog. I moved to an official MusicBrainz core database snapshot: after checking its published SHA-256 checksum, I used a streaming Python pipeline with SQLite staging to extract the records needed for the existing artist set. This kept the project focused without importing the entire database into PostgreSQL.

The MusicBrainz snapshot is dated **26 December 2026**, and the Wikidata genre cache is dated **28 December 2026**. Raw dumps and local caches are not part of the published repository. The [extraction report](docs/musicbrainz_dump_extraction_report.md) describes the process and its limits.

## 🎵 Sources, credits and context

- **[MusicBrainz](https://musicbrainz.org/)** provides the core artist, release and relationship metadata. Its core data is released under **CC0**.
- **[Wikidata](https://www.wikidata.org/)** provides genre statements, joined to artists by their existing identities. Wikidata's structured data is released under **CC0**.
- **[Wikimedia Commons](https://commons.wikimedia.org/)** provides artist photographs. Each image has its own attribution and license; credits are available in the experience and documented in [photo credits](web/PHOTO_CREDITS.md). When an eligible photo is missing or cannot load, the site uses an abstract avatar.

The collection has real gaps. Artist profiles, releases, tracklists, genres and connections are incomplete, and coverage is uneven—especially for peripheral artists and guest appearances. Some acquisition requests failed. Missing information doesn't mean a release or connection doesn't exist; it means it isn't available in this snapshot.

I also don't have acoustic features, streaming popularity or individual listening behavior in this dataset. The comparisons and recommendations should be read as **ways to explore the available metadata**, not as measures of sonic similarity, popularity or personal taste. ListenBrainz-derived results with unresolved redistribution terms are excluded.

## 🧪 What I checked—and what I'd improve

I validated the frozen data hashes, artist identifiers, graph endpoints and source evidence, along with release and track counts. Frontend checks cover the search and selection rules, shortest paths, Musical DNA metrics, recommendation ranking, image metadata and initial rendering. The [refinement report](docs/analytical_refinement.md) documents the tests and their limits.

The recommendation model still needs human relevance testing. In one small held-out exercise involving 30 selected recording-credit pairs, the refined hybrid model had **0 top-ten hits**. That is a limited credit-prediction test—not a measure of listening preference—but it's a useful reminder not to oversell the results.

I'd like to improve artist and release coverage, review recommendations with listeners, and keep refining accessibility, mobile interaction and 3D performance. I'd also like to add screenshots once I can capture the live interface directly.

## 🚀 Run it locally

You'll need **Node.js 24 or newer**.

```sh
git clone https://github.com/MiladNooraei/the-sound-universe.git
cd the-sound-universe/web
npm ci
npm run dev
```

Run `npm run build` from `web/` for a production build. See the [frontend README](web/README.md) for validation commands, the [Musical DNA methodology](web/MUSICAL_DNA.md) and the [Discover methodology](web/DISCOVER.md) for more detail.

---

For me, this project is a way to bring two things I enjoy together: the feeling of finding music that surprises me, and the curiosity to understand the connections behind it. I hope it gives you a reason to follow a new path through the music you love.

**[Explore the universe ↗](https://miladnooraei.github.io/the-sound-universe/)** · **[Visit my portfolio ↗](https://miladnooraei.github.io/milad-portfolio/)**
