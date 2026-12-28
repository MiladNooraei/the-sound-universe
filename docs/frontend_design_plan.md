# The Sound Universe — UI/UX design plan

**Status:** design proposal for review. No interface, new dataset or deployment is included. The plan uses the frozen 890-artist snapshot, existing analytical outputs and the limitations in [analytical_refinement.md](analytical_refinement.md).

## Creative concept

**Every artist is part of a bigger musical universe. How far can your favorite artist take you?**

The site is a personal journey through a musical night sky: find an artist, see the connections around them, follow a path, compare two profiles, then discover a new direction. It should feel like an inviting music product: confident visual hierarchy, tactile controls, short language and a sense of wonder. The data supplies the connections; the interface makes their meaning easy to inspect.

The visual metaphor is a **listening observatory**. A dark, atmospheric canvas holds bright artist stars and thin, deliberate connection lines. Surfaces feel like illuminated glass, but remain opaque enough for readability. Motion reveals an action—selecting, connecting, comparing—rather than running as a permanent spectacle. This is original abstract artwork, not a star map presented as real astronomy.

**Distinct from Melbourne in Motion:** its existing project uses a restrained dark city-data aesthetic, fine rules, Inter/Georgia typography and an amber accent. This project uses a deeper violet-black universe, electric blue and pink light, larger expressive sans-serif typography, rounded music-product controls and constellation-based navigation. Avoid reusing Melbourne in Motion's layout, typography pairing, maps or chapter visual language.

## Design principles

1. **One clear action per view.** Search, explore, connect, compare or discover; supporting controls stay secondary.
2. **Wonder with orientation.** Begin with a curated view, visible labels for the current task and a way back—not a wall of moving nodes.
3. **Show the reason.** Every visible connection and recommendation can reveal its source; a credit is not automatically a shared performance.
4. **Unknown is allowed.** Missing genres, paths, dates and recommendations have designed states, never invented values.
5. **The experience is optional, not the information.** Search, lists, paths and artist details work without WebGL, fine pointer control or animation.

## Visual identity and tokens

These are proposed starting values; test contrast on the actual rendered backgrounds and adjust as needed. Use gradients and glows behind content, never as the only indication of a state.

| Token | Proposed value | Use |
| --- | --- | --- |
| `space-950` | `#080718` | Page canvas and safe dark backdrop. |
| `space-900` | `#11102B` | Elevated cards and navigation. |
| `space-800` | `#201B3E` | Hover and selected surfaces. |
| `starlight` | `#F8F6FF` | Primary text. |
| `mist` | `#CBC7DB` | Supporting text; verify contrast in each context. |
| `violet` | `#B99AFF` | Primary accent and focus indicator on dark surfaces. |
| `electric` | `#79C9FF` | Links, search focus and connection highlights. |
| `nova` | `#FF8FCB` | Selected artist and limited emphasis. |
| `border` | `#514C6B` | Card boundaries and dividers. |
| `success / caution` | `#8BE3C0` / `#FFD28B` | Status with text and icon, never color alone. |

**Type:** use one licensed, self-hostable expressive geometric sans for headlines and a highly legible sans for body and UI; for a low-complexity first build, consider a single variable font with distinct weights and a system fallback. Confirm font licence and subset before shipping. Suggested scale: desktop hero `clamp(48px, 6vw, 88px)`, page title `clamp(32px, 3vw, 48px)`, section 24–28px, body 16–18px, label at least 14px. Avoid putting small text on animated imagery.

**Shape and light:** cards 20–24px radius, pill buttons, 1px quiet borders, soft radial color fields and a restrained glow around the active star. Use 8px spacing increments; max readable text width about 65 characters. Treat community colors as navigation aids only: provide labels/patterns and do not name them as genres. Gradients are decoration, not meaning.

**Imagery:** first release uses original SVG/CSS star fields, orbital rings, generated abstract color fields and typographic artist monograms. Artist photos, logos, album art, lyrics and recordings require separately checked rights; a MusicBrainz ID does not grant them. All core interactions must work with abstract artwork, so missing licensed imagery does not block the product.

## Sitemap and navigation

