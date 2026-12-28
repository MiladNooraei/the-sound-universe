#!/usr/bin/env python3
"""Build a separate candidate export; never overwrites the current analytical data."""
import collections
import itertools
import json
import pathlib
import sqlite3
from dump_extract import ROOT, RAW, DB, FREEZE, digest

OUT=RAW/'candidate'
EXCLUDE={'Compilation','Live','Remix','DJ-mix','Mixtape/Street','Demo','Interview','Spokenword'}
SOURCE='https://data.metabrainz.org/pub/musicbrainz/data/fullexport/20261226-002605/mbdump.tar.bz2'

def main():
    con=sqlite3.connect(DB); expected=digest(FREEZE)
    checkpoints={name:(sha,source,stats) for name,sha,source,stats in con.execute('SELECT stage,archive_sha256,input_sha256,stats FROM checkpoint')}
    for name in ('artists','artist_details','credits','groups','releases','tracks','relationships','credit_details'):
        if name not in checkpoints or checkpoints[name][1]!=expected:raise RuntimeError('Missing matching checkpoint: '+name)
    if len({checkpoints[n][0] for n in checkpoints})!=1:raise RuntimeError('Mixed archive snapshots')
    backup=RAW/'processed_core_before_dump'
    original=backup if backup.exists() else ROOT/'data/processed/core'
    artists=json.loads((original/'artists.json').read_text())
    frozen=json.loads(FREEZE.read_text())['artists']; ids={a['mbid'] for a in frozen}
    if len(artists)!=890 or {a['mbid'] for a in artists}!=ids or sum(a['core'] for a in artists)!=137:raise RuntimeError('Frozen artist invariant failed')
    artist_by_gid={a['mbid']:a for a in artists}; artist_by_id={}
    artist_types={i:json.loads(f)[1] for i,f in con.execute("SELECT id,fields FROM dump_type WHERE kind='artist_type'")}
    areas={i:json.loads(f)[2] for i,f in con.execute('SELECT id,fields FROM artist_area_raw')}
    aliases=collections.defaultdict(list)
    for aid,fields in con.execute('SELECT artist_id,fields FROM artist_alias_raw'):
        alias=json.loads(fields);aliases[aid].append({'name':alias[2],'locale':alias[3],'sort_name':alias[7]})
    for internal,gid,fields in con.execute('SELECT id,gid,fields FROM artist_raw'):
        row=json.loads(fields);artist_by_id[internal]=gid
        if gid in artist_by_gid:
            a=artist_by_gid[gid];a['profile_acquired']=True
            a['type']=artist_types.get(int(row[10])) if row[10] else None
            a['dump_artist_profile']={'sort_name':row[3],'begin_date':[row[4],row[5],row[6]],'end_date':[row[7],row[8],row[9]],
                'type_id':row[10],'area_name':areas.get(int(row[11])) if row[11] else None,'disambiguation':row[13],
                'ended':row[16], 'aliases':aliases[internal], 'source':SOURCE}
    lookup={i:(gid,name) for i,gid,name in con.execute('SELECT id,gid,name FROM credit_artist_lookup')}
    credits=collections.defaultdict(list)
    for credit,pos,aid,name,join in con.execute('SELECT credit,position,artist,name,join_phrase FROM credit_name ORDER BY credit,position'):
        if aid not in lookup:raise RuntimeError(f'Unresolved credited artist {aid}')
        credits[credit].append({'mbid':lookup[aid][0],'name':name,'joinphrase':join})
    types={i:json.loads(f)[1] for i,f in con.execute("SELECT id,fields FROM dump_type WHERE kind='release_group_primary_type'")}
    subtypes={i:json.loads(f)[1] for i,f in con.execute("SELECT id,fields FROM dump_type WHERE kind='release_group_secondary_type'")}
    statuses={i:json.loads(f)[1] for i,f in con.execute("SELECT id,fields FROM dump_type WHERE kind='release_status'")}
    secondary=collections.defaultdict(list)
    for group_id,typ in con.execute('SELECT release_group,secondary_type FROM release_group_secondary'):secondary[group_id].append(subtypes.get(typ,'unknown'))
    events=collections.defaultdict(list)
    for release,country,year,month,day,table in con.execute('SELECT release_id,country,year,month,day,source_table FROM release_event'):
        if year is not None:
            value=f'{year:04d}'+(f'-{month:02d}' if month is not None else '')+(f'-{day:02d}' if month is not None and day is not None else '')
            events[release].append({'date':value,'country_id':country,'source_table':table})
    release_by_group=collections.defaultdict(list)
    for rid,gid,gid_int,status,fields in con.execute('SELECT id,gid,release_group,status,fields FROM release_raw'):
        row=json.loads(fields);release_by_group[gid_int].append({'mbid':gid,'title':row[2],'status':statuses.get(status),'date_events':events[rid],'source':'https://musicbrainz.org/release/'+gid})
    releases=[];group_map={}; excluded=[]
    for internal,gid,fields in con.execute('SELECT id,gid,fields FROM release_group_raw'):
        row=json.loads(fields);kind=types.get(int(row[4])) if row[4] else None;sec=secondary[internal]
        members=credits.get(int(row[3]),[])
        if not members:raise RuntimeError('Missing release-group credit '+gid)
        if kind not in ('Album','Single','EP') or EXCLUDE.intersection(sec) or any(c['mbid']=='89ad4ac3-39f7-470e-963a-56509c546377' for c in members):
            excluded.append({'mbid':gid,'title':row[2],'reason':'excluded_type_or_various_artists','secondary_types':sec,'source':'https://musicbrainz.org/release-group/'+gid});continue
        editions=release_by_group[internal]; official=[r for r in editions if r['status']=='Official']; dates=sorted(e['date'] for r in editions for e in r['date_events'])
        entry={'mbid':gid,'title':row[2],'primary_type':kind,'secondary_types':sec,'first_release_date':dates[0] if dates else None,
               'date_provenance':'earliest-known CC0 release event; partial dates sorted before more precise same-prefix dates; not verified equivalent to MusicBrainz first-release-date',
               'artist_credit':members,'status':'verified_official' if official else 'unverified','status_evidence':official[0]['source'] if official else None,
               'source':'https://musicbrainz.org/release-group/'+gid,'editions':editions}
        releases.append(entry);group_map[internal]=entry
    existing_groups={r['mbid']:r for r in releases}
    for prior in json.loads((original/'release_groups.json').read_text()):
        if prior['mbid'] not in existing_groups:
            prior['retained_from_previous_snapshot']=True;releases.append(prior)
        else:
            existing_groups[prior['mbid']]['previous_snapshot']=prior
    excluded_ids={r['mbid'] for r in excluded}
    for prior in json.loads((original/'excluded_groups.json').read_text()):
        if prior['mbid'] not in excluded_ids:
            prior['retained_from_previous_snapshot']=True;excluded.append(prior)
    edges={}
    for r in releases:
        relevant=sorted({c['mbid'] for c in r['artist_credit'] if c['mbid'] in ids})
        for a,b in itertools.combinations(relevant,2):
            if not (artist_by_gid[a]['core'] or artist_by_gid[b]['core']):continue
            edges.setdefault(('release_group_co_credit',a,b),[]).append({'release_group_mbid':r['mbid'],'title':r['title'],'source':r['source'],'release_status':r['status']})
    # Preserve prior validated evidence, including recording samples not selected in the dump pass.
    for e in json.loads((original/'edges.json').read_text()):
        key=(e['type'],e['source_mbid'],e['target_mbid']);stored=edges.setdefault(key,[])
        for evidence in e['evidence']:
            if evidence not in stored:stored.append(evidence)
    link_types={i:json.loads(f) for i,f in con.execute("SELECT id,fields FROM dump_type WHERE kind='link_type'")}
    links={i:json.loads(f) for i,f in con.execute('SELECT id,fields FROM link_raw')}
    attr_types={i:json.loads(f) for i,f in con.execute("SELECT id,fields FROM dump_type WHERE kind='link_attribute_type'")}
    attributes=collections.defaultdict(list)
    for link_id,attribute_id in con.execute('SELECT link,attribute_type FROM link_attribute_raw'):
        row=attr_types.get(attribute_id)
        if row:attributes[link_id].append({'mbid':row[4],'name':row[5]})
    recordings={i:(gid,json.loads(fields)) for i,gid,fields in con.execute('SELECT id,gid,fields FROM recording_raw')}
    relation_evidence=[]
    for kind,relid,link,a,b,fields in con.execute('SELECT kind,id,link,entity0,entity1,fields FROM relation_raw'):
        info=links.get(link); typ=link_types.get(int(info[1])) if info else None
        if not info or not typ:raise RuntimeError('Missing link/type')
        if a not in artist_by_id or (kind=='l_artist_artist' and b not in artist_by_id) or (kind=='l_artist_recording' and b not in recordings):raise RuntimeError('Unresolved relationship endpoint')
        entity1_mbid=artist_by_id[b] if kind=='l_artist_artist' else recordings[b][0]
        source_url='https://musicbrainz.org/'+('artist/' if kind=='l_artist_artist' else 'recording/')+(artist_by_id[a] if kind=='l_artist_artist' else entity1_mbid)
        evidence={'relationship_id':relid,'link_type_mbid':typ[3],'relationship_type':typ[6],'link_data':info,'source':source_url,
                  'kind':kind,'artist_mbid':artist_by_id[a],'target_mbid':entity1_mbid,'attributes':attributes[link]}
        relation_evidence.append(evidence)
        if kind=='l_artist_artist' and typ[6]=='member of band' and a in artist_by_id and b in artist_by_id:
            aa,bb=sorted((artist_by_id[a],artist_by_id[b]));edges.setdefault(('group_membership',aa,bb),[]).append(evidence)
    tracks=[]
    media={i:(release,json.loads(fields)) for i,release,fields in con.execute('SELECT id,release_id,fields FROM medium_raw')}
    release_lookup={rid:gid for rid,gid in con.execute('SELECT id,gid FROM release_raw')}
    for tid,gid,rid,mid,fields in con.execute('SELECT id,gid,recording_id,medium_id,fields FROM track_raw'):
        row=json.loads(fields);rec=recordings.get(rid)
        if rec is None or mid not in media:raise RuntimeError('Track missing recording or medium')
        rgid=release_lookup[media[mid][0]];rec_gid,recrow=rec;members=credits.get(int(recrow[3]),[])
        tracks.append({'track_mbid':gid,'track_title':row[6],'track_position':int(row[4]),'recording_mbid':rec_gid,'recording_title':recrow[2],
                       'track_artist_credit':credits.get(int(row[7]),[]),'recording_artist_credit':members,'release_mbid':rgid,
                       'medium_position':int(media[mid][1][2]),'length_ms':int(row[8]) if row[8] else None,
                       'source':'https://musicbrainz.org/release/'+rgid})
        relevant=sorted({c['mbid'] for c in members if c['mbid'] in ids})
        for a,b in itertools.combinations(relevant,2):
            if not (artist_by_gid[a]['core'] or artist_by_gid[b]['core']):continue
            evidence={'recording_mbid':rec_gid,'title':recrow[2],'source':'https://musicbrainz.org/recording/'+rec_gid,'release_mbid':rgid}
            key=('recording_co_credit',a,b);existing=edges.setdefault(key,[])
            if evidence not in existing:existing.append(evidence)
    track_keys={(t['release_mbid'],t['track_mbid']) for t in tracks}
    for prior in json.loads((original/'release_tracks.json').read_text()):
        if (prior['release_mbid'],prior['track_mbid']) not in track_keys:
            prior['retained_from_previous_snapshot']=True;tracks.append(prior)
    edge_list=[{'type':key[0],'source_mbid':key[1],'target_mbid':key[2],'evidence':value} for key,value in sorted(edges.items())]
    adjacency={aid:set() for aid in ids}
    for edge in edge_list:
        a,b=edge['source_mbid'],edge['target_mbid'];adjacency[a].add(b);adjacency[b].add(a)
    unseen=set(ids);components=[]
    while unseen:
        first=next(iter(unseen));seen={first};queue=[first]
        for node in queue:
            for neighbor in adjacency[node]-seen:seen.add(neighbor);queue.append(neighbor)
        unseen-=seen;components.append(len(seen))
    metrics={'nodes':len(artists),'core_profiles':sum(a['core'] and a['profile_acquired'] for a in artists),'release_groups':len(releases),'tracks':len(tracks),
             'edges_by_type':dict(collections.Counter(e['type'] for e in edge_list)),'release_status':dict(collections.Counter(r['status'] for r in releases)),
             'components':len(components),'largest_component':max(components,default=0),'isolated_nodes':sum(not adjacent for adjacent in adjacency.values()),
             'limitations':['core-credited release groups only','one official edition per selected group for tracks','guest-only track credits not comprehensively scanned','relationship row and link IDs are snapshot-local']}
    identities=json.loads((original/'core_identity_status.json').read_text())
    for item in identities:
        if item.get('mbid') in artist_by_gid:
            item['profile_acquired']=artist_by_gid[item['mbid']]['profile_acquired']
            item['dump_release_group_coverage']='scanned_core_credited_release_groups'
    OUT.mkdir(exist_ok=True)
    for name,data in [('artists',artists),('core_identity_status',identities),('release_groups',releases),('excluded_groups',excluded),('release_tracks',tracks),('edges',edge_list),('relations',relation_evidence),('metrics',metrics)]:
        (OUT/(name+'.json')).write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
    print(json.dumps(metrics,indent=2))

if __name__=='__main__':main()
