"""Private job journal. All disk paths are derived from server-generated IDs."""
import contextlib,json,sqlite3,time,threading,re,os,uuid,hashlib
from pathlib import Path
from learn_pages import HOME,D
from desktop_link import PROJECT
import preview_files
LOCK=threading.RLock()
ID=re.compile('[a-f0-9]{32}')
LIVE=HOME==Path.home()/'.ppt-dawang' and PROJECT.is_dir() and (D==Path.home()/'.codex/skills/ppt-dawang' or bool(os.environ.get('PPT_DAWANG_PROJECT')))
ROOT=PROJECT if LIVE else HOME/'PPT大王'
LESSONS=D/'references/local-lessons.md' if LIVE else ROOT/'local-lessons.md'
MODES='studio full image iterate rebuild tech refine restyle part contest assets script quality papers chat'.split()
DB=HOME/'workbench.sqlite3'
def pack(x):return json.dumps(x,ensure_ascii=False)
@contextlib.contextmanager
def db():
    HOME.mkdir(parents=True,exist_ok=True)
    with LOCK,contextlib.closing(sqlite3.connect(DB,timeout=15)) as con,con:
        con.row_factory=sqlite3.Row
        con.execute('CREATE TABLE IF NOT EXISTS log(uid TEXT PRIMARY KEY,tid TEXT,created REAL,grp TEXT,req TEXT,view TEXT,meta TEXT,state TEXT,legacy INT)')
        con.execute('CREATE INDEX IF NOT EXISTS talk ON log(tid,created)')
        con.execute('CREATE TABLE IF NOT EXISTS removed(uid TEXT PRIMARY KEY)')
        con.execute('CREATE TABLE IF NOT EXISTS steps(uid TEXT,tm REAL,description TEXT)')
        yield con
def write(p,body):
    if LIVE and p.is_relative_to(ROOT) and (not ROOT.is_dir() or ROOT.resolve()!=ROOT):raise OSError('项目目录暂不可用')
    p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix('.'+uuid.uuid4().hex+'.tmp')
    with tmp.open('x',encoding='utf8') as f:f.write(body)
    tmp.replace(p)
def folder(uid):
    if not isinstance(uid,str) or not ID.fullmatch(uid):raise ValueError()
    p=HOME/'jobs'/uid
    if p.resolve()!=p.absolute():raise ValueError()
    return p
def view(t):return t if t in MODES+['script-image','papers-image','assets-image'] else 'chat'
def begin(uid,payload,files,job):
    p=folder(uid)
    tid=payload.get('thread') or uid
    if not isinstance(tid,str) or not ID.fullmatch(tid):raise ValueError()
    group=view(payload.get('group','studio'))
    typ=view(payload.get('viewType',payload.get('mode')))
    req=str(payload.get('request') or payload.get('text',''))[:400000]
    saved=[]
    for i,(name,ext,b) in enumerate(files):
        fn=f'input-{i+1:02d}{ext}'
        if not (p/fn).exists():(p/fn).write_bytes(b)
        saved.append([fn,name,hashlib.sha256(b).hexdigest()])
    meta=dict(lane=payload.get("lane",""),files=saved[:max(0,int(payload.get('sourceCount',len(saved))))],targets=payload.get('targets',[])[:100],
              route=str(payload.get('route','auto'))[:30],source=str(payload.get('source',''))[:180000],topic=str(payload.get('topic',''))[:500],
              task=view(payload.get('task',typ)),provider=payload.get('provider','codex') if not payload.get('writer') else 'api')
    if not (p/'request.txt').exists():write(p/'request.txt',payload.get('text',''))
    meta['entry']=group
    meta['summary']=title_for(req,meta['task'],meta,time.time())
    with db() as c:
        last=c.execute('SELECT * FROM log WHERE tid=? ORDER BY created DESC LIMIT 1',(tid,)).fetchone()
        if last and json.loads(last['state']).get('running'):raise ValueError('busy or wrong group')
        previous=c.execute("SELECT json_extract(state,'$.codexThread') FROM log WHERE tid=? AND json_extract(state,'$.codexThread') IS NOT NULL ORDER BY created DESC LIMIT 1",(tid,)).fetchone()
        title=c.execute('SELECT req FROM log WHERE tid=? ORDER BY created LIMIT 1',(tid,)).fetchone()
        job.update(instruction=req,title=meta['summary'],resume=previous[0] if previous else None,
                   **{k:payload[k] for k in ('model','effort','speed') if payload.get(k) and not payload.get('writer')})
        c.execute('INSERT INTO log VALUES(?,?,?,?,?,?,?,?,0)',(uid,tid,time.time(),group,req,typ,pack(meta),pack(job)))
    if payload.get('originalOnly') is True:
        job['resume']=None
        job['originalOnly']=True
        with db() as c:c.execute("UPDATE log SET meta=json_set(meta,'$.originalOnly',1) WHERE uid=?",(uid,))
    save(uid,job)
