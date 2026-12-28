#!/usr/bin/env python3
"""Checkpointed MusicBrainz extraction: identity, credit and release-group stages."""
import argparse
import hashlib
import json
import pathlib
import resource
import shutil
import sqlite3
import tarfile
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/raw/musicbrainz/20261226-002605'
DUMP = RAW / 'mbdump.tar.bz2'
FREEZE = RAW / 'frozen_artists.json'
DB = RAW / 'staging.sqlite3'

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b''): h.update(block)
    return h.hexdigest()

def checksum():
    lines = (RAW / 'SHA256SUMS').read_text().splitlines()
    expected = next(line.split()[0] for line in lines if line.split()[-1].lstrip('*') == DUMP.name)
    actual = digest(DUMP)
    if actual != expected: raise RuntimeError('Archive SHA-256 does not match official checksum')
    return actual

def decode_field(field):
    """Decode PostgreSQL COPY text escapes after splitting on literal tabs."""
    if field == b'\\N': return None
    if b'\\' not in field: return field.decode('utf-8')
    out = bytearray(); i = 0
    escapes = {ord('b'):8, ord('f'):12, ord('n'):10, ord('r'):13, ord('t'):9, ord('v'):11, ord('\\'):92}
    while i < len(field):
        c = field[i]; i += 1
        if c != 92: out.append(c); continue
        if i == len(field): raise ValueError('Malformed trailing COPY escape')
        c = field[i]; i += 1
        if c in escapes: out.append(escapes[c])
        elif c in b'01234567':
            digits = bytes([c])
            while i < len(field) and len(digits) < 3 and field[i] in b'01234567':
                digits += bytes([field[i]]); i += 1
            out.append(int(digits, 8) & 255)
        elif c == ord('x'):
            digits = b''
            while i < len(field) and len(digits) < 2 and field[i] in b'0123456789abcdefABCDEF':
                digits += bytes([field[i]]); i += 1
            if not digits: raise ValueError('Malformed hex COPY escape')
            out.append(int(digits, 16))
        else: out.append(c)
    return out.decode('utf-8')

def rows(member):
    for number, line in enumerate(member, 1):
        if number % 100000 == 0:
            free = shutil.disk_usage(RAW).free
            if free < 20 * 1024**3: raise RuntimeError('Less than 20 GiB free; stopping safely')
            stage_size = sum(p.stat().st_size for p in RAW.glob('staging.sqlite3*'))
            if stage_size > 30 * 1024**3: raise RuntimeError('Staging database exceeds 30 GiB limit; stopping safely')
            print(f'rows={number} staging_bytes={stage_size} free_bytes={free} peak_rss={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}', flush=True)
        yield [decode_field(v) for v in line.rstrip(b'\n').split(b'\t')]

def get_member(name):
    with tarfile.open(DUMP, 'r|bz2') as archive:
        for entry in archive:
            if entry.name == name:
                f = archive.extractfile(entry)
                if f is None: raise RuntimeError('Expected regular archive member: ' + name)
                yield from rows(f)
                return
    raise RuntimeError('Archive missing ' + name)

def get_members(names):
    """Read a set of table members in one sequential decompression pass."""
    remaining=set(names)
    with tarfile.open(DUMP,'r|bz2') as archive:
        for entry in archive:
            if entry.name not in remaining:continue
            f=archive.extractfile(entry)
            if f is None:raise RuntimeError('Expected regular archive member: '+entry.name)
            for row in rows(f):yield entry.name,row
            remaining.remove(entry.name)
            if not remaining:return
    if remaining:raise RuntimeError('Archive missing '+', '.join(sorted(remaining)))

