"""Part specs: what each part is, where it sits, its sizes and where each number came from.

One file per area in specs/. Every size names its source, so estimates stay visible and two sources that
disagree get caught.

    python tools/specs.py check            # every size has a source; conflicting sources; estimates
    python tools/specs.py todo [area]      # what is still missing and where to look for it
    python tools/specs.py report           # writes specs/README.md
    python tools/specs.py manual WORDS     # search the manuals (pages printed as in the PDF)
    python tools/specs.py pn NUMBER        # which part carries a part number
    python tools/specs.py olx AREA|WORDS   # OLX/otomoto ads: by area, words or part number (local only)
    blender -b --factory-startup -Y model/xc70_work.blend -P tools/specs.py -- fit [area]
                                           # built objects against their spec sizes

Sources, written as "kind detail":
    measured   tape on the owner's car                 photo     owner's photo file name
    manual     manual file and page                     catalogue shop + part/OE number (TecDoc data)
    olx        OLX ad id (shape only, others' photos)   estimate  what it was guessed from
Trust order when sources disagree: measured > manual > catalogue > photo > olx > estimate.

Part fields: name, objs (Blender objects, optional), where (words), pos_cm [x,y,z] (car coordinates, optional),
dims [{what, axis (x|y|z, optional), cm, src}], facts [{what, value, src}],
partno [{no, type OE|aftermarket, brand, src, fits (variant note)}], status todo|built|checked,
look (where to find what is missing).
"""
import json,os,re,sys,glob

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPECS=os.path.join(ROOT,'specs')
RANK=['measured','manual','catalogue','photo','olx','estimate']
TOL=.03

def areas():
    for f in sorted(glob.glob(os.path.join(SPECS,'*.json'))):
        yield os.path.basename(f)[:-5],json.load(open(f,encoding='utf-8'))

def kind(src):
    k=(src or '').split()[0].lower() if src else ''
    return 'olx' if k=='otomoto' else k   # otomoto ads rank with OLX ads

def check(quiet=False):
    err,warn=[],[]
    for a,d in areas():
        seen=set()
        for p in d.get('parts',[]):
            n=f"{a}/{p.get('name')}"
            if p['name'] in seen:err.append(f'{n}: name used twice')
            seen.add(p['name'])
            for x in p.get('partno',[]):
                if not x.get('no'):err.append(f'{n}: part number entry without a number')
                if x.get('type') not in ('OE','aftermarket'):err.append(f"{n}: part number {x.get('no')} needs type OE or aftermarket")
            for x in p.get('dims',[])+p.get('facts',[])+p.get('partno',[]):
                k=kind(x.get('src'))
                if k not in RANK:err.append(f"{n}: {x.get('what')} has no valid source ({x.get('src')!r})")
            by={}
            for x in p.get('dims',[]):by.setdefault(x['what'],[]).append(x)
            for w,xs in by.items():
                v=[x['cm'] for x in xs]
                if max(v)-min(v)>TOL*max(v):
                    best=min(xs,key=lambda x:RANK.index(kind(x['src'])))
                    warn.append(f"{n}: {w} disagrees: "+', '.join(f"{x['cm']} ({x['src']})" for x in xs)+f" -> use {best['cm']}")
                if all(kind(x['src'])=='estimate' for x in xs):warn.append(f'{n}: {w} only estimated')
    if not quiet:
        for e in err:print('ERROR',e)
        for w in warn:print('warn ',w)
        print(f'{len(err)} errors, {len(warn)} warnings')
    return err

def best(p,what):
    xs=[x for x in p.get('dims',[]) if x['what']==what]
    return min(xs,key=lambda x:RANK.index(kind(x['src']))) if xs else None

def todo(only=None):
    for a,d in areas():
        if only and a!=only:continue
        for p in d.get('parts',[]):
            gaps=[]
            if not p.get('dims'):gaps.append('no sizes')
            elif all(kind(x['src'])=='estimate' for x in p['dims']):gaps.append('sizes all estimated')
            if not p.get('where'):gaps.append('no position')
            if not any(x.get('type')=='OE' for x in p.get('partno',[])):gaps.append('no OE number')
            if p.get('status','todo')=='todo':gaps.append('not built')
            if gaps:print(f"{a}/{p['name']}: {', '.join(gaps)}"+(f"  -> {p['look']}" if p.get('look') else ''))

