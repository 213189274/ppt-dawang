"""Connect finished desktop turns only to their own tracked local conversation."""
import hashlib,json,os,re,shutil,time,threading,uuid,zipfile
from pathlib import Path
import local_history as j
import desktop_link as d
import preview_files
from urllib.parse import unquote
LOCK=threading.Lock()
last=None
def linked(turn,root):
    if turn['status']!='completed':return
    req='\n'.join(x['text'] for i in turn['items'] if i['type']=='userMessage' for x in i.get('content',[]) if x['type']=='text')
    response='\n'.join(i['text'] for i in turn['items'] if i['type']=='agentMessage' and i.get('phase')=='final_answer')
    if not req or not response:return
    files={}
    for value in re.findall(r'\]\(([^)\n]+)\)',response):
        path=Path(unquote(value))
        if not path.is_absolute() or path.parent!=root or path.resolve()!=path or not path.is_file():continue
        if path.suffix.lower() not in {'.pptx','.png','.pdf','.docx','.jpg'}:continue
        if not turn['startedAt']-3<=path.stat().st_mtime<=turn['completedAt']+5:continue
        if path.stat().st_size>125829120 or path.stat().st_size<100:continue
        if path.suffix.lower() in ('.png','.jpg') and not preview_files.safe_image(path):continue
        if path.suffix.lower()=='.pdf' and not path.read_bytes().startswith(b'%PDF'):continue
        if path.suffix.lower() in ('.pptx','.docx'):
            with zipfile.ZipFile(path) as z:
                if sum(i.file_size for i in z.infolist())>380000000 or z.testzip() is not None:continue
                if ('ppt/presentation.xml' if path.suffix.lower()=='.pptx' else 'word/document.xml') not in z.namelist():continue
        files[path.name]=path
    if not files or sum(p.stat().st_size for p in files.values())>320000000:return
    return re.sub(r'["“]?[A-Za-z]:[\\/][^\n"”]*?\.pptx["”]?', '本次原稿',req,flags=re.I)[:6000],response,files

def sync():
    root=d.PROJECT/'output'
    if not root.is_dir() or root.resolve()!=root:return 0
    with j.db() as c:
        rows=c.execute('select * from log order by created').fetchall()
    seen=set();parents={}
    for r in rows:
        state=json.loads(r['state']);sid=state.get('codexThread')
        if sid:parents[sid]=r
        if state.get('codexTurn'):seen.add(state['codexTurn'])
    if not parents:return 0
    count=0
    with d.Link() as client:
        project=client.project()
        for sid,r in parents.items():
            if json.loads(r['state']).get('running'):continue
            try:t=client.call('thread/read',dict(threadId=sid,includeTurns=True))['thread']
            except Exception:continue
            if t.get('projectId')!=project or Path(t['cwd'])!=d.PROJECT:continue
            for turn in t['turns']:
                if turn['id'] in seen or (turn.get('completedAt') or 0)<=r['created']:continue
                data=linked(turn,root)
                if not data:continue
                req,reply,files=data
                uid=hashlib.sha256((sid+turn['id']).encode()).hexdigest()[:32]
                with j.db() as c:
                    if c.execute('SELECT uid FROM removed WHERE uid=? UNION SELECT uid FROM log WHERE uid=?',(uid,uid)).fetchone():continue
                    if not c.execute('select 1 from log where uid=?',(r['uid'],)).fetchone():continue
                    out=j.folder(uid)/'output';out.mkdir(parents=True,exist_ok=True)
                    hashes={}
                    for name,src in files.items():
                        dst=out/name
                        if not dst.exists():
                            with src.open('rb') as a,dst.open('xb') as b:shutil.copyfileobj(a,b)
                        if dst.resolve()!=dst or preview_files.digest(src)!=preview_files.digest(dst):raise ValueError('changed file')
                        hashes[name]=preview_files.digest(dst)
                    images=sorted(k for k in hashes if k.lower().endswith(('.png','.jpg')))
                    decks=[k for k in hashes if k.lower().endswith('.pptx')]
                    render={decks[0]:images} if len(decks)==1 else {}
                    meta=json.loads(r['meta']);meta.update(files=[],desktop=True)
                    stamp=turn['completedAt']
                    state=dict(running=False,final=True,output=str(out),desktop=True,approved=hashes,renders=render,status='已同步桌面对话中的新版文件',response=reply,codexThread=sid,codexTurn=turn['id'])
                    c.execute('insert into log values(?,?,?,?,?,?,?,?,0)',(uid,r['tid'],stamp,r['grp'],req,'full' if decks else 'chat',j.pack(meta),j.pack(state)))
                    c.execute('insert into steps values(?,?,?)',(uid,stamp,state['status']))
                    j.publish(c,r['tid']);j.learn(c);count+=1
    return count
def check():
    global last
    root=d.PROJECT/'output'
    if not j.LIVE or not root.is_dir() or root.resolve()!=root or not LOCK.acquire(False):return
    try:
        now=time.time()
        newest=max((f.stat().st_mtime for f in root.iterdir() if f.is_file() and not f.is_symlink()),default=0)
        if not newest or last==newest or now-newest<3:return
        if sync() or now-newest>180:last=newest
    finally:LOCK.release()
def start():
    if not j.LIVE:return
    def watch():
        while True:
            try:check()
            except Exception:pass
            time.sleep(20)
    threading.Thread(target=watch,daemon=True).start()
