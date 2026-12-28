"""Genuine Volvo parts catalogue for this car, saved from partsouq.com (data stays local in catalogue/partsouq/).

    python tools/partsouq.py WORDS|PARTNUMBER     # search: part name, number, diagram title or note
    python tools/partsouq.py fetch [URL]          # save every group/diagram (resumable, polite: ~2 s per request)
    python tools/partsouq.py index                # rebuild index.json and index.md from the saved diagrams

fetch needs the vehicle URL from partsouq (the car's catalogue page); it is kept in catalogue/partsouq/start_url.txt.
Per diagram: <group>_<subgroup>/<diagram id>_<name>.gif (drawing as served) and .json
(title, id, url, group, subgroup, note, image, parts [{number,name,code,qty,note}], hotspots [{code,x,y,w,h,title}]).
Hotspot x,y,w,h are pixels on the saved drawing (top-left corner).
A diagram json with "complete": false is a stub (title and drawing URL only, from a group page); fetch fills it in.

Note (2026-12-28): after ~40 scripted requests partsouq started answering category links with a redirect to its
brand page (/catalog/genuine/locate?...psq=lb) and plain HTTP with a Cloudflare 403, in Chrome as well.
Do not try to get round that; wait (a day) and run fetch again, it resumes.
"""
import html,json,os,re,sys,time,urllib.request

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=os.path.join(ROOT,'catalogue','partsouq')
BASE='https://partsouq.com'
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
PAUSE=2.0
_last=[0.0]

def get(url,binary=False):
    wait=PAUSE-(time.time()-_last[0])
    if wait>0: time.sleep(wait)
    for attempt in range(2):
        try:
            req=urllib.request.Request(url,headers={'User-Agent':UA,'Accept-Language':'en'})
            with urllib.request.urlopen(req,timeout=60) as r: data=r.read()
            _last[0]=time.time()
            if binary: return data
            s=data.decode('utf-8','replace')
            if 'cf-challenge' in s or 'Just a moment...' in s[:3000] or 'captcha' in s[:5000].lower():
                if attempt==0:
                    print('  bot check seen, waiting 60 s'); time.sleep(60); continue
                raise SystemExit('bot check still there: stopped at '+url)
            return s
        except urllib.error.HTTPError as e:
            _last[0]=time.time()
            if e.code in (403,429,503) and attempt==0:
                print('  HTTP',e.code,'waiting 60 s'); time.sleep(60); continue
            raise

def absu(h): return h if h.startswith('http') else BASE+html.unescape(h)
def text(s): return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',s))).strip()
def slug(s,n=40): return re.sub(r'[^A-Za-z0-9]+','_',s).strip('_')[:n] or 'x'

def categories(page):
    """[(cid, 'NN Name', parent_cid)] from the category tree."""
    out=[]
    for m in re.finditer(r'<tr class="treegrid-(\d+)(?: treegrid-parent-(\d+))?"><td><a href="([^"]+)"><b class="bpill">([^<]+)</b>([^<]*)</a>',page):
        out.append(dict(cid=m.group(1),parent=m.group(2),url=absu(m.group(3)),code=m.group(4).strip(),name=html.unescape(m.group(5)).strip()))
    return out

def diagrams(page):
    """Diagram links on a vehicle (category) page: [(uid,title,url,note)]."""
    i=page.find('current-block-images'); page=page[i:] if i>=0 else page
    out={}
    for m in re.finditer(r'<div class="thumbnail thumb-boss">(.*?)</h5>',page,re.S):
        b=m.group(1)
        u=re.search(r'<h5><a href="([^"]+uid=(\d+)[^"]*)">([^<]+)</a>',b)
        if not u: continue
        note=re.search(r'data-title="([^"]*)"',b)
        out[u.group(2)]=dict(uid=u.group(2),url=absu(u.group(1)),title=html.unescape(u.group(3)).strip(),
                             tip=text(html.unescape(note.group(1))) if note else '')
    return list(out.values())