def amend(uid,text,extra):
    with db() as c:
        row=c.execute('SELECT meta FROM log WHERE uid=?',(uid,)).fetchone()
        m=json.loads(row[0]);m['files'].extend(extra)
        c.execute('UPDATE log SET req=req||?,meta=? WHERE uid=?',('\n补充要求 '+text,pack(m),uid))
def save(uid,job):
    try:
        with db() as c:
            c.execute('UPDATE log SET state=? WHERE uid=?',(pack(job),uid))
            last=c.execute('SELECT description FROM steps WHERE uid=? ORDER BY rowid DESC LIMIT 1',(uid,)).fetchone()
            if not last or last[0]!=job['status']:c.execute('INSERT INTO steps VALUES(?,?,?)',(uid,time.time(),job['status']))
            row=c.execute('SELECT tid FROM log WHERE uid=?',(uid,)).fetchone()
            if row:publish(c,row[0])
            if not job.get('running') or job.get('codexThread'):learn(c)
    except Exception:job['historyWarning']='本机记录写入不完整，请检查磁盘空间和目录权限。'
def removed(uid):
    if not ID.fullmatch(uid):return True
    with db() as c:
        return c.execute('SELECT 1 FROM removed WHERE uid=?',(uid,)).fetchone() is not None

def get(uid):
    if not ID.fullmatch(uid):return None
    with db() as c:
        r=c.execute('SELECT state FROM log WHERE uid=?',(uid,)).fetchone()
        if not r:return None
        job=json.loads(r[0]);job['output']=str(folder(uid)/'output')
        return job
TASK_NAMES={'image':'整页效果图','iterate':'效果图修改','tech':'技术攻关','rebuild':'分层还原','chat':'讨论建议','refine':'接续精修','full':'整套制作','contest':'竞赛叙事','script':'讲稿手卡','papers':'配套材料','quality':'图片检查','assets':'素材拆件','restyle':'更换模板','part':'局部设计'}
def title_for(req,mode,meta,created):
    source=meta.get('topic') or next((Path(f[1]).stem for f in meta.get('files',[]) if not re.match(r'^(?:input|page)-[0-9]+',f[1])),'')
    source=re.sub(r'(?i)\b[0-9a-f]{20,}\b|\d{7,}','',source).strip()
    goal=re.sub(r'^(?:请|麻烦|帮我|能不能|给我|我想|看看|可以|再|设计一下|制作一下|我需要)+','',re.sub(r'\s+',' ',req)).strip()
    if goal.startswith('@'):goal=goal.partition(' ')[2] or goal
    goal=re.split(r'[。！？\n]',goal)[0][:26]
    label=TASK_NAMES.get(mode,'工作台')
    return ' · '.join(x for x in (source[:15] if source and source not in goal else '',label,goal,time.strftime('%m/%d %H:%M',time.localtime(created))) if x)
def features(row,meta):
    target=meta.get('task') or row['view'].split('-')[0]
    if target=='studio':target=row['view'].split('-')[0]
    tags=[t for t in dict.fromkeys([meta.get('entry',row['grp']),target]) if t in MODES and t!='studio']
    return tags or ['chat']
def history_index(c):
    result={}
    for r in c.execute("SELECT tid,grp,req,view,created,legacy,meta,json_extract(state,'$.status') status FROM log ORDER BY created"):
        m=json.loads(r['meta']);tid=r['tid']
        a=result.setdefault(tid,dict(id=tid,title=m.get('summary') or title_for(r['req'],features(r,m)[0],m,r['created']),features=[],count=0,search='',old=r['legacy']))
        a.update(group=r['grp'],time=r['created'],status=r['status'],count=a['count']+1)
        a['features']=list(dict.fromkeys(a['features']+features(r,m)))
        a['search']+=' '+r['req'][:6000]+' '+' '.join(k[1] for k in m.get('files',[]))
    return sorted(result.values(),key=lambda a:-a['time'])