def report():
    out=['# Part specs','','Made by `python tools/specs.py report`. Sources: measured > manual > catalogue > photo > olx > estimate.','']
    for a,d in areas():
        out+=[f'## {a}','',d.get('note',''),'','| Part | Part numbers | Where | Sizes (cm) | Facts | Status |','|---|---|---|---|---|---|']
        for p in d.get('parts',[]):
            dims='; '.join(f"{x['what']} {x['cm']} ({kind(x['src'])})" for x in p.get('dims',[]))
            facts='; '.join(f"{x['what']}: {x['value']} ({x['src']})" for x in p.get('facts',[]))
            pn='; '.join(f"{x['no']} ({x['type']}{', '+x['brand'] if x.get('brand') else ''}{', '+x['fits'] if x.get('fits') else ''})" for x in p.get('partno',[]))
            out.append(f"| {p['name']} | {pn} | {p.get('where','')} | {dims} | {facts} | {p.get('status','todo')} |")
        out.append('')
    open(os.path.join(SPECS,'README.md'),'w',encoding='utf-8').write('\n'.join(out))
    print('specs/README.md written')

def manual(words):
    """Searches every PDF in manuals/. Text is cached next to them (local only, never in git)."""
    import fitz
    cache=os.path.join(ROOT,'manuals','.text.json')
    C=json.load(open(cache,encoding='utf-8')) if os.path.exists(cache) else {}
    for f in glob.glob(os.path.join(ROOT,'manuals','*.pdf')):
        k=os.path.basename(f)
        if k not in C:C[k]=[pg.get_text() for pg in fitz.open(f)]
    json.dump(C,open(cache,'w',encoding='utf-8'))
    ws=[w.lower() for w in words]
    for k,pages in C.items():
        for i,t in enumerate(pages):
            tl=t.lower()
            if all(w in tl for w in ws):
                j=tl.find(ws[0]);print(f"{k} p{i+1}: ...{re.sub(r'\s+',' ',t[max(0,j-80):j+160])}...")

def olx(words):
    """Ads from OLX and otomoto (olx-parts/): by area name, or by words / part number in title, number or description."""
    ads=[]
    for f in ('index.json','otomoto.json'):
        f=os.path.join(ROOT,'olx-parts',f)
        if os.path.exists(f):ads+=json.load(open(f,encoding='utf-8'))
    q=' '.join(words).lower();qn=q.replace(' ','').replace('-','')
    for a in ads:
        hay=(a['title']+' '+a.get('description','')).lower()
        pns=[x.replace(' ','').replace('-','').lower() for x in a.get('partno') or []]
        if a.get('area')==q or all(w in hay for w in q.split()) or any(qn and qn in x for x in pns):
            d=os.path.join('olx-parts',a['area'],str(a['id']))
            print(f"{a['id']}  {len(a.get('photos',[]))} photos  {d}  pn: {', '.join(a.get('partno') or []) or '-'}  "
                  f"donor: {' '.join(str(v) for v in (a.get('donor') or {}).values()) or '-'}  | {a['title']}")

def fit(only=None):
    """In Blender: compare each spec'd object's world size with the best spec size on that axis."""
    import bpy
    from mathutils import Vector
    bad=0
    for a,d in areas():
        if only and a!=only:continue
        for p in d.get('parts',[]):
            for n in p.get('objs',[]):
                o=bpy.data.objects.get(n)
                if not o:
                    if p.get('status')!='todo':print(f'MISSING {a}/{p["name"]}: object {n}');bad+=1
                    continue
                c=[o.matrix_world@Vector(v) for v in o.bound_box]
                size={ax:(max(v[i] for v in c)-min(v[i] for v in c))*10 for i,ax in enumerate('xyz')}
                for w in {x['what'] for x in p.get('dims',[]) if x.get('axis')}:
                    b=best(p,w);got=size[b['axis']]
                    ok=abs(got-b['cm'])<=max(.5,TOL*b['cm'])
                    if not ok:bad+=1
                    print(f"{'ok  ' if ok else 'OFF '} {a}/{p['name']} {n} {w}: model {got:.1f} cm, spec {b['cm']} ({b['src']})")
    print(f'{bad} off');return bad

if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    c=a[0] if a else 'check'
    if c=='check':sys.exit(1 if check() else 0)
    elif c=='todo':todo(a[1] if len(a)>1 else None)
    elif c=='report':report()
    elif c=='manual':manual(a[1:])
    elif c=='pn':
        q=a[1].replace(' ','').lower()
        for ar,d in areas():
            for p in d.get('parts',[]):
                for x in p.get('partno',[]):
                    if q in x['no'].replace(' ','').lower():print(ar,p['name'],x)
    elif c=='olx':olx(a[1:])
    elif c=='fit':fit(a[1] if len(a)>1 else None)
    else:print(__doc__)
