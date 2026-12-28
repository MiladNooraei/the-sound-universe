#!/usr/bin/env python3
"""Freeze the existing preliminary peripheral node IDs before rebuilding."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
target = root / 'data/peripheral_candidates.json'
if target.exists():
    raise SystemExit('Peripheral candidate list already exists; not overwriting it.')
artists = json.loads((root / 'data/processed/core/artists.json').read_text())
target.write_text(json.dumps(sorted(a['mbid'] for a in artists if not a['core']), indent=2) + '\n')