def run_artists(archive_hash):
    start = time.monotonic(); frozen = json.loads(FREEZE.read_text())
    entries = frozen['artists']; ids = {a['mbid'] for a in entries}
    if len(ids) != 890 or sum(a['core'] for a in entries) != 137: raise RuntimeError('Frozen artist set does not match 890/137')
    if shutil.disk_usage(RAW).free < 20 * 1024**3: raise RuntimeError('Less than 20 GiB free; stopping')
    con = sqlite3.connect(DB)
    con.execute('CREATE TABLE IF NOT EXISTS checkpoint (stage TEXT PRIMARY KEY, archive_sha256 TEXT NOT NULL, input_sha256 TEXT NOT NULL, stats TEXT NOT NULL)')
    con.execute('CREATE TABLE IF NOT EXISTS artist_raw (id INTEGER PRIMARY KEY, gid TEXT NOT NULL, fields TEXT NOT NULL)')
    con.execute('CREATE TABLE IF NOT EXISTS artist_redirect (gid TEXT PRIMARY KEY, new_id INTEGER NOT NULL)')
    source_hash = digest(FREEZE)
    old = con.execute('SELECT archive_sha256,input_sha256 FROM checkpoint WHERE stage=?', ('artists',)).fetchone()
    if old == (archive_hash, source_hash): print('Artist stage already checkpointed'); return
    # Redirects must be resolved before the artist scan, as table order is not a join order.
    redirects = {}
    for row in get_member('mbdump/artist_gid_redirect'):
        if row[0] in ids: redirects[row[0]] = int(row[1])
    artist_rows = []
    for row in get_member('mbdump/artist'):
        if len(row) != 19: raise ValueError(f'Unexpected artist column count {len(row)}; schema verification required')
        if row[1] in ids or int(row[0]) in redirects.values(): artist_rows.append((int(row[0]), row[1], json.dumps(row, ensure_ascii=False)))
    with con:
        con.execute('DELETE FROM artist_raw'); con.execute('DELETE FROM artist_redirect')
        con.executemany('INSERT INTO artist_raw VALUES (?,?,?)', artist_rows)
        con.executemany('INSERT INTO artist_redirect VALUES (?,?)', redirects.items())
        stats = {'frozen':len(ids),'artist_rows':len(artist_rows),'redirects':len(redirects),
                 'seconds':round(time.monotonic()-start,1), 'peak_rss_platform_units':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                 'free_bytes':shutil.disk_usage(RAW).free}
        con.execute('INSERT OR REPLACE INTO checkpoint VALUES (?,?,?,?)', ('artists', archive_hash, source_hash, json.dumps(stats)))
    print(json.dumps(stats, indent=2))

def run_credits(archive_hash):
    """Find credits containing a core artist, then retain every member of those credits."""
    start = time.monotonic(); frozen = json.loads(FREEZE.read_text())
    core = {x['mbid'] for x in frozen['artists'] if x['core']}
    con = sqlite3.connect(DB)
    source_hash = digest(FREEZE)
    if con.execute('SELECT archive_sha256,input_sha256 FROM checkpoint WHERE stage=?', ('artists',)).fetchone() != (archive_hash, source_hash):
        raise RuntimeError('Run and verify the artist stage for this snapshot first')
    old = con.execute('SELECT archive_sha256,input_sha256 FROM checkpoint WHERE stage=?', ('credits',)).fetchone()
    if old == (archive_hash, source_hash): print('Credit stage already checkpointed'); return
    core_ids = {row[0] for row in con.execute('SELECT id,gid FROM artist_raw') if row[1] in core}
    core_ids.update(row[1] for row in con.execute('SELECT gid,new_id FROM artist_redirect') if row[0] in core)
    credits = set()
    for row in get_member('mbdump/artist_credit_name'):
        if len(row) != 5: raise ValueError('Unexpected artist_credit_name column count')
        if int(row[2]) in core_ids: credits.add(int(row[0]))
    con.execute('CREATE TABLE IF NOT EXISTS core_credit (id INTEGER PRIMARY KEY)')
    con.execute('CREATE TABLE IF NOT EXISTS credit_name (credit INTEGER NOT NULL, position INTEGER NOT NULL, artist INTEGER NOT NULL, name TEXT, join_phrase TEXT, PRIMARY KEY (credit,position))')
    con.execute('BEGIN')
    try:
        con.execute('DELETE FROM credit_name'); con.execute('DELETE FROM core_credit')
        con.executemany('INSERT INTO core_credit VALUES (?)', ((i,) for i in credits))
        batch = []
        for row in get_member('mbdump/artist_credit_name'):
            if int(row[0]) in credits:
                batch.append((int(row[0]), int(row[1]), int(row[2]), row[3], row[4]))
                if len(batch) >= 10000:
                    con.executemany('INSERT INTO credit_name VALUES (?,?,?,?,?)', batch); batch.clear()
        if batch: con.executemany('INSERT INTO credit_name VALUES (?,?,?,?,?)', batch)
        stats = {'core_artist_ids':len(core_ids), 'credits':len(credits), 'credit_members':con.execute('SELECT COUNT(*) FROM credit_name').fetchone()[0],
                 'seconds':round(time.monotonic()-start,1), 'peak_rss_platform_units':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                 'free_bytes':shutil.disk_usage(RAW).free}
        con.execute('INSERT OR REPLACE INTO checkpoint VALUES (?,?,?,?)', ('credits', archive_hash, source_hash, json.dumps(stats)))
        con.commit()
    except BaseException:
        con.rollback(); raise
    print(json.dumps(stats, indent=2))

