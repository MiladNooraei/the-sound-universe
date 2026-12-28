# Musical DNA methodology

Musical DNA compares the frozen collection's Wikidata genre identifiers and the graph's documented artist links. It does not use acoustic measurements, listening behavior or popularity.

The audited snapshot contains 890 artists: 697 have at least one genre label, including all 137 core artists. The graph has 4,318 typed edges (2,332 recording co-credits, 1,836 release-group co-credits and 150 memberships); 840 artists, including 130 core artists, have at least one observed neighbor. Missing data is common and does not establish that an artist has no genre or relationship.

- **Genre overlap:** Jaccard similarity of unique Wikidata genre IDs, `|A ∩ B| / |A ∪ B|`. A zero is displayed only when both artists have genre IDs but none match. If either lacks genre data, comparison and unique-to-each claims are unavailable.
- **Network overlap:** Jaccard similarity of unique neighboring artist MBIDs across the three graph relationship types. Multiple edge types to the same neighbor count once. The selected artists are excluded from each other's neighbor sets so a direct link is not counted as a mutual neighbor. If either has no observed neighbors remaining after the selected pair is excluded, the metric is unavailable. When both have observed neighbors, zero represents no shared observed neighbors.
- **Mutual connections:** only artists connected to both selections in the frozen graph. Each side's typed evidence can be opened independently. A shared release credit does not prove a shared recording, and a credit does not identify the artist's role.

Both values are descriptions of overlapping metadata, not calibrated overall similarity, sonic similarity, compatibility, or a recommendation. Missing or incomplete credits, uneven artist coverage, broad genres and graph boundary effects can influence the results. The helix is a decorative representation and encodes no additional measurements. Artist photo credits and license links accompany portraits.