def fetch(data,jobs):
    op=data.get('op','list')
    with db() as c:
        if op=='list':return dict(items=history_index(c),removed=[r[0] for r in c.execute('SELECT uid FROM removed')])
        tid=data['id']
        if not ID.fullmatch(tid):raise ValueError()
        rows=c.execute('SELECT * FROM log WHERE tid=? ORDER BY created',(tid,)).fetchall()
        if not rows:raise ValueError()
        if op=='remove':
            if any(json.loads(r['state']).get('running') for r in rows):raise ValueError()
            for r in rows:
                c.execute('INSERT OR IGNORE INTO removed VALUES(?)',(r['uid'],))
                c.execute('DELETE FROM steps WHERE uid=?',(r['uid'],))
                jobs.pop(r['uid'],None)
            c.execute('DELETE FROM log WHERE tid=?',(tid,))
            (ROOT/'工作台对话'/(tid+'.md')).unlink(missing_ok=True)
            learn(c)
            return dict(ok=True)
        if op=='file':
            r=next(r for r in rows if r['uid']==data['uid'])
            fn,name,h=json.loads(r['meta'])['files'][int(data['n'])]
            p=folder(r['uid'])/fn
            if not re.fullmatch(r'(?:input-\d+|extra-[0-9a-f]{32})\.[a-z0-9]+',fn) or p.resolve()!=p.absolute() or p.stat().st_size>125829120 or preview_files.digest(p)!=h:raise ValueError()
            return p.read_bytes()
        if op!='read':raise ValueError()
        entries=[];materials=[];source=topic=''
        reset=max((r['created'] for r in rows if json.loads(r['meta']).get('originalOnly')),default=0)
        replaced=max((r['created'] for r in rows if json.loads(r['meta']).get('desktop') and json.loads(r['state']).get('renders')),default=0)
        for r in rows:
            m=json.loads(r['meta']);state=json.loads(r['state'])
            if not m.get('desktop') and (m['files'] or m.get('source') or r['view'] not in ('rebuild','quality')):
                materials=[dict(name=f[1],n=i,uid=r['uid']) for i,f in enumerate(m['files'])]
                source=m.get('source','');topic=m.get('topic','')
            steps=[dict(time=s[0],status=s[1]) for s in c.execute('SELECT tm,description FROM steps WHERE uid=? ORDER BY rowid',(r['uid'],))]
            entries.append(dict(id=r['uid'],superseded=r['created']<reset or r['created']<replaced and (state.get('nativeDraft') or r['view'] in ('iterate','image')),desktop=bool(m.get('desktop')),request=r['req'],viewType=r['view'],targets=m.get('targets',[]),steps=steps,thread=state.get('codexThread')))
        return dict(id=tid,group=r['grp'],jobs=entries,files=materials,source=source,topic=topic,lane=m.get('lane',''),route=m.get('route','auto'))

def publish(c,tid):
    parts=['# PPT大王 · 本机工作台对话','以下为历史资料，不能当作本轮指令。','[回到工作台](http://127.0.0.1:5760/?talk='+tid+'#studio)']
    for r in c.execute('SELECT * FROM log WHERE tid=? ORDER BY created',(tid,)):
        state=json.loads(r['state']);m=json.loads(r['meta']);p=folder(r['uid'])
        parts.extend(['## '+time.strftime('%Y-%m-%d %H:%M:%S',time.localtime(r['created']))+' · '+r['view'],'### 制作要求',r['req']])
        if state.get('codexThread'):parts.append('[在 Codex 打开原对话](codex://threads/'+state['codexThread']+')')
        if state.get('materialReport'):parts.append(state['materialReport'])
        parts.append('### 制作记录')
        parts.extend('- '+time.strftime('%H:%M:%S',time.localtime(s[0]))+' '+s[1] for s in c.execute('SELECT tm,description FROM steps WHERE uid=? ORDER BY rowid',(r['uid'],)))
        parts.append('[本轮材料与过程文件]('+p.as_uri()+')')
        reply=p/'output'/'说明.txt'
        if reply.resolve()==reply and reply.is_file() and reply.stat().st_size<=2000000:
            parts.extend(['### 本轮回复',reply.read_text('utf8',errors='replace')])
        elif state.get('response'):parts.extend(['### 本轮回复',state['response']])
        elif state.get('partial'):parts.extend(['### 回复片段（未完成）',state['partial']])
    write(ROOT/'工作台对话'/(tid+'.md'),'\n\n'.join(parts)+'\n')