def run_groups(archive_hash):
    """Stage release groups whose credits name core artists; retain all type labels."""
    start = time.monotonic(); con = sqlite3.connect(DB); source_hash = digest(FREEZE)
    if con.execute('SELECT archive_sha256,input_sha256 FROM checkpoint WHERE stage=?', ('credits',)).fetchone() != (archive_hash, source_hash):
        raise RuntimeError('Run and verify the credits stage first')
    if con.execute('SELECT archive_sha256,input_sha256 FROM checkpoint WHERE stage=?', ('groups',)).fetchone() == (archive_hash, source_hash):
        print('Release-group stage already checkpointed'); return
    credits = {r[0] for r in con.execute('SELECT id FROM core_credit')}
    con.execute('CREATE TABLE IF NOT EXISTS release_group_raw (id INTEGER PRIMARY KEY, gid TEXT NOT NULL, fields TEXT NOT NULL)')
    con.execute('CREATE TABLE IF NOT EXISTS release_group_secondary (release_group INTEGER NOT NULL, secondary_type INTEGER NOT NULL, PRIMARY KEY(release_group,secondary_type))')
    con.execute('CREATE TABLE IF NOT EXISTS dump_type (kind TEXT NOT NULL, id INTEGER NOT NULL, fields TEXT NOT NULL, PRIMARY KEY(kind,id))')
    con.execute('BEGIN')
    try:
        con.execute('DELETE FROM release_group_raw'); con.execute('DELETE FROM release_group_secondary'); con.execute("DELETE FROM dump_type WHERE kind LIKE 'release_group_%'")
        selected=set();group_batch=[];secondary_batch=[];seen_group=False
        names=['mbdump/release_group','mbdump/release_group_primary_type','mbdump/release_group_secondary_type','mbdump/release_group_secondary_type_join']
        for path,row in get_members(names):
            name=path.rsplit('/',1)[-1]
            if name=='release_group':
                seen_group=True
                if len(row)!=8:raise ValueError('Unexpected release_group column count')
                if int(row[3]) in credits:
                    selected.add(int(row[0]));group_batch.append((int(row[0]),row[1],json.dumps(row,ensure_ascii=False)))
                    if len(group_batch)>=10000:con.executemany('INSERT INTO release_group_raw VALUES (?,?,?)',group_batch);group_batch.clear()
            elif name=='release_group_secondary_type_join':
                if not seen_group:raise RuntimeError('Secondary types precede groups; separate pass needed')
                if int(row[0]) in selected:
                    secondary_batch.append((int(row[0]),int(row[1])))
                    if len(secondary_batch)>=10000:con.executemany('INSERT OR IGNORE INTO release_group_secondary VALUES (?,?)',secondary_batch);secondary_batch.clear()
            else:con.execute('INSERT INTO dump_type VALUES (?,?,?)',(name,int(row[0]),json.dumps(row,ensure_ascii=False)))
        if group_batch:con.executemany('INSERT INTO release_group_raw VALUES (?,?,?)',group_batch)
        if secondary_batch:con.executemany('INSERT OR IGNORE INTO release_group_secondary VALUES (?,?)',secondary_batch)
        stats={'groups':len(selected),'seconds':round(time.monotonic()-start,1),'free_bytes':shutil.disk_usage(RAW).free,
               'peak_rss_platform_units':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
        con.execute('INSERT OR REPLACE INTO checkpoint VALUES (?,?,?,?)', ('groups',archive_hash,source_hash,json.dumps(stats)))
        con.commit()
    except BaseException:
        con.rollback(); raise
    print(json.dumps(stats,indent=2))

def run_releases(archive_hash):
    """Stage editions, status lookup and CC0 release events for selected groups."""
    start=time.monotonic(); con=sqlite3.connect(DB); source_hash=digest(FREEZE)
    if con.execute('SELECT archive_sha256,input_sha256 FROM checkpoint WHERE stage=?',('groups',)).fetchone() != (archive_hash,source_hash):
        raise RuntimeError('Run the groups stage first')
    if con.execute('SELECT archive_sha256,input_sha256 FROM checkpoint WHERE stage=?',('releases',)).fetchone() == (archive_hash,source_hash):
        print('Release stage already checkpointed'); return
    groups={r[0] for r in con.execute('SELECT id FROM release_group_raw')}
    con.execute('CREATE TABLE IF NOT EXISTS release_raw (id INTEGER PRIMARY KEY, gid TEXT NOT NULL, release_group INTEGER NOT NULL, status INTEGER, fields TEXT NOT NULL)')
    con.execute('CREATE TABLE IF NOT EXISTS release_event (release_id INTEGER NOT NULL, country INTEGER, year INTEGER, month INTEGER, day INTEGER, source_table TEXT NOT NULL)')
    con.execute('BEGIN')
    try:
        con.execute('DELETE FROM release_raw'); con.execute('DELETE FROM release_event'); con.execute("DELETE FROM dump_type WHERE kind='release_status'")
        release_ids=set(); releases_batch=[]; events_batch=[]; seen_release=False
        names=['mbdump/release','mbdump/release_country','mbdump/release_unknown_country','mbdump/release_status']
        for path,row in get_members(names):
            name=path.rsplit('/',1)[-1]
            if name=='release':
                seen_release=True
                if len(row)!=14: raise ValueError('Unexpected release column count')
                if int(row[4]) in groups:
                    rid=int(row[0]);release_ids.add(rid)
                    releases_batch.append((rid,row[1],int(row[4]),int(row[5]) if row[5] is not None else None,json.dumps(row,ensure_ascii=False)))
                    if len(releases_batch)>=10000:con.executemany('INSERT INTO release_raw VALUES (?,?,?,?,?)',releases_batch);releases_batch.clear()
            elif name=='release_status':
                con.execute('INSERT INTO dump_type VALUES (?,?,?)',('release_status',int(row[0]),json.dumps(row,ensure_ascii=False)))
            else:
                if not seen_release:raise RuntimeError('Release event precedes release table; needs separate pass')
                if int(row[0]) not in release_ids:continue
                if len(row)!=(5 if name=='release_country' else 4):raise ValueError('Unexpected release event columns')
                country=int(row[1]) if name=='release_country' else None;dates=row[2:] if name=='release_country' else row[1:]
                events_batch.append((int(row[0]),country,*(int(v) if v is not None else None for v in dates),name))
                if len(events_batch)>=10000:con.executemany('INSERT INTO release_event VALUES (?,?,?,?,?,?)',events_batch);events_batch.clear()
        if releases_batch:con.executemany('INSERT INTO release_raw VALUES (?,?,?,?,?)',releases_batch)
        if events_batch:con.executemany('INSERT INTO release_event VALUES (?,?,?,?,?,?)',events_batch)
        stats={'releases':len(release_ids),'release_events':con.execute('SELECT COUNT(*) FROM release_event').fetchone()[0],
               'seconds':round(time.monotonic()-start,1),'free_bytes':shutil.disk_usage(RAW).free,
               'peak_rss_platform_units':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
        con.execute('INSERT OR REPLACE INTO checkpoint VALUES (?,?,?,?)',('releases',archive_hash,source_hash,json.dumps(stats)));con.commit()
    except BaseException:
        con.rollback();raise
    print(json.dumps(stats,indent=2))

def run_tracks(archive_hash):
    """Stage tracks from one deterministically selected official edition per eligible group."""
    start=time.monotonic(); con=sqlite3.connect(DB); source_hash=digest(FREEZE)
    if con.execute('SELECT archive_sha256,input_sha256 FROM checkpoint WHERE stage=?',('releases',)).fetchone() != (archive_hash,source_hash):
        raise RuntimeError('Run the releases stage first')
    if con.execute('SELECT archive_sha256,input_sha256 FROM checkpoint WHERE stage=?',('tracks',)).fetchone() == (archive_hash,source_hash):
        print('Track stage already checkpointed');return
    types={i:json.loads(fields)[1] for i,fields in con.execute("SELECT id,fields FROM dump_type WHERE kind='release_group_primary_type'")}
    subtypes={i:json.loads(fields)[1] for i,fields in con.execute("SELECT id,fields FROM dump_type WHERE kind='release_group_secondary_type'")}
    official={i for i,fields in con.execute("SELECT id,fields FROM dump_type WHERE kind='release_status'") if json.loads(fields)[1]=='Official'}
    excluded={'Compilation','Live','Remix','DJ-mix','Mixtape/Street','Demo','Interview','Spokenword'}
    excluded_groups={gid for gid,typ in con.execute('SELECT release_group,secondary_type FROM release_group_secondary') if subtypes.get(typ) in excluded}
    groups={i for i,fields in con.execute('SELECT id,fields FROM release_group_raw') if (row:=json.loads(fields)) and row[4] is not None and types.get(int(row[4])) in {'Album','Single','EP'} and i not in excluded_groups}
    chosen={}
    for rid,gid,group_id,status in con.execute('SELECT id,gid,release_group,status FROM release_raw'):
        if group_id in groups and status in official and (group_id not in chosen or gid < chosen[group_id][0]): chosen[group_id]=(gid,rid)
    release_ids={r[1] for r in chosen.values()}
    con.execute('CREATE TABLE IF NOT EXISTS medium_raw (id INTEGER PRIMARY KEY, release_id INTEGER NOT NULL, fields TEXT NOT NULL)')
    con.execute('CREATE TABLE IF NOT EXISTS track_raw (id INTEGER PRIMARY KEY, gid TEXT NOT NULL, recording_id INTEGER NOT NULL, medium_id INTEGER NOT NULL, fields TEXT NOT NULL)')
    con.execute('CREATE TABLE IF NOT EXISTS recording_raw (id INTEGER PRIMARY KEY, gid TEXT NOT NULL, fields TEXT NOT NULL)')
    con.execute('BEGIN')
    try:
        for name in ('medium_raw','track_raw','recording_raw'): con.execute('DELETE FROM '+name)
        media=set();medium_batch=[];recording_ids=set();track_batch=[];track_count=0;seen_medium=False
        for path,row in get_members(['mbdump/medium','mbdump/track']):
            if path=='mbdump/medium':
                seen_medium=True
                if len(row)!=9:raise ValueError('Unexpected medium column count')
                if int(row[1]) in release_ids:
                    media.add(int(row[0]));medium_batch.append((int(row[0]),int(row[1]),json.dumps(row,ensure_ascii=False)))
                    if len(medium_batch)>=10000:con.executemany('INSERT INTO medium_raw VALUES (?,?,?)',medium_batch);medium_batch.clear()
            else:
                if not seen_medium:raise RuntimeError('Track table precedes medium; separate pass needed')
                if len(row)!=12:raise ValueError('Unexpected track column count')
                if int(row[3]) in media:
                    recording_ids.add(int(row[2]));track_count+=1;track_batch.append((int(row[0]),row[1],int(row[2]),int(row[3]),json.dumps(row,ensure_ascii=False)))
                    if len(track_batch)>=10000:con.executemany('INSERT INTO track_raw VALUES (?,?,?,?,?)',track_batch);track_batch.clear()
        if medium_batch:con.executemany('INSERT INTO medium_raw VALUES (?,?,?)',medium_batch)
        if track_batch:con.executemany('INSERT INTO track_raw VALUES (?,?,?,?,?)',track_batch)
        batch=[];recording_count=0
        for row in get_member('mbdump/recording'):
            if len(row)!=9: raise ValueError('Unexpected recording column count')
            if int(row[0]) in recording_ids:
                recording_count+=1;batch.append((int(row[0]),row[1],json.dumps(row,ensure_ascii=False)))
                if len(batch)>=10000: con.executemany('INSERT INTO recording_raw VALUES (?,?,?)',batch);batch.clear()
        if batch: con.executemany('INSERT INTO recording_raw VALUES (?,?,?)',batch)
        stats={'selected_official_editions':len(release_ids),'media':len(media),'tracks':track_count,'recordings':recording_count,
               'selection':'one lexicographically smallest official release MBID per eligible core-credited group; guest-only and extra editions not yet included',
               'seconds':round(time.monotonic()-start,1),'free_bytes':shutil.disk_usage(RAW).free,
               'peak_rss_platform_units':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
        con.execute('INSERT OR REPLACE INTO checkpoint VALUES (?,?,?,?)',('tracks',archive_hash,source_hash,json.dumps(stats)));con.commit()
    except BaseException:
        con.rollback();raise
    print(json.dumps(stats,indent=2))

def run_relationships(archive_hash):
    """Stage links involving frozen artists and selected recordings, without inferring roles."""
    start=time.monotonic(); con=sqlite3.connect(DB); source_hash=digest(FREEZE)
    if con.execute('SELECT archive_sha256,input_sha256 FROM checkpoint WHERE stage=?',('tracks',)).fetchone() != (archive_hash,source_hash):
        raise RuntimeError('Run the tracks stage first')
    if con.execute('SELECT archive_sha256,input_sha256 FROM checkpoint WHERE stage=?',('relationships',)).fetchone() == (archive_hash,source_hash):
        print('Relationship stage already checkpointed');return
    artists={r[0] for r in con.execute('SELECT id FROM artist_raw')}
    recordings={r[0] for r in con.execute('SELECT id FROM recording_raw')}
    con.execute('CREATE TABLE IF NOT EXISTS relation_raw (kind TEXT NOT NULL,id INTEGER NOT NULL,link INTEGER NOT NULL,entity0 INTEGER NOT NULL,entity1 INTEGER NOT NULL,fields TEXT NOT NULL,PRIMARY KEY(kind,id))')
    con.execute('CREATE TABLE IF NOT EXISTS link_raw (id INTEGER PRIMARY KEY,fields TEXT NOT NULL)')
    con.execute('CREATE TABLE IF NOT EXISTS link_attribute_raw (link INTEGER NOT NULL,attribute_type INTEGER NOT NULL,fields TEXT NOT NULL)')
    con.execute('BEGIN')
    try:
        for name in ('relation_raw','link_raw','link_attribute_raw'): con.execute('DELETE FROM '+name)
        con.execute("DELETE FROM dump_type WHERE kind IN ('link_type','link_attribute_type')")
        link_ids=set();relation_count=0;link_types=set();attribute_types=set();seen=set()
        names=['l_artist_artist','l_artist_recording','link','link_type','link_attribute','link_attribute_type']
        for path,row in get_members(['mbdump/'+n for n in names]):
            name=path.rsplit('/',1)[-1];seen.add(name)
            if name in ('l_artist_artist','l_artist_recording'):
                if len(row)!=9:raise ValueError('Unexpected relationship column count')
                a,b=int(row[2]),int(row[3])
                if not (a in artists and ((b in artists) if name=='l_artist_artist' else (b in recordings))):continue
                link_ids.add(int(row[1]));relation_count+=1
                con.execute('INSERT INTO relation_raw VALUES (?,?,?,?,?,?)',(name,int(row[0]),int(row[1]),a,b,json.dumps(row,ensure_ascii=False)))
            elif name=='link':
                if not {'l_artist_artist','l_artist_recording'} <= seen:raise RuntimeError('Link table precedes relation tables')
                if int(row[0]) in link_ids:
                    link_types.add(int(row[1]));con.execute('INSERT INTO link_raw VALUES (?,?)',(int(row[0]),json.dumps(row,ensure_ascii=False)))
            elif name=='link_attribute':
                if 'link' not in seen:raise RuntimeError('Link attributes precede links')
                if int(row[0]) in link_ids:
                    attribute_types.add(int(row[1]));con.execute('INSERT INTO link_attribute_raw VALUES (?,?,?)',(int(row[0]),int(row[1]),json.dumps(row,ensure_ascii=False)))
            elif name=='link_attribute_type':
                if 'link_attribute' not in seen:raise RuntimeError('Attribute types precede attributes')
                if int(row[0]) in attribute_types:con.execute('INSERT INTO dump_type VALUES (?,?,?)',(name,int(row[0]),json.dumps(row,ensure_ascii=False)))
            elif name=='link_type':
                if 'link' not in seen:raise RuntimeError('Link types precede links')
                if int(row[0]) in link_types:con.execute('INSERT INTO dump_type VALUES (?,?,?)',(name,int(row[0]),json.dumps(row,ensure_ascii=False)))
        stats={'relations':relation_count,'links':len(link_ids),'seconds':round(time.monotonic()-start,1),
               'free_bytes':shutil.disk_usage(RAW).free,'peak_rss_platform_units':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
        con.execute('INSERT OR REPLACE INTO checkpoint VALUES (?,?,?,?)',('relationships',archive_hash,source_hash,json.dumps(stats)));con.commit()
    except BaseException:
        con.rollback();raise
    print(json.dumps(stats,indent=2))

def run_credit_details(archive_hash):
    """Complete artist-credit membership for selected tracks, recordings and release editions."""
    start=time.monotonic();con=sqlite3.connect(DB);source_hash=digest(FREEZE)
    if con.execute('SELECT archive_sha256,input_sha256 FROM checkpoint WHERE stage=?',('tracks',)).fetchone() != (archive_hash,source_hash):
        raise RuntimeError('Run tracks first')
    if con.execute('SELECT archive_sha256,input_sha256 FROM checkpoint WHERE stage=?',('credit_details',)).fetchone() == (archive_hash,source_hash):
        print('Credit detail stage already checkpointed');return
    selected={r[0] for r in con.execute('SELECT id FROM core_credit')}
    for table,idx in [('release_raw',3),('track_raw',7),('recording_raw',3)]:
        selected.update(int(row[idx]) for fields, in con.execute('SELECT fields FROM '+table) if (row:=json.loads(fields))[idx] is not None)
    con.execute('CREATE TABLE IF NOT EXISTS credit_artist_lookup (id INTEGER PRIMARY KEY,gid TEXT NOT NULL,name TEXT NOT NULL)')
    con.execute('BEGIN')
    try:
        con.execute('DELETE FROM credit_name');con.execute('DELETE FROM credit_artist_lookup');member_ids=set();batch=[]
        for row in get_member('mbdump/artist_credit_name'):
            if int(row[0]) in selected:
                member_ids.add(int(row[2]));batch.append((int(row[0]),int(row[1]),int(row[2]),row[3],row[4]))
                if len(batch)>=10000:con.executemany('INSERT INTO credit_name VALUES (?,?,?,?,?)',batch);batch.clear()
        if batch:con.executemany('INSERT INTO credit_name VALUES (?,?,?,?,?)',batch)
        batch=[]
        for row in get_member('mbdump/artist'):
            if int(row[0]) in member_ids:
                batch.append((int(row[0]),row[1],row[2]))
                if len(batch)>=10000:con.executemany('INSERT INTO credit_artist_lookup VALUES (?,?,?)',batch);batch.clear()
        if batch:con.executemany('INSERT INTO credit_artist_lookup VALUES (?,?,?)',batch)
        stats={'credits':len(selected),'artist_ids':len(member_ids),'resolved_artist_ids':con.execute('SELECT COUNT(*) FROM credit_artist_lookup').fetchone()[0],
               'seconds':round(time.monotonic()-start,1),'free_bytes':shutil.disk_usage(RAW).free,'peak_rss_platform_units':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
        con.execute('INSERT OR REPLACE INTO checkpoint VALUES (?,?,?,?)',('credit_details',archive_hash,source_hash,json.dumps(stats)));con.commit()
    except BaseException:
        con.rollback();raise
    print(json.dumps(stats,indent=2))

def run_artist_details(archive_hash):
    start=time.monotonic();con=sqlite3.connect(DB);source_hash=digest(FREEZE)
    if con.execute('SELECT archive_sha256,input_sha256 FROM checkpoint WHERE stage=?',('artists',)).fetchone() != (archive_hash,source_hash):raise RuntimeError('Run artists first')
    if con.execute('SELECT archive_sha256,input_sha256 FROM checkpoint WHERE stage=?',('artist_details',)).fetchone() == (archive_hash,source_hash):print('Artist detail stage already checkpointed');return
    artist_ids=set();area_ids=set()
    for i,fields in con.execute('SELECT id,fields FROM artist_raw'):
        row=json.loads(fields);artist_ids.add(i)
        for idx in (11,17,18):
            if row[idx] is not None:area_ids.add(int(row[idx]))
    con.execute('CREATE TABLE IF NOT EXISTS artist_alias_raw (artist_id INTEGER NOT NULL,fields TEXT NOT NULL)')
    con.execute('CREATE TABLE IF NOT EXISTS artist_area_raw (id INTEGER PRIMARY KEY,fields TEXT NOT NULL)')
    con.execute('CREATE TABLE IF NOT EXISTS dump_type (kind TEXT NOT NULL,id INTEGER NOT NULL,fields TEXT NOT NULL,PRIMARY KEY(kind,id))')
    con.execute('BEGIN')
    try:
        con.execute('DELETE FROM artist_alias_raw');con.execute('DELETE FROM artist_area_raw');con.execute("DELETE FROM dump_type WHERE kind='artist_type'")
        for path,row in get_members(['mbdump/artist_type','mbdump/area','mbdump/artist_alias']):
            name=path.rsplit('/',1)[-1]
            if name=='artist_type':con.execute('INSERT INTO dump_type VALUES (?,?,?)',(name,int(row[0]),json.dumps(row,ensure_ascii=False)))
            elif name=='area' and int(row[0]) in area_ids:con.execute('INSERT INTO artist_area_raw VALUES (?,?)',(int(row[0]),json.dumps(row,ensure_ascii=False)))
            elif name=='artist_alias' and int(row[1]) in artist_ids:con.execute('INSERT INTO artist_alias_raw VALUES (?,?)',(int(row[1]),json.dumps(row,ensure_ascii=False)))
        stats={'aliases':con.execute('SELECT COUNT(*) FROM artist_alias_raw').fetchone()[0],'areas':con.execute('SELECT COUNT(*) FROM artist_area_raw').fetchone()[0],
               'seconds':round(time.monotonic()-start,1),'free_bytes':shutil.disk_usage(RAW).free,'peak_rss_platform_units':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
        con.execute('INSERT OR REPLACE INTO checkpoint VALUES (?,?,?,?)',('artist_details',archive_hash,source_hash,json.dumps(stats)));con.commit()
    except BaseException:con.rollback();raise
    print(json.dumps(stats,indent=2))

def main():
    p = argparse.ArgumentParser(); p.add_argument('--stage', choices=['verify','artists','credits','groups','releases','tracks','relationships','credit_details','artist_details'], required=True); a = p.parse_args()
    archive_hash = checksum(); print('Verified SHA-256:', archive_hash, flush=True)
    if a.stage == 'artists': run_artists(archive_hash)
    if a.stage == 'credits': run_credits(archive_hash)
    if a.stage == 'groups': run_groups(archive_hash)
    if a.stage == 'releases': run_releases(archive_hash)
    if a.stage == 'tracks': run_tracks(archive_hash)
    if a.stage == 'relationships': run_relationships(archive_hash)
    if a.stage == 'credit_details': run_credit_details(archive_hash)
    if a.stage == 'artist_details': run_artist_details(archive_hash)

if __name__ == '__main__': main()