| View | Primary action | Direct destination |
| --- | --- | --- |
| 00 Enter the Universe | Search for an artist | Home / search |
| 01 Artist Galaxy | Explore an artist's connections | Galaxy, optionally focused on an MBID |
| 02 Artist Explorer | Explore a selected artist | Artist profile by MBID |
| 03 Six Degrees | Connect two artists | Path finder with optional selected pair |
| 04 Musical DNA | Compare two artists | Comparison with optional selected pair |
| 05 Discover | Find related artists | Recommendations from one or more chosen artists |
| About the data | Understand sources and limits | Methodology, accessible from footer and contextual details |

**Navigation shell:** wordmark at left; desktop navigation for Galaxy, Artists, Six Degrees, DNA and Discover; a persistent compact search. Home introduces a guided sequence of five experience cards but all destinations are independently reachable. On mobile, use a compact header and an accessible menu; keep search and the current primary action easy to reach without reserving a permanent oversized navigation bar. Numbering is atmospheric orientation, not a required sequence.

**Deep links:** use stable MBIDs in shareable URLs, with optional route parameters for selected artists and mode. For GitHub Pages project hosting, a hash-based client router is the simplest reliable first option for direct refresh and sharing, for example `#/artist/<mbid>` and `#/connect?a=<mbid>&b=<mbid>`. Unknown or malformed IDs lead to a helpful not-found state with search. Do not store private preferences in a share URL automatically; a user explicitly chooses to share it.

**Journey continuity:** preserve a selected artist during in-site navigation and use optional deep-link parameters to prefill the next view. A small contextual action on artist cards—“Explore connections”, “Find a path”, “Compare” or “Discover related artists”—moves the user forward. Browser back must restore route and selection. In-memory state is sufficient; optional local storage for display/motion preference is separate from artist choices and requires a clear reset.

## 00 — Enter the Universe

### Desktop composition

1. **Header:** wordmark, five navigation links, search icon/button.
2. **Hero:** left-aligned text and artist search; right side an original abstract constellation/orbital illustration. The visual is decorative and does not imply a specific artist relationship. Hero remains useful if animation or WebGL is unavailable.
3. **Guided paths:** five compact illustrated cards, each with one sentence and a direct link. They are a choice, not a forced tutorial.
4. **Invitation:** one contextual sample link into an existing artist, using a real frozen MBID at implementation time; no invented “trending” list.
5. **Footer:** About the data, accessibility/motion control, source links and snapshot date.

### Proposed copy

> **Your music has a universe.**<br>
> Every artist is connected to a bigger musical story. Pick a favorite and see where the connections lead.

Search label: **“Find an artist”**; placeholder: “Search artists”. Primary button: **“Explore the galaxy”**. Secondary text link: **“How it works”**. Result row: artist name, optional type or genre only where known; select to open their profile, with an explicit “View in galaxy” action.

Guided cards: **“Explore the galaxy”** / “See artists and the connections between them.” **“Meet an artist”** / “Explore their releases and connections.” **“Find a path”** / “Connect two artists, one step at a time.” **“Compare their DNA”** / “Compare genres, releases and connections.” **“Discover someone new”** / “Find artists connected to your favorites.”

**Search states:** show popular-looking examples only as editorially named examples, never as measured popularity. Empty input: “Start with an artist you love.” No match: “No artist found in this universe. Try another name.” Loading: “Opening the universe…” with a static placeholder and announced status. Error: “We couldn’t load the artist list.” Offer **Retry**. Keep search usable through keyboard arrows, Enter, Escape and an accessible combobox pattern.

## 01 — Artist Galaxy

**Purpose:** explore a small neighborhood in the 890-artist graph. **Primary action:** select a star or search for an artist.

**Desktop hierarchy:** full-height canvas below the header; top-left title “Explore the galaxy” and search; a compact filter button; bottom-left a one-line control hint; right-side artist preview panel after selection. Start with core artists or an intentionally small curated subset, not all 890 labels and 4,318 lines. Render additional neighbors when an artist is selected. Show the selected name and immediate neighbors only; labels for other nodes appear on hover/focus or at an appropriate zoom. Draw only the focused neighborhood's links by default. Use a short, dismissible first-visit hint: “Drag to look around. Select a star to explore.”