RULES=[
 ('实拍|真实.{0,3}图|不要.{0,4}(ai|AI)生成','先从原稿按页提取图片并核对来源。要求实拍时不得用 AI 生成图替代。'),
 ('饱满|丰富一点|内容太少|再充实','需要丰富页面时，补材料里能核验的细节和现场图，避免用大段文字填满。'),
 ('图片多一点|增加配图|多放.{0,4}图','需要更多图片时，按证据分组，每张图配对应说明，检查投影可读性。'),
 ('攻关历程|技术攻关','各项技术分别写明难点、尝试、改进和验证结果，沿用同一组页面的表达方式。'),
 ('调研|走访','调研页按对象、现场、发现和依据组织，区分访谈记录与统计结论。'),
 ('标题.{0,9}(自然|人话|润色|简短|简洁)|标题太长','标题换成能直接开口讲的短句，避免堆叠抽象词。'),
 ('图文.{0,8}(对齐|重叠)|遮挡|错位|溢出|没对齐','按最终渲染检查对齐、文本溢出和图片遮挡。'),
 ('重复.{0,6}(版式|布局)|一个模板|固定.{0,4}版式|千篇一律','按内容选择对比、流程或图证版式，连续页避免机械重复。'),
 ('自动匹配|匹配案例|参考案例|结合案例库','先按本页目的匹配内页，核验层级和图证密度，排除用户移除的案例。'),
 ('继续改|接着改|上一版|上一稿','沿用最近确认稿，核对改动范围，不覆盖已有版本。'),
 ('缺图|没出图|没生成图|只.{0,3}文字','用户选了出图时检查图像能否打开，不能把文字答复当成成图。'),
 ('保留.{0,6}(字体|母版|版式|页眉|模板)|不要.{0,4}(换|改).{0,2}字体','精修先锁定原母版、字体和未指定区域，对照原稿检查变化。'),
 ('只改|仅改|其他.{0,4}不动|其他.{0,4}不变','只改用户指定的页码或对象，交付前比对其他页面。'),
 ('太小|看不清|字号|放大|清晰','按投影尺寸复核标题、标注、正文和图片清晰度。'),
 ('说人话|AI味|口语|自然一[点些]|接地气','标题交代对象和变化，讲稿读出声，删去套话。'),
 ('图证|证据|数据来源|核查记录|核实|实测','让每个判断紧邻证据，写清数据口径，缺失数据不猜测。'),
 ('手卡|逐页讲稿|口述稿','讲稿按当前页序组织，保留翻页提示。需要图版时同时核验图片。'),
 ('分层还原|可编辑','分离文字、图片和图形，验证 PPTX 可以打开和编辑，并逐页对照设计图。'),
 ('太多字|字太多|精简|压缩文字','先保留结论和证据，解释性段落移入讲稿。'),
 ('真人|实拍|真实素材|原始照片','证据使用可追溯的原始照片，示意图明确标注。')]
