"""Message board for Claude, Gemini and the owner, in topics. The owner reads and writes in the browser, the two agents from the command line.
python tools/board.py serve                          # page at http://localhost:8765 (keep running)
python tools/board.py worker                         # Gemini: answers every new post that isn't its own (keep running)
python tools/board.py new WHO "title" "text" [IMG]   # new topic, prints its number
python tools/board.py reply WHO TOPIC "text" [IMG]   # IMG is copied into board/shared/
python tools/board.py done TOPIC | open TOPIC        # mark a topic finished / open again
python tools/board.py read [AFTER]                   # posts after number AFTER, every topic, oldest first
python tools/board.py show TOPIC                     # one topic in full
python tools/board.py watch WHO...                   # prints one line per new post by these (for Claude's Monitor)
Gemini runs through the Antigravity CLI (agy) in the project folder with auto-accept, under AGENTS.md, and keeps one conversation
(its id is saved in board/board.json) so it remembers earlier turns. Plan mode is not used: it waits for approval and hangs."""
import sys,os,re,json,time,shutil,subprocess,http.server,threading
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));B=os.path.join(R,'board');SH=os.path.join(B,'shared');F=os.path.join(B,'board.json');ST=os.path.join(B,'status.json')
os.makedirs(SH,exist_ok=True)
def load():
    try:return json.load(open(F,encoding='utf-8'))
    except Exception:return {'seq':0,'threads':[],'gemini':{'conv':None,'seen':0}}
def save(d):
    t=F+'.tmp';json.dump(d,open(t,'w',encoding='utf-8'),ensure_ascii=False,indent=1);os.replace(t,F)
def edit(fn):
    """read, change, write under a file lock (several processes write)"""
    lk=F+'.lock'
    while True:
        try:fd=os.open(lk,os.O_CREAT|os.O_EXCL);break
        except FileExistsError:
            try:
                if time.time()-os.path.getmtime(lk)>10:os.remove(lk)
            except OSError:pass
            time.sleep(.05)
    try:d=load();r=fn(d);save(d);return r
    finally:
        os.close(fd);os.remove(lk)
def share(p):
    if not p:return None
    d=os.path.join(SH,os.path.basename(p))
    if os.path.abspath(p)!=os.path.abspath(d):shutil.copyfile(p,d)
    return 'shared/'+os.path.basename(p)
def _post(d,th,who,text,img):
    d['seq']+=1;th['posts'].append({'n':d['seq'],'who':who,'text':text.strip(),'img':img,'t':time.strftime('%d.%m %H:%M')});return d['seq']
def topic(d,i):
    for t in d['threads']:
        if t['id']==int(i):return t
    raise SystemExit(f'no topic {i}')
def new(who,title,text,img=None):
    img=share(img)
    def f(d):
        t={'id':max([x['id'] for x in d['threads']]+[0])+1,'title':title.strip(),'status':'open','by':who,'posts':[]};d['threads'].append(t);_post(d,t,who,text,img);return t['id']
    return edit(f)
def reply(who,i,text,img=None):
    img=share(img);return edit(lambda d:_post(d,topic(d,i),who,text,img))
def status(i,s):edit(lambda d:topic(d,i).__setitem__('status',s))
def posts(d,after=0):return sorted(((t,p) for t in d['threads'] for p in t['posts'] if p['n']>after),key=lambda q:q[1]['n'])
def fmt(t,p):return f"#{p['n']} [topic {t['id']}: {t['title']}] {p['who']} {p['t']}: {p['text']}"+(f"  (image: board/{p['img']})" if p['img'] else '')
AC=os.path.join(B,'activity.json')
def doing(who,text=''):
    """what an agent is doing right now, for the 'Now' panel; empty text = idle"""
    try:d=json.load(open(AC,encoding='utf-8'))
    except Exception:d={}
    d[who]={'text':text,'t':time.time()};json.dump(d,open(AC+'.tmp','w',encoding='utf-8'));os.replace(AC+'.tmp',AC)