**Controls:** drag orbit, wheel/trackpad zoom, reset view; visible **Zoom in**, **Zoom out**, **Reset** and **List view** buttons with accessible names. On touch, drag to orbit and pinch to zoom only within the canvas; do not hijack normal page scrolling. Offer **Filters** in a collapsible panel: core/all and connection type first; genre after a compact build-time index exists. Community groups may be colored but are labeled “Connection groups”, never inferred as genres.

**Artist preview:** name, available genre chips, short observed-facts line only if data exists, and two actions: **“Open artist”** and **“Find a connection”**. A neighbor list shows relation labels such as **“Shared recording credit”**, **“Shared release credit”** or **“Member of group”**. Selecting a connection opens **“Why connected?”** with an evidence title and source link. Preserve the distinction between recording credits, release-group credits and membership.

**States:** no selection: “Choose a star to begin.” No eligible neighbors: “No documented connections are available here yet.” Filter produces no results: “No artists match these filters” with **Clear filters**. Loading: static star-map skeleton plus “Mapping artists…”. On WebGL failure or lower-powered devices: render the same searchable, filterable artist and connection list; an optional simple 2D layout can follow later. Do not block access behind a compatibility modal.

## 02 — Artist Explorer

**Purpose:** understand one artist and continue exploring. **Primary action:** browse their releases and connections.

**Hierarchy:** compact back/breadcrumb → artist hero with monogram/abstract halo, name, verified available facts and genre chips → **Explore connections** / **Compare** actions → release section with Album / Single / EP filters → selected release detail and tracklist → documented connections → related-artist suggestions with reasons → next-experience links. Use a horizontal career timeline only when enough dated release groups exist; it is a timeline of available releases, not a biography or complete career record. Year-only and month-only dates retain their precision; undated entries sit in an **“Date not available”** group.

Display **“Selected releases”** and a quiet **“About this data”** disclosure. A release-group card is not a song; a track row is not necessarily a complete discography. Distinguish **“Official release found”** from **“Official status not confirmed”**. Tracklists are from one selected official edition; label them accordingly. Avoid biographical prose, artist portraits, popularity rankings or total career claims not present in the data.

**States:** unknown genre: “Genre information isn’t available.” No dated releases: “No dated releases are available in this snapshot.” Track shard unavailable: preserve the artist page and offer **Retry tracks**. No connections: “We haven’t found a documented connection in this snapshot.”

## 03 — Six Degrees of Music

**Purpose:** reveal an evidence-backed route. **Primary action:** **“Find a connection”**.

**Hierarchy:** heading **“How are they connected?”** → two labeled searchable artist selectors with swap button → primary action → path canvas/list → hop-by-hop explanation → actions to open an artist, compare the pair or choose another pair. Default to **recording credits + group membership**, clearly labeled; an optional advanced switch can include official release-group co-credits. The default avoids describing all links as collaborations. Explain modes in a sentence: “Paths use the connections available in this collection.”

**Result:** show artist cards in a line on desktop and a vertical stepper on mobile. Animate each hop in order only after the path is computed. Every hop displays its own type and evidence, e.g. **“Shared recording credit · One Kiss”** with a source link, or **“Member of group”**. Do not call a release-group co-credit a recording collaboration. Path length is the shortest hop count under the selected edge policy, not the strongest or only possible route.

**States:** no pair: “Choose two artists to see a connection.” Same artist: “Choose two different artists.” No path: “No connection found in this collection. Try including release credits or choose another artist.” In the recording-only mode, do not silently broaden the search. On errors, retain both selections and offer retry.

## 04 — Musical DNA

**Purpose:** compare two artists' available metadata. **Primary action:** **“Compare artists”**.

**Hierarchy:** two searchable artist selectors → comparison header with artist monograms and **“A comparison of genres, releases and connections”** → three compact sections: **Shared genres**, **Release patterns**, **Connections** → actions to find their path or explore related artists. Use clear paired chips, small stacked bars or a simple shared-list design; avoid a radar chart that implies unsupported sound attributes. If scores are displayed, show labels and source descriptions instead of an unexplained overall percentage.