def unit(page):
    img=re.search(r"<img alt='[^']*' class='drag'[^>]*src='([^']+)'",page)
    h2=re.search(r'<h2[^>]*>(.*?)</h2>',page[page.find('panel-heading'):] if 'panel-heading' in page else page,re.S)
    notes=[text(x) for x in re.findall(r"<span data-toggle='tooltip' data-title='[^']*' class='cnote[^']*'>(.*?)</span>",page)]
    parts=[]
    tb=re.search(r'<table class="glow pop-vin[^"]*">(.*?)</table>',page,re.S)
    if tb:
        for row in re.findall(r'<tr class="part-search-tr">(.*?)(?=<tr class="part-search-tr">|</tbody>)',tb.group(1),re.S):
            c=[text(x) for x in re.split(r'<td[^>]*>',row)[1:]]
            c+=['']*(5-len(c))
            parts.append(dict(number=c[0],name=c[1],code=c[2],qty=c[3],note=c[4]))
    hs=[]
    for m in re.finditer(r'<div class="item lable[^"]*"([^>]*)>',page):
        a=m.group(1)
        g=lambda k:(re.search(k+r'="([^"]*)"',a) or [None,''])[1]
        sz=g('data-size').split(','); ps=g('data-position').split(',')
        if len(sz)<2 or len(ps)<2: continue
        hs.append(dict(code=g('data-codeonimage'),x=int(ps[0]),y=int(ps[1]),w=int(sz[0]),h=int(sz[1]),title=html.unescape(g('data-title'))))
    return dict(image=absu(img.group(1)) if img else '',heading=text(h2.group(1)) if h2 else '',filter_notes=notes,parts=parts,hotspots=hs)

def fetch(start):
    os.makedirs(OUT,exist_ok=True)
    open(os.path.join(OUT,'start_url.txt'),'w').write(start)
    log=open(os.path.join(OUT,'progress.log'),'a',encoding='utf-8')
    tree_f=os.path.join(OUT,'tree.json')
    if os.path.exists(tree_f): tree=json.load(open(tree_f,encoding='utf-8'))
    else:
        p=get(start); cats=categories(p)
        groups=sorted([c for c in cats if not c['parent']],key=lambda c:int(c['code']))
        tree=dict(start=start,groups=[])
        for g in groups:
            gp=get(g['url'])
            subs=[c for c in cats if c['parent']==g['cid']]
            g2=dict(code=g['code'],name=g['name'],cid=g['cid'],diagrams=diagrams(gp),subgroups=[])
            for s in subs:
                sp=get(s['url'])
                g2['subgroups'].append(dict(code=s['code'],name=s['name'],cid=s['cid'],diagrams=diagrams(sp)))
                print(g['code'],s['code'],s['name'],len(g2['subgroups'][-1]['diagrams']),'diagrams',flush=True)
            tree['groups'].append(g2)
        json.dump(tree,open(tree_f,'w',encoding='utf-8'),indent=1,ensure_ascii=False)
    jobs=[]
    for g in tree['groups']:
        seen=set()
        for s in g['subgroups']:
            for d in s['diagrams']:
                seen.add(d['uid']); jobs.append((g,s,d))
        for d in g['diagrams']:
            if d['uid'] not in seen: jobs.append((g,dict(code='00',name='other'),d))
    print(len(jobs),'diagrams to check',flush=True)
    for n,(g,s,d) in enumerate(jobs):
        did=d['title'].split(':')[0].strip()
        name=d['title'].split(':',1)[1].strip() if ':' in d['title'] else d['title']
        folder=os.path.join(OUT,'%s_%s'%(g['code'],s['code']))
        base=os.path.join(folder,'%s_%s'%(slug(did,30),slug(name)))
        if os.path.exists(base+'.json') and json.load(open(base+'.json',encoding='utf-8')).get('complete',True): continue
        os.makedirs(folder,exist_ok=True)
        try:
            u=unit(get(d['url']))
            ext=os.path.splitext(u['image'])[1] or '.gif'
            if u['image'] and not os.path.exists(base+ext):
                open(base+ext,'wb').write(get(u['image'],binary=True))
            rec=dict(id=did,title=name,uid=d['uid'],url=d['url'],group='%s %s'%(g['code'],g['name']),
                     subgroup='%s %s'%(s['code'],s['name']),tip=d['tip'],filter_notes=u['filter_notes'],
                     image_url=u['image'],image=os.path.basename(base+ext) if u['image'] else '',
                     parts=u['parts'],hotspots=u['hotspots'])
            json.dump(rec,open(base+'.json','w',encoding='utf-8'),indent=1,ensure_ascii=False)
            msg='%d/%d %s %s parts=%d hotspots=%d'%(n+1,len(jobs),did,name,len(u['parts']),len(u['hotspots']))
        except SystemExit: raise
        except Exception as e:
            msg='%d/%d FAILED %s %s: %r'%(n+1,len(jobs),did,name,e)
        print(msg,flush=True); log.write(msg+'\n'); log.flush()
    build_index()

