# The Sound Universe frontend

The static frontend uses the frozen analytical dataset. From this directory, run `npm ci` and `npm run dev` for a local preview, or `npm run build` for a production build in `dist/`. Run `node scripts/test-shell.mjs`, `node scripts/test-constellation.mjs` and `node scripts/test-phase3.mjs` after the data preparation step for graph and catalog contract checks (Node 24 or newer).

The development and build commands copy the existing `data/analysis/lazy/` assets into the ignored `public/data/` directory and derive compact release-summary shards. Search loads the small artist index; graph edges, artist details, release summaries, tracklists and evidence load as needed. Hash-based links open in-page experiences and preserve artist selection; relative asset paths support project-subdirectory hosting.

The Artist Explorer, accessible Galaxy list and Six Degrees use real frozen data. Six Degrees shows an illustrative 3D path and accessible text alternative. Shortest paths default to recording credits and group memberships; release-group credits can be included explicitly. Release status, missing data and the distinction between credit types remain visible. The 3D Galaxy is the single-page centerpiece, with fullscreen, an accessible list and a WebGL fallback. Musical DNA comparison and Discover recommendations are planned for later phases. No listening, acoustic or popularity data is implied.

Artist thumbnails are fetched lazily from Wikimedia Commons using the individually attributed manifest. See [PHOTO_CREDITS.md](PHOTO_CREDITS.md) for the identity checks, licenses and known limitations. Run `node scripts/test-images.mjs` to validate the local manifest.