- **Genres:** shared labels and artist-specific labels, with “Based on available Wikidata labels.” A missing label set shows “Not enough genre information.”
- **Releases:** compare observed official release-group types or decades only when both artists meet the current model's three-observed-group minimum. Say **“Based on selected releases in this collection”** and show counts; never call this full output or popularity.
- **Connections:** shared neighbors and any direct typed relationship, each inspectable. Do not use the word “sounds like.”

No energy, danceability, valence, acousticness, mood or listening-history dimensions. Empty, one-sided and partial comparisons must remain useful, with missing sections marked **“Not enough information”**, not a zero-length bar.

## 05 — Discover

**Purpose:** find a next artist from the user's chosen favorites. **Primary action:** **“Find artists”**.

**Hierarchy:** heading **“Where will your music take you?”** → select one to five artists using the shared search and removable chips → primary action → recommendation cards → optional **“Why these artists?”** details and links to Galaxy/Explorer. Choices are made locally in the browser; do not imply that the site knows the user's listening history. Default to the conservative refined hybrid, with an optional **Core artists only** switch and an optional **By shared genres / By connections** control for interested users. Label all three as different explanations, not interchangeable similarity measures.

**One selection:** use its precomputed refined recommendations. **Multiple selections:** combine the already available ranked lists locally using reciprocal-rank aggregation: sum `1 / (10 + rank)` across selected artists' lists where rank starts at 1. Deduplicate by MBID, remove selected seeds, break exact ties by name then MBID, and show which selected artist(s) support each result. By default require a result to appear in at least two selected artists' lists; if none qualifies, say **“No shared suggestions yet”** and offer separate per-artist lists. The constant and consensus rule are design choices to test, not trained relevance weights; scores from different numbers of selections are not comparable. Do not average raw scores as though they were calibrated or imply a trained taste profile. A candidate's explanation must refer to actual shared specific genres and/or an existing typed connection path. Show fewer results when evidence is thin; no invented fallback, random “popular” picks or broad-genre-only result.

**Recommendation card:** monogram/abstract light, artist name, short reason such as **“Shares indie rock with [artist]”** or **“Connected through a shared recording credit”** only if the specific source supports it. **“See why”** opens edge evidence and source; shared-neighbor claims show both typed hops. If genre and connection both apply, show both as separate reasons. Indicate **“Limited information”** where the model marks it. Keep long analytical caveats in a detail disclosure and About the data.

**States:** no favorites: “Choose an artist to begin.” No evidence: “There isn’t enough information for a confident suggestion yet. Try another artist.” For a mix of supported and unsupported favorites, identify which selections could not contribute. Loading: a small set of card skeletons; failure: “We couldn’t load recommendations” plus **Retry**. Do not fill empty cards with fabricated results.

## Methodology without interrupting the experience

A persistent footer link opens **About the data** with four short sections: sources and snapshot date; what a connection means; how recommendations and metadata comparisons work; missing data and rights. Link the detailed [analytical modeling](analytical_modeling.md), [refinement evaluation](analytical_refinement.md) and [extraction report](musicbrainz_dump_extraction_report.md) for readers who want methods. Explain that MusicBrainz core and Wikidata structured statements are CC0, that genres are community-maintained and imperfect, and that the data does not include audio features, streaming popularity or individual listening histories. A link or accessible disclosure next to a sensitive claim opens the relevant short explanation without navigating away.

## Interaction and motion system

| Moment | Default behavior | Reduced-motion behavior |
| --- | --- | --- |
| Initial entry | Subtle gradient and a brief opacity reveal; no forced intro. | Render the final state immediately. |
| Hover/focus | A restrained color/border change and small glow; focus ring remains prominent. | Same non-spatial feedback, no pulsing. |
| Select artist | Ease the camera to the focused neighborhood in roughly 400–600ms; panel appears with a short fade. | Move directly to the final framing or stay in list view; show panel immediately. |
| Find a path | Reveal steps in order over a short sequence; every step is already in the accessible result list. | Show the complete path immediately. |
| Route change | Quick cross-fade or no transition when it slows reading. | Immediate change; preserve focus. |

No constant camera rotation, flashing, strobing, loud audio, scroll-jacking or mandatory animation. Respect `prefers-reduced-motion` at startup and offer an in-app **Reduce motion** control that can also disable camera movement. Persist only this display preference if useful. [W3C guidance](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions.html) supports letting users disable nonessential interaction motion.