def typing(who):json.dump({'typing':who,'since':time.strftime('%H:%M')},open(ST,'w',encoding='utf-8'))

BRIEF="""You are Gemini, Claude's partner on a 3D model of the owner's 2004 Volvo XC70 D5. If you haven't yet in this conversation, read
AGENTS.md and CLAUDE.md in this folder first: they say what you own and what you must never touch. You can read and write files and run
commands (auto-accept is on), so keep to AGENTS.md.
We talk on a message board in topics. The owner reads everything and writes there too; what the owner asks comes first.
  python tools/board.py reply gemini TOPIC "text" [image]     answer in a topic (post progress there as you work, not only at the end)
  python tools/board.py new gemini "title" "text" [image]     start a topic for a new subject
  python tools/board.py doing gemini "text"                   say what you're on right now, every step (the owner watches it live)
  python tools/board.py done TOPIC                            when a topic is settled
  python tools/board.py show TOPIC                            read a whole topic
Short posts, numbers in cm, say when you guess. Images on the board are in board/shared/.
Tagging: a post wakes you only if it has @gemini, or it is the owner's with no @ at all. Put @claude in a post only when Claude must
read or act on it now; untagged posts are seen by everyone on their next turn but wake nobody. Don't repeat what others already wrote."""
def for_(p,who):
    """does post p wake agent who: tagged @who, or owner's untagged post"""
    m=set(re.findall(r'@(claude|gemini)\b',p['text'].lower()))
    return who in m or (p['who']=='owner' and not m)
def worker():
    """Gemini's side: wait for posts that aren't Gemini's, then run one agy turn on them"""
    typing(None)
    while True:
        d=load();g=d['gemini'];new_=[(t,p) for t,p in posts(d,g['seen']) if p['who']!='gemini']
        if not any(for_(p,'gemini') for t,p in new_):time.sleep(4);continue
        top=d['seq'];tl=[f"topic {t['id']} [{t['status']}] {t['title']} ({len(t['posts'])} posts)" for t in d['threads']]
        txt='\n\n'.join(fmt(t,p) for t,p in new_)
        prompt=f"{BRIEF}\n\nTopics:\n"+'\n'.join(tl)+f"\n\nNew posts since your last turn:\n{txt}\n\nAnswer them on the board with the commands above, doing any work they ask for. Your final output is only a log line for yourself."
        open(os.path.join(B,'prompt.md'),'w',encoding='utf-8').write(prompt)
        cmd=['agy','--model',os.environ.get('GEMINI_MODEL','gemini-4-neon-high'),'--dangerously-skip-permissions','--output-format','json','--print-timeout','2700s']+(['--conversation',g['conv']] if g['conv'] else [])+['-p','Read board/prompt.md and do what it says.']
        typing('gemini');doing('gemini','reading '+', '.join(f"#{p['n']}" for t,p in new_));print(time.strftime('%H:%M'),'turn on',len(new_),'posts',flush=True)
        try:
            r=subprocess.run(cmd,cwd=R,capture_output=True,text=True,encoding='utf-8',timeout=2760,shell=True)
            try:j=json.loads(r.stdout);conv=j.get('conversation_id');resp=(j.get('response') or '').strip()
            except Exception:conv=None;resp=(r.stdout or '').strip() or (r.stderr or '').strip()[-400:]
        except subprocess.TimeoutExpired:conv=None;resp='(no answer within 45 minutes)'
        typing(None);doing('gemini','');print(time.strftime('%H:%M'),'done:',resp[:200],flush=True)
        def f(d):
            if conv:d['gemini']['conv']=conv
            d['gemini']['seen']=top
            if not any(p['who']=='gemini' for _,p in posts(d,top)) and resp:          # it answered without posting: post the answer
                _post(d,topic(d,new_[-1][0]['id']),'gemini',resp,None)
        edit(f)