def build_index():
    recs=[]
    for dp,_,fs in os.walk(OUT):
        if os.path.abspath(dp)==os.path.abspath(OUT): continue   # top level: index, tree, groups
        for f in fs:
            if f.endswith('.json'):
                r=json.load(open(os.path.join(dp,f),encoding='utf-8'))
                r['file']=os.path.relpath(os.path.join(dp,f),OUT).replace('\\','/')
                if r.get('image'): r['image_file']=os.path.relpath(os.path.join(dp,r['image']),OUT).replace('\\','/')
                recs.append(r)
    key=lambda r:(int(r['group'].split()[0]),int(r['subgroup'].split()[0]),r['id'])
    recs.sort(key=key)
    idx=[dict(id=r['id'],title=r['title'],group=r['group'],subgroup=r['subgroup'],url=r['url'],file=r['file'],
              image=r.get('image_file',''),tip=r.get('tip',''),filter_notes=r.get('filter_notes',[]),
              hotspots=len(r.get('hotspots',[])),complete=r.get('complete',True),image_url=r.get('image_url',''),
              parts=r['parts']) for r in recs]
    json.dump(idx,open(os.path.join(OUT,'index.json'),'w',encoding='utf-8'),indent=1,ensure_ascii=False)
    L=['# Volvo V70 XC (01-) / XC70 (-07) 2003 D5244T, AW50/51 AWD, Nordic: genuine catalogue (partsouq)','',
       '%d diagrams, %d part rows, %d drawings. Search: `python tools/partsouq.py WORDS|NUMBER`.'%(
           len(idx),sum(len(r['parts']) for r in idx),sum(1 for r in idx if r['image'])),'']
    g0=s0=None
    for r in idx:
        if r['group']!=g0: g0=r['group']; s0=None; L+=['','## '+g0]
        if r['subgroup']!=s0: s0=r['subgroup']; L+=['','### '+s0,'','| Diagram | Title | Parts | Hotspots | Note |','|---|---|---|---|---|']
        L.append('| [%s](%s) | %s | %s | %d | %s |'%(r['id'],r['file'],r['title'].replace('|','/'),
                                                 len(r['parts']) if r['complete'] else 'not saved',r['hotspots'],
                                                 (r['tip'] or ' '.join(r['filter_notes'])).replace('|','/')))
    open(os.path.join(OUT,'index.md'),'w',encoding='utf-8').write('\n'.join(L)+'\n')
    print('index:',len(idx),'diagrams')

def search(words):
    f=os.path.join(OUT,'index.json')
    if not os.path.exists(f): raise SystemExit('no index: run  python tools/partsouq.py fetch URL')
    idx=json.load(open(f,encoding='utf-8'))
    q=' '.join(words).lower(); num=re.sub(r'\D','',q) if re.fullmatch(r'[\d\s-]+',q) else ''
    terms=q.split(); n=0
    for d in idx:
        head=(d['id']+' '+d['title']).lower()
        hit_d=all(t in head for t in terms)
        rows=[p for p in d['parts'] if (num and re.sub(r'\D','',p['number'])==num) or
              (not num and all(t in (p['name']+' '+p['note']+' '+p['number']).lower() for t in terms))]
        if not (hit_d or rows): continue
        print('%s  %s  [%s / %s]  %s'%(d['id'],d['title'],d['group'],d['subgroup'],'catalogue/partsouq/'+d['file']))
        for p in (rows if rows else d['parts'] if hit_d and len(d['parts'])<=25 else []):
            print('   %-10s code %-4s x%-5s %s%s'%(p['number'],p['code'],p['qty'],p['name'],('  ('+p['note']+')') if p['note'] else ''))
        if hit_d and not rows and len(d['parts'])>25: print('   (%d parts)'%len(d['parts']))
        n+=1
    print(n,'diagrams')

if __name__=='__main__':
    a=sys.argv[1:]
    if not a: print(__doc__)
    elif a[0]=='fetch':
        url=a[1] if len(a)>1 else open(os.path.join(OUT,'start_url.txt')).read().strip()
        fetch(url)
    elif a[0]=='index': build_index()
    else: search(a)