## Responsive and accessible behavior

| Viewport / capability | Layout and interaction |
| --- | --- |
| Wide desktop, about 1200px+ | Hero split 45/55; Galaxy canvas plus right preview panel; comparisons side by side. |
| Tablet, about 768–1199px | Reduced header links, narrower detail panel or bottom drawer; cards in two columns; controls remain visible. |
| Mobile, below about 768px | Single-column reading, search-first header, Galaxy fills a bounded viewport with a draggable **details bottom sheet** that never traps the canvas. Comparison columns stack, path becomes a vertical stepper, filters use a labeled sheet. |
| Reduced motion / low-power | Static hero, simpler particles or none, direct transitions, lower pixel ratio and optional 2D/list view. |
| No WebGL / keyboard / screen reader | Searchable artist list and relationship list with the same IDs, filters, path explanations and source links; 3D is supplementary. |

Use semantic landmarks, headings and native buttons; implement dialogs/comboboxes with accessible labels, visible focus, predictable focus return and Escape behavior. Provide a skip link and meaningful page titles. Do not put hundreds of off-screen canvas nodes in the tab order; use the accessible list/search to choose a node and announce selection changes. Ensure every tooltip is available on focus/tap and not hover-only. Target at least 44×44 CSS pixels for primary touch targets, 200% text zoom and reflow, and WCAG 2.2 AA contrast: at least 4.5:1 for ordinary text and 3:1 for large text, verified against the rendered background. See [W3C contrast guidance](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html). Provide non-color cues for connection types and selection.

## Practical frontend architecture

