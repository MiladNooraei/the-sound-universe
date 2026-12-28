#!/usr/bin/env python3
"""Back up the current export and atomically replace its files with a validated candidate."""
import os
import shutil
from dump_extract import ROOT,RAW
from validate_dump_candidate import main as validate

def main():
    validate()
    original=ROOT/'data/processed/core';candidate=RAW/'candidate';backup=RAW/'processed_core_before_dump'
    if backup.exists():raise RuntimeError('Prior backup already exists; refusing to overwrite it')
    shutil.copytree(original,backup)
    files=list(candidate.glob('*.json'));previous={p.name for p in original.glob('*.json')}
    try:
        for source in files:
            target=original/source.name;temporary=target.with_name(target.name+'.tmp')
            shutil.copy2(source,temporary);os.replace(temporary,target)
    except BaseException:
        for target in original.glob('*.json'):
            if target.name not in previous:target.unlink()
        for source in backup.glob('*.json'):shutil.copy2(source,original/source.name)
        raise
    print('Installed validated candidate; prior export retained at',backup)
if __name__=='__main__':main()