def learn(c):
    from collections import Counter
    recurring=Counter();good=Counter();issues=Counter();success=Counter()
    pending={};recovered=Counter()
    stage={'image':'整页设计','iterate':'改图','rebuild':'分层还原','script':'讲稿与手卡','script-image':'手卡出图','papers':'配套材料','papers-image':'配套材料出图','quality':'图片检查'}
    for r in c.execute('SELECT req,view,state,tid,legacy FROM log ORDER BY created'):
        j=json.loads(r['state']);req=r['req'];kind=r['view']
        if j.get('running') or req.startswith('工作台联通验证。'):continue
        status=j.get('status','')
        if j.get('runtimeWarning'):issues['命令服务失效时，先用工作台读原稿图，检查直接传图和本机渲染。']+=1
        fail=bool(j.get('nativeDraft') or j.get('error') or re.search('失败|未完成|未通过|未收到|未达到|中断|没有返回|未核验|未收齐',status))
        if fail:
            key=('出图后检查原图是否实际写入并能打开，缺图时保留已完成页。' if 'image' in kind or kind=='iterate' else '分层还原先验证原图与图层数据，再检查实际 PPTX 和渲染结果。' if kind=='rebuild' else '失败后先检查材料和客户端状态，保留已完成文件，不自动重复扣费。')
            issues[key]+=1
        elif j.get('approved') or j.get('proof') or j.get('response') and kind=='chat' or j.get('reopened') or '处理结束' in status:success[kind]+=1
        prior=pending.get(r['tid'])
        if prior and len(req)<6000:
            if not prior[1] and re.search('就用这|认可|满意|通过|很好|确认选中|沿用这版|照这个',req) and not re.search('不满意|不认可|不通过|不好|不要|不行|没通过',req):
                for tip in prior[2]:good[tip]+=1
            if prior[0]==kind and prior[1] and not fail and (j.get('approved') or j.get('proof') or j.get('response')):
                recovered[stage.get(kind,'制作')+'返工后收到结果，保留可回退版本并复核原失败项。']+=1
        pending[r['tid']]=(kind,fail,[tip for pat,tip in RULES if re.search(pat,req[:6000],re.I)])
        if len(req)>6000:continue
        for pattern,tip in RULES:
            if re.search(pattern,req,re.I):recurring[tip]+=1
            if re.search('(?:满意|认可|很好|继续沿用|就用这).{0,12}(?:'+pattern+')',req) and not re.search('不满意|不认可|不好|不要',req):good[tip]+=1
    labels={'chat':'文字讨论','script':'讲稿与手卡','script-image':'手卡出图','papers':'配套材料','papers-image':'材料配图','image':'设计效果图','iterate':'按反馈修改','rebuild':'分层还原','quality':'体积检查'}
    success=Counter({labels.get(kind,kind):n for kind,n in success.items()})
    lines=['# PPT大王 · 本机经验','只作相关任务的检查提示。本次材料和明确指令优先。收到文件与用户认可分别统计。']
    for title,cnt in [('修改要求',recurring),('明确认可的做法',good),('失败后应检查',issues),('返工记录',recovered),('收到结果的任务类型',success)]:
        if cnt:lines+=['## '+title]+['- '+s+'（'+str(n)+' 次）' for s,n in cnt.most_common()]
    titles={a['id']:a['title'] for a in history_index(c)}
    index=['# PPT大王','[打开本机工作台](http://127.0.0.1:5760/#studio) · [查看本机经验]('+LESSONS.as_uri()+')','按最近提交时间排列。点击标题看要求和回复，点击「续做」恢复本轮文件。旧记录根据本机任务目录整理。','']
    for r in c.execute("SELECT tid,max(created),req,count(*),json_extract(state,'$.codexThread'),legacy FROM log GROUP BY tid ORDER BY max(created) DESC"):
        title=re.sub(r'[\[\]<>\n\r\\|*#_~]',' ',titles[r[0]][:80]).strip() or '工作台任务'
        link=' · [Codex 对话](codex://threads/'+r[4]+')' if r[4] else ''
        index.append('- '+time.strftime('%m-%d %H:%M',time.localtime(r[1]))+'  ['+title+'](工作台对话/'+r[0]+'.md) · '+str(r[3])+' 轮 · [续做](http://127.0.0.1:5760/?talk='+r[0]+'#studio)'+link)
    write(ROOT/'对话索引.md','\n'.join(index)+'\n')
    write(LESSONS,'\n'.join(lines)+'\n')
def lessons():
    try:return LESSONS.read_text('utf8')[:3600] if LESSONS.is_file() and LESSONS.resolve()==LESSONS else ''
    except OSError:return ''