**Recommended stack:** React + TypeScript + Vite for a static app; Three.js via React Three Fiber for the galaxy only, loaded on demand. Use ordinary CSS and design tokens initially; a large component framework, backend, authentication, global state library or animation suite is not required. React state plus a small shared selection context is sufficient. Use CSS transitions for most UI motion and a small camera interpolation utility. Pin compatible versions after implementation review. React Three Fiber is a renderer for Three.js; match compatible React/Fiber versions according to its [official guidance](https://r3f.docs.pmnd.rs/getting-started/introduction).

**Proposed feature boundaries:**

```text
app/                 shell, hash routing, accessibility preferences
components/          search, artist card, chips, evidence drawer, states
features/galaxy/     3D canvas, camera controls, 2D/list fallback
features/artists/    profiles, releases and selected tracklists
features/paths/      edge-policy selector and breadth-first path search
features/dna/        metadata comparison presentation
features/discover/   local rank aggregation and evidence explanations
data/                manifest loader, shard cache, lookup and validation
```

The Python analytical scripts remain the source of truth for generated assets. The frontend reads static JSON only. Copy the approved generated lazy assets into the eventual static build without exposing raw archives, caches or ListenBrainz results. Treat data parsing as fallible: validate manifest version and key fields; show recoverable errors rather than blank screens.

### Data loading and concrete limitations

Use the existing [lazy manifest](../data/analysis/lazy/manifest.json), not the full 28.6 MB analytical bundle at startup:

1. **Home search:** load `galaxy_nodes.json` (~142 KB) when search is used; it has names and MBIDs. Do not preload Three.js or all artist shards for the hero.
2. **Galaxy:** load `galaxy_nodes.json` and `galaxy_edges.json`, and `genres.json` when genre labels are needed. Together these are about 896 KB uncompressed. Edges contain numeric IDs, endpoint MBIDs, types and strengths, **not evidence**. Fetch `edge_evidence/{edge_id_mod_16_hex}.json` only when a selected edge, path or recommendation needs an explanation.
3. **Artist:** fetch `artists/{first_mbid_hex}.json`; it contains that artist's profile, observed features, release-group IDs and refined recommendation modes. Cache loaded shards in memory per session. Fetch `catalog/{first_release_group_mbid_hex}.json` only for visible release groups/tracklists; group selected IDs by shard and deduplicate concurrent requests. The current shard holds multiple artists or groups, so one selection may load more than one record.
4. **Genre filtering:** the initial galaxy node payload contains no genre membership. During a later frontend build, generate a compact MBID-to-genre filter index from the already frozen artist assets, or defer filtering until the required artist shards are loaded. Do not assume `galaxy_nodes.json` already contains genres. The index must be derived locally and covered by the existing frozen source hashes.
5. **Paths:** run client-side BFS on eligible edges with the selected type policy, then fetch only the evidence shards for the resulting hops. No runtime API is required. Path computation can begin synchronously at this graph size; move it to a Web Worker only if profiling shows a main-thread problem.
6. **DNA/Discover:** use the selected artists' shard features and precomputed refined recommendations. Pairwise comparison code must reproduce the documented formulas and minimum-data rules; multiple-favorite aggregation is a small frontend-only combination of stored ranks, not a new trained model.

The current analytical graph contains 50 isolates under the stricter edge policy, including seven core artists. Genre-only information exists for all core artists, but the refined model intentionally returns no suggestion for ADÉLA because one broad label and no eligible connections do not justify a result. Design for these real states.

### Performance and delivery

Start with an artist-count and line budget, not an assumption that all nodes and labels are visible. Use instanced points, shared materials and a batched line representation; avoid a DOM element or separate mesh per graph label. Render on demand when the camera or state changes where practical; pause decorative effects in hidden tabs and cap device pixel ratio. Use a static hero illustration so the home page can load without the 3D engine. Test on mid-range mobile devices, reduced-motion settings and a low-power laptop. [React Three Fiber's performance guidance](https://r3f.docs.pmnd.rs/advanced/scaling-performance) discusses instancing and demand-based rendering.

Initial performance targets for testing, not guarantees: interaction feedback within 100ms, first meaningful search without waiting for the 3D bundle, and an interactive focused galaxy that aims for 60fps on capable desktop hardware and remains usable at 30fps on representative mobile devices. Measure actual data transfer, JavaScript parse time, memory, cold/warm cache and long tasks; reduce visual density or default to list/2D if the device cannot maintain a usable experience. No service worker is required for the first version.

For the proposed GitHub Pages project URL, configure Vite's `base` for the repository path and test direct hash links and refresh in a production build. [Vite's deployment guide](https://vite.dev/guide/static-deploy.html#github-pages) documents the project-path requirement. **Repository privacy and site visibility are different:** GitHub states that Pages from a private repository depends on the account plan, and a published site may be publicly accessible; verify the account's options and the intended audience before any future deployment. See [GitHub's Pages publishing guidance](https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site). No deployment is authorized by this plan.

## Phased implementation roadmap

1. **Design prototype:** agree on type, color and motion tokens; create static responsive mockups for home, focused Galaxy and artist profile using abstract visuals. Test contrast, copy and keyboard flows before implementing advanced graphics.
2. **Static shell and data contract:** implement navigation, accessible search, selection state, shard loader, retry/empty states and About the data. Verify the frozen snapshot and base-path/deep-link behavior locally.
3. **Explorer and paths:** build artist pages, selected release/track views, list-based Galaxy fallback and evidence-backed BFS. These give the project useful behavior before 3D is added.
4. **Galaxy:** add lazy-loaded 3D visualization, focused neighborhoods, camera controls and responsive detail panel. Profile on desktop/mobile; retain the accessible list as an equal route.
5. **DNA and Discover:** add metadata comparisons and explainable refined recommendations; implement local multi-favorite rank aggregation. Test sparse artists and conduct an editorial relevance review before describing suggestions as high quality.
6. **Polish and review:** cross-browser, keyboard/screen-reader, reduced motion, touch, loading/failure, privacy/licence and performance checks. Measure final bundle and data transfer. Review with the project owner before any separately authorized launch work.

## Decisions for design review

- Approve the observatory visual direction, accent palette and original abstract artwork approach.
- Choose whether the first Galaxy opens on a curated core overview or immediately asks for an artist; both remain searchable.
- Confirm whether the default path policy includes group membership alongside recording credits, with release-group credits opt-in.
- Approve the cautious refined recommendation presentation and multi-favorite rank aggregation, understanding the weak held-out credit results and empty-evidence cases.
- Confirm the desired balance between mobile Galaxy canvas and the list-first fallback after testing an interactive prototype.
