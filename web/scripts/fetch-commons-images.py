#!/usr/bin/env python3
"""Build a small, attributable Commons portrait manifest from existing identities.

Run deliberately, not on builds. Only matching MusicBrainz IDs and supported licenses
with adequate attribution are accepted. Images remain hosted by Wikimedia Commons.
"""
import html, json, pathlib, re, time, urllib.parse, urllib.request
from html.parser import HTMLParser
ROOT=pathlib.Path(__file__).resolve().parents[2]
OUT=ROOT/'web/public/artist-images.json'
UA='TheSoundUniverse/0.1 (https://github.com/MiladNooraei/the-sound-universe; artist portrait metadata)'
class Plain(HTMLParser):
    def __init__(self):super().__init__();self.parts=[]
    def handle_data(self,data):self.parts.append(data)
def text(value):
    p=Plain();p.feed(value or '');return ' '.join(''.join(p.parts).split())
def request(endpoint,params):
    params.update(format='json',formatversion='2',maxlag='5')
    url=endpoint+'?'+urllib.parse.urlencode(params)
    for attempt in range(3):
        try:
            req=urllib.request.Request(url,headers={'User-Agent':UA,'Accept':'application/json'})
            with urllib.request.urlopen(req,timeout=30) as response: data=json.load(response)
            if 'error' in data: raise RuntimeError(str(data['error']))
            time.sleep(.3); return data
        except Exception as e:
            if attempt==2: print('FAILED',str(e)[:180],flush=True); return None
            time.sleep(2**attempt)
def chunks(items,n):
    for i in range(0,len(items),n):yield items[i:i+n]
artists=json.loads((ROOT/'data/processed/core/artists.json').read_text())
# Existing Wikidata identities are candidates, not sufficient identity proof.
candidates=[a for a in artists if a.get('wikidata_item') and re.search(r'/Q\d+$',a['wikidata_item'])]
by_qid={a['wikidata_item'].rsplit('/',1)[-1]:a for a in candidates}
files={};verified=0
for batch in chunks(list(by_qid),50):
    data=request('https://www.wikidata.org/w/api.php',{'action':'wbgetentities','ids':'|'.join(batch),'props':'claims'})
    if not data:continue
    for qid,entity in data.get('entities',{}).items():
        artist=by_qid.get(qid);claims=entity.get('claims',{}); ids=[c.get('mainsnak',{}).get('datavalue',{}).get('value') for c in claims.get('P434',[]) if c.get('rank')!='deprecated']
        if not artist or artist['mbid'] not in ids:continue
        verified+=1
        for c in sorted(claims.get('P18',[]),key=lambda c:c.get('rank')!='preferred'):
            if c.get('rank')=='deprecated':continue
            value=c.get('mainsnak',{}).get('datavalue',{}).get('value')
            if value and isinstance(value,str):files.setdefault('File:'+value,[]).append((artist,qid));break
    print('Wikidata checked',verified,'verified identities;',len(files),'image candidates',flush=True)
manifest={}; rejected=0
for batch in chunks(list(files),35):
    data=request('https://commons.wikimedia.org/w/api.php',{'action':'query','titles':'|'.join(batch),'prop':'imageinfo','iiprop':'url|extmetadata|size','iiurlwidth':'400'})
    if not data:continue
    for page in data.get('query',{}).get('pages',[]):
        title=page.get('title','');info=(page.get('imageinfo') or [{}])[0];m=info.get('extmetadata',{});field=lambda key:text(m.get(key,{}).get('value',''))
        license=field('LicenseShortName');author=field('Artist'); credit=field('Attribution'); license_url=field('LicenseUrl').replace('http://creativecommons.org/', 'https://creativecommons.org/'); terms=field('UsageTerms'); thumb=info.get('thumburl'); source=info.get('descriptionurl')
        allowed=bool(re.match(r'^(CC BY(?:-SA)? [234]\.0|CC0|Public domain)',license,re.I))
        if not (allowed and author and source and thumb and (license_url or license.lower().startswith(('public domain','cc0')))):
            rejected+=1;continue
        for artist,qid in files.get(title,[]):
            manifest[artist['mbid']]={'name':artist['name'],'wikidata':qid,'file':title,'thumbnail':thumb,'source':source,'author':author,'attribution':credit or author,'license':license,'license_url':license_url,'usage_terms':terms}
    print('Commons accepted',len(manifest),'rejected',rejected,flush=True)
OUT.write_text(json.dumps(manifest,ensure_ascii=False,separators=(',',':'))+'\n')
print('DONE verified',verified,'image candidates',len(files),'manifest entries',len(manifest),'rejected',rejected,flush=True)
