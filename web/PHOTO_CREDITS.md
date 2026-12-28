# Artist portraits

`public/artist-images.json` is a snapshot of Wikimedia Commons image metadata. On 29 December 2026, the acquisition script checked existing Wikidata artist items against their MusicBrainz artist ID (P434), then queried the selected Wikidata image (P18) and the individual Commons file's imageinfo and license metadata. The manifest contains 669 images, covering 136 of 137 core artists. It records the Commons file and thumbnail URLs, artist attribution, license name and license URL. The images themselves are hosted by Wikimedia and are not bundled in this repository.

The script accepts only CC BY, CC BY-SA, CC0 and public-domain entries with usable creator and source metadata. Credits link to the image's Commons page and, when available, its license; circular previews indicate that the image is cropped for display. Commons metadata is community-maintained and can change; automated metadata and identity checks do not replace a visual review of every portrait or independent verification of every upload. Missing, unavailable or excluded images use an original abstract avatar.

Thumbnails load lazily from Wikimedia's image servers, so displaying them requires an internet connection and makes a request to Wikimedia. A failed request falls back to the avatar. To deliberately refresh the manifest, run `python3 scripts/fetch-commons-images.py` from `web/`; the script does not run during normal builds.

References: [Commons machine-readable image metadata](https://commons.wikimedia.org/wiki/Help:Machine-readable_data), [Wikimedia attribution guidance](https://attribution.wikimedia.org/attribution-signals/license.html).