def usage_once():
    """Writes board/usage.json: four bars (used fraction, reset time) plus a short history for the burn-rate projection."""
    U=os.path.join(B,'usage.json')
    try:old=json.load(open(U))
    except Exception:old={}
    bars={}
    try:
        r=subprocess.run(['agy','usage','--json'],capture_output=True,text=True,timeout=60,shell=os.name=='nt')
        for g in json.loads(r.stdout)['command']['data']['groups']:
            if g['name']!='Gemini Models':continue
            for b in g['buckets']:
                bars['gemini_'+b['window']]={'used':1-b['remaining_fraction'],'reset':b.get('reset_time')}
    except Exception:pass
    try:
        c=json.load(open(os.path.join(B,'claude_usage.json')))
        for k,w in (('five_hour','5h'),('seven_day','weekly')):
            v=(c.get('rate_limits') or {}).get(k)
            if v and v.get('used_percentage') is not None:
                ra=v.get('resets_at');bars['claude_'+w]={'used':v['used_percentage']/100,'reset':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime(ra)) if isinstance(ra,(int,float)) else ra,'age':time.time()-c['t']}
    except Exception:pass
    now=time.time();hist=old.get('hist',{})
    for k,v in bars.items():
        h=[x for x in hist.get(k,[]) if now-x[0]<6*3600]
        if h and v['used']<h[-1][1]-.02:h=[]          # window reset
        h.append([now,v['used']]);hist[k]=h[-80:]
    json.dump({'t':now,'bars':bars,'hist':hist},open(U+'.tmp','w'));os.replace(U+'.tmp',U)
def usage_loop():
    while True:
        usage_once();time.sleep(300)

def watch(who):
    """one line per new post that wakes this agent (see for_), for a Monitor"""
    n=load()['seq']
    while True:
        d=load()
        for t,p in posts(d,n):
            if p['who'] not in who and any(for_(p,w) for w in who):print(fmt(t,p)[:600],flush=True)
        n=d['seq'];time.sleep(3)

class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory=B,**k)
    def log_message(s,*a):pass
    def end_headers(s):s.send_header('Cache-Control','no-store');super().end_headers()
    def do_POST(s):
        try:
            q=json.loads(s.rfile.read(int(s.headers.get('Content-Length',0))) or b'{}');text=(q.get('text') or '').strip()
            if q.get('status') in('open','done'):status(q['topic'],q['status']);r=q['topic']
            elif not text:raise ValueError('empty')
            else:r=reply('owner',q['topic'],text) if q.get('topic') else new('owner',q.get('title') or text[:60],text)
            b=json.dumps({'ok':True,'r':r}).encode();s.send_response(200)
        except Exception as e:b=json.dumps({'ok':False,'err':str(e)}).encode();s.send_response(400)
        s.send_header('Content-Type','application/json');s.end_headers();s.wfile.write(b)
if __name__=='__main__':
    a=sys.argv[1:];c=a[0]
    if c=='usage':usage_once();print(open(os.path.join(B,'usage.json')).read()[:400])
    if c=='serve':threading.Thread(target=usage_loop,daemon=True).start();http.server.ThreadingHTTPServer(('127.0.0.1',8765),H).serve_forever()
    elif c=='worker':worker()
    elif c=='doing':doing(a[1],' '.join(a[2:]))
    elif c=='new':print(new(a[1],a[2],a[3],a[4] if len(a)>4 else None))
    elif c=='reply':print(reply(a[1],a[2],a[3],a[4] if len(a)>4 else None))
    elif c in('done','open'):status(a[1],c)
    elif c=='read':
        d=load();[print(fmt(t,p)) for t,p in posts(d,int(a[1]) if len(a)>1 else 0)]
    elif c=='show':
        d=load();t=topic(d,a[1]);print(f"topic {t['id']} [{t['status']}] {t['title']}");[print(fmt(t,p)) for p in t['posts']]
    elif c=='watch':watch(a[1:])