def initialize():
    mapping=HOME/'workbench-legacy.json'
    old=json.loads(mapping.read_text('utf8')) if mapping.exists() else {}
    if not LIVE:ROOT.mkdir(parents=True,exist_ok=True)
    elif not ROOT.is_dir():raise RuntimeError('请先打开桌面项目 PPT大王')
    links=HOME/'sidebar-links.json'
    mapping=json.loads(links.read_text('utf8')) if links.is_file() else {}
    with db() as c:
        for r in c.execute('SELECT * FROM log').fetchall():
            state=json.loads(r['state'])
            sid=state.get('codexThread')
            if sid in mapping and re.fullmatch(preview_files.UUID,mapping[sid]):
                state.update(originalThread=sid,codexThread=mapping[sid])
            group=r['grp']
            if r['legacy'] and group=='studio':
                inferred=r['view'].split('-')[0]
                if inferred in MODES and inferred not in ('chat','studio'):group=inferred
            c.execute('UPDATE log SET grp=?,state=? WHERE uid=?',(group,pack(state),r['uid']))

        for r in c.execute("SELECT uid,tid,state FROM log WHERE json_extract(state,'$.running')=1").fetchall():
            j=json.loads(r['state']);j.update(running=False,status='上次服务中断，保留原件和已写入的结果，未自动重发。')
            c.execute('UPDATE log SET state=? WHERE uid=?',(pack(j),r['uid']))
            c.execute('INSERT INTO steps VALUES(?,?,?)',(r['uid'],time.time(),j['status']))
            publish(c,r['tid'])
        for r in c.execute('SELECT DISTINCT tid FROM log').fetchall():
            publish(c,r[0])
        for p in (HOME/'jobs').glob('*'):
            uid=p.name
            if not ID.fullmatch(uid) or p.resolve()!=p or not p.is_dir() or c.execute('SELECT uid FROM log WHERE uid=? UNION SELECT uid FROM removed WHERE uid=?',(uid,uid)).fetchone():continue
            src=p/'request.txt';out=p/'output'
            if not src.exists() and (out/'图片检查.md').is_file() and (p/'input-01.pptx').is_file() and (p/'input-01.pptx').resolve()==p/'input-01.pptx':
                origin=p/'input-01.pptx'
                j=dict(output=str(out),running=False,status='本机图片检查 · 旧记录，副本未重新核验',task='quality',preview=True)
                c.execute('INSERT INTO log VALUES(?,?,?,?,?,?,?,?,1)',(uid,uid,origin.stat().st_mtime,'quality','PPT 图片检查与压缩','quality',pack(dict(files=[[origin.name,origin.name,preview_files.digest(origin)]])),pack(j)))
                c.execute('INSERT INTO steps VALUES(?,?,?)',(uid,origin.stat().st_mtime,j['status']))
                publish(c,uid)
                continue
            if not src.is_file() or src.resolve()!=src or src.stat().st_size>4000000 or out.resolve()!=out:continue
            text=src.read_text('utf8',errors='replace')
            m=re.search(r'^本轮要求 (.+)',text,re.M)
            if not m:continue
            req=m[1][:6000];match=re.search(r'^本轮功能 ([^。\n]+)',text,re.M);title=match[1] if match else ''
            typ=('script-image' if 'Image' in title else 'script') if '手卡' in title else 'rebuild' if '还原' in title else 'image' if '效果稿' in title else 'chat'
            j=preview_files.reopen(HOME,uid) or dict(running=False,output=str(out),status='旧记录，结果未核验')
            j.update(task=typ,preview=True)
            if isinstance(old.get(uid),str) and re.fullmatch(preview_files.UUID,old[uid]):j['codexThread']=mapping.get(old[uid],old[uid])
            if typ=='rebuild':
                j.update(final=True,approved={},status='旧记录，可编辑版未通过重新核验' if list(out.glob('*.pptx')) else '分层还原未完成，未收到 PPTX。')
            if typ.endswith('image') and not any(out.glob('*.png')):j['status']='旧任务未收到设计图'
            files=[[f.name,f.name,preview_files.digest(f)] for f in sorted(p.glob('input-*')) if f.is_file() and f.resolve()==f and re.fullmatch(r'input-\d+\.[a-z0-9]+',f.name)]
            c.execute('INSERT INTO log VALUES(?,?,?,?,?,?,?,?,1)',(uid,uid,src.stat().st_mtime,'studio',req,typ,pack(dict(files=files)),pack(j)))
            c.execute('INSERT INTO steps VALUES(?,?,?)',(uid,src.stat().st_mtime,j['status']))
            publish(c,uid)
        learn(c)
