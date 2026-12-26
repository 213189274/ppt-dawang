"""Hosted PPT 大王 service. Never exposes the local workbench or starts a CLI."""
import os,sys,time,json,secrets,uuid,hashlib,re,base64,tempfile,threading
from pathlib import Path
from urllib.parse import urlencode,urlsplit
from sqlalchemy import create_engine,text
from cryptography.fernet import Fernet
from fastapi import FastAPI,Depends,HTTPException,Header,Request,Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
import httpx

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import local_api,model_tasks
from design_policy import needs_redesign

env=os.environ
origin=env['SITE_ORIGIN'].rstrip('/')
front=env['SITE_URL']
if not front.startswith(origin+'/'):raise RuntimeError('SITE_URL must be under SITE_ORIGIN')
vault=Fernet(env['VAULT_KEY'].encode())
db=create_engine(env['DATABASE_URL'],pool_pre_ping=True)
app=FastAPI(docs_url=None,redoc_url=None,openapi_url=None)
app.add_middleware(CORSMiddleware,allow_origins=[origin],allow_methods=['GET','POST','DELETE'],allow_headers=['Authorization','Content-Type'])
queue=None
if env.get('REDIS_URL'):
    import redis
    queue=redis.Redis.from_url(env['REDIS_URL'],socket_timeout=6,decode_responses=True)
bucket=env.get('S3_BUCKET')
if bucket:
    import boto3
    store=boto3.client('s3',endpoint_url=env.get('S3_ENDPOINT') or None)
else:
    root=Path(env['STORAGE_DIR']).resolve();root.mkdir(parents=True,exist_ok=True)

def init():
    tables=['users (id varchar(32) primary key, account varchar(300) unique, password text)',
      'tokens (digest varchar(64) primary key, owner varchar(32), expires bigint)',
      'oauth (state varchar(128) primary key, verifier text, expires bigint)',
      'profiles (id varchar(32) primary key, owner varchar(32), data text)',
      'cases (id varchar(32) primary key, owner varchar(32), title text)',
      'threads (id varchar(32) primary key, owner varchar(32), category text, title text)',
      'jobs (id varchar(32) primary key, owner varchar(32), thread varchar(32), created bigint, updated bigint, state text, status text, meta text, result text)',
      'limits (id varchar(128) primary key, hits integer)']
    with db.begin() as c:
        for table in tables:c.execute(text('create table if not exists '+table))
        c.execute(text('create index if not exists history on jobs(owner,thread,created)'))

def run(sql,**args):
    with db.begin() as c:
        result=c.execute(text(sql),args)
        return [dict(v) for v in result.mappings()] if result.returns_rows else result.rowcount

def get(sql,**args):
    rows=run(sql,**args)
    if not rows:raise HTTPException(404,'找不到记录。')
    return rows[0]

def put(path,data):
    if bucket:store.put_object(Bucket=bucket,Key=path,Body=data)
    else:
        p=root/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
def read(path):
    if bucket:return store.get_object(Bucket=bucket,Key=path)['Body'].read()
    return (root/path).read_bytes()
def remove(path):
    if bucket:store.delete_object(Bucket=bucket,Key=path)
    else:(root/path).unlink(missing_ok=True)

def uid():return uuid.uuid4().hex
def now():return int(time.time())
def digest(t):return hashlib.sha256(t.encode()).hexdigest()
def encode(s):return json.dumps(s,ensure_ascii=False)
def error(msg):raise HTTPException(400,msg)
def token(owner):
    v=secrets.token_urlsafe(40)
    run('insert into tokens values(:d,:u,:t)',d=digest(v),u=owner,t=now()+604800)
    return dict(token=v)
def user(authorization:str=Header(default='')):
    if authorization.startswith('Bearer '):
        rows=run('select owner from tokens where digest=:d and expires>:n',d=digest(authorization[7:]),n=now())
        if rows:return rows[0]['owner']
    raise HTTPException(401,'请先登录。')

@app.middleware('http')
async def guard(req:Request,call_next):
    if req.method=='POST':
        if not req.headers.get('content-type','').startswith('application/json'):return Response(status_code=415)
        cap={'/job':181000000,'/cases':15000000}.get(req.url.path,18000)
        size=req.headers.get('content-length','')
        if not size.isdigit() or int(size)>cap:return Response(status_code=413)
    res=await call_next(req)
    res.headers.update({'cache-control':'no-store','x-content-type-options':'nosniff'})
    return res
@app.exception_handler(RequestValidationError)
async def validation_error(req,exc):return JSONResponse({'detail':'参数无效。'},status_code=422)
@app.get('/health')
def health():
    run('select 1 from users limit 1')
    if queue:queue.ping()
    return {'version':'2.0.0','queue':'redis' if queue else 'database'}

def derive(password,salt):
    return hashlib.scrypt(password.encode(),salt=salt,n=2**15,r=8,p=1,maxmem=67108864).hex()
@app.post('/register')
@app.post('/login')
def auth(data:dict,request:Request):
    addr=str(data.get('email','')).lower().strip();pw=data.get('password','')
    if not re.fullmatch(r'[^@\s:]+@[^@\s]+\.[^@\s]+',addr) or len(addr)>250 or not isinstance(pw,str) or not 10<=len(pw)<=256:error('请填写有效邮箱和至少 10 位密码。')
    key=digest(addr)+str(now()//300)
    if run('insert into limits values(:k,1) on conflict(id) do update set hits=limits.hits+1 returning hits',k=key)[0]['hits']>15:raise HTTPException(429,'请稍后再试。')
    if request.url.path.endswith('/register'):
        u=uid();salt=os.urandom(16)
        if not run('insert into users values(:u,:a,:p) on conflict(account) do nothing',u=u,a=addr,p=salt.hex()+derive(pw,salt)):error('无法注册，请尝试登录。')
        return token(u)
    rows=run('select * from users where account=:a',a=addr)
    old=rows[0]['password'] if rows else '0'*160
    if not secrets.compare_digest(derive(pw,bytes.fromhex(old[:32])),old[32:]) or not rows:error('邮箱或密码错误。')
    return token(rows[0]['id'])
@app.post('/logout')
def logout(authorization:str=Header(),u=Depends(user)):
    run('delete from tokens where digest=:d',d=digest(authorization[7:]));return {}
@app.get('/oauth')
def begin():
    client=env.get('GITHUB_CLIENT_ID')
    if not client or not env.get('GITHUB_CLIENT_SECRET'):error('尚未配置 GitHub 登录，可使用邮箱。')
    state=secrets.token_urlsafe(32);v=secrets.token_urlsafe(48)
    run('delete from oauth where expires<=:n',n=now())
    run('insert into oauth values(:s,:v,:t)',s=state,v=v,t=now()+600)
    return dict(state=state,url='https://github.com/login/oauth/authorize?'+urlencode(dict(client_id=client,state=state,redirect_uri=front,code_challenge=base64.urlsafe_b64encode(hashlib.sha256(v.encode()).digest()).decode().rstrip('='),code_challenge_method='S256')))
@app.post('/oauth')
def finish(data:dict):
    v=get('delete from oauth where state=:s and expires>:n returning verifier',s=data.get('state'),n=now())
    try:
        r=httpx.post('https://github.com/login/oauth/access_token',headers={'Accept':'application/json'},data=dict(client_id=env['GITHUB_CLIENT_ID'],client_secret=env['GITHUB_CLIENT_SECRET'],code=data['code'],code_verifier=v['verifier'],redirect_uri=front))
        account='github:'+str(int(httpx.get('https://api.github.com/user',headers={'Authorization':'Bearer '+r.json()['access_token']}).json()['id']))
    except Exception:error('GitHub 登录失败，请重新登录。')
    run("insert into users values(:u,:a,'') on conflict(account) do nothing",u=uid(),a=account)
    return token(get('select id from users where account=:a',a=account)['id'])

def profile(u,i):
    obj=json.loads(vault.decrypt(get('select data from profiles where owner=:u and id=:i',u=u,i=i)['data'].encode()))
    if local_api.endpoints().get(obj['name'])!=(obj['kind'],obj['url']):error('接口配置已更改，请重新添加密钥。')
    return obj
@app.get('/keys')
def keys(u=Depends(user)):
    rows=run('select * from profiles where owner=:u',u=u);items=[]
    for row in rows:
        p=json.loads(vault.decrypt(row['data'].encode()))
        items.append(dict(id=row['id'],name=p['name'],alias=p['alias'],kind=p['kind'],model=p['model']))
    return dict(endpoints=local_api.endpoints(),profiles=items)
@app.post('/keys')
def save_key(data:dict,u=Depends(user)):
    if data.get('remove'):run('delete from profiles where owner=:u and id=:i',u=u,i=data['remove'])
    elif data.get('test'):
        p=profile(u,data['test'])
        try:model_tasks.probe(p);return dict(ok=True)
        except Exception as e:error(model_tasks.explain(e))
    else:
        name=data.get('name');model=data.get('model','');key=data.get('key','');i=uid()
        alias=str(data.get('alias','')).strip()[:36] or '密钥 '+i[:5]
        if name not in local_api.endpoints() or not re.fullmatch(r'[\x21-\x7e]{1,4096}',key) or not re.fullmatch(r'[\w][\w./:-]{0,119}',model) or key in alias or key in model:error('请核对接口和模型 ID。')
        kind,url=local_api.endpoints()[name]
        raw=vault.encrypt(encode(dict(name=name,alias=alias,key=key,kind=kind,url=url,model=model)).encode()).decode()
        run('insert into profiles values(:i,:u,:v)',i=i,u=u,v=raw)
    return keys(u)
@app.get('/cases')
def cases(u=Depends(user)):return run('select id,title from cases where owner=:u',u=u)
@app.post('/cases')
def add_case(data:dict,u=Depends(user)):
    try:raw=model_tasks.pictures(base64.b64decode(data['data'],validate=True))
    except Exception:error('请提供有效图片。')
    i=uid();put(u+'/cases/'+i,raw)
    run('insert into cases values(:i,:u,:t)',i=i,u=u,t=str(data['title'])[:120]);return dict(id=i)
@app.get('/cases/{i}')
@app.delete('/cases/{i}')
def case(i:str,request:Request,u=Depends(user)):
    get('select id from cases where id=:i and owner=:u',i=i,u=u)
    if request.method=='GET':return Response(read(u+'/cases/'+i),media_type='image/png')
    remove(u+'/cases/'+i);run('delete from cases where id=:i and owner=:u',i=i,u=u);return {}

def validate(p,u):
    try:
        if not re.fullmatch('[a-f0-9]{32}',p['thread']) or p['group'] not in model_tasks.METHODS:error('对话编号无效。')
        if p['consent']!='run-selected-material' or not 0<len(p['text'])<=400000:error('请先确认制作要求。')
        if p['task']=='chat':
            if p['mode'] not in ('script','chat') or p.get('requireImage'):error('讨论模式只回答问题，请关闭图片生成。')
        elif p['mode'] not in ('image','iterate','rebuild','script','papers','quality','assets'):error('任务类型无效。')
        if p.get('lane','') not in ('','contest','research','design'):error('用途无效。')
        if p['mode'] not in ('quality','rebuild') and p['task']!='chat' and p.get('requireImage') is not True:error('设计需要图片生成模型。')
        if p['task'] not in (*model_tasks.METHODS,'chat'):error('功能无效。')
        if p['mode']=='rebuild' and p.get('confirmed') is not True:error('请先确认设计图。')
        if p['mode']!='quality':
            if profile(u,p['writer'])['kind']=='image':error('请配置对话模型。')
            if p.get('requireImage') and (not p.get('artist') or profile(u,p['artist'])['kind']!='image'):error('已选择 Image，请添加图片 API。')
        if len(p['files'])>50 or len(p.get('references',[]))>4:error('附件过多。')
        for f in p['files']:
            if not re.fullmatch(r'[^/\\\x00-\x1f]{1,200}\.(png|jpe?g|webp|pdf|docx|pptx|xlsx|md|txt|csv)',f['name'],re.I):error('文件格式不支持。')
        if sum(len(base64.b64decode(f['data'],validate=True)) for f in p['files'])>125829120:error('材料超过 120 MB。')
        if not p.get('shareReference') or p.get('skipReference'):p.pop('references',None)
        if not isinstance(p.get('request'),str) or len(p['request'])>6000 or not isinstance(p['viewType'],str) or not isinstance(p.get('targets'),list):error('请求参数无效。')
    except (KeyError,TypeError,ValueError):error('提交信息不完整，请检查模型、文件和要求。')

@app.post('/job')
def submit(p:dict,u=Depends(user)):
    validate(p,u)
    t=p['thread'];i=uid()
    run('insert into threads values(:t,:u,:g,:a) on conflict(id) do nothing',t=t,u=u,g=p['group'],a=p['request'][:56])
    get('select id from threads where id=:t and owner=:u and category=:g',t=t,u=u,g=p['group'])
    meta={k:p[k] for k in ('request','viewType','targets')}
    meta['sources']=[{'index':n,'name':f['name']} for n,f in enumerate(p['files'])]
    put(u+'/'+i+'/input',encode(p).encode())
    run("insert into jobs values(:i,:u,:t,:n,:n,'queued','已排队',:m,'{}')",i=i,u=u,t=t,n=int(time.time()*1000),m=encode(meta))
    if queue:
        try:queue.rpush('ppt:jobs',i)
        except Exception:pass # Worker also recovers pending rows directly.
    return {'id':i}

def process(i):
    rows=run("update jobs set state='running',updated=:n,status='读取原件' where id=:i and state='queued' returning owner",i=i,n=now()*1000)
    if not rows:return
    u=rows[0]['owner'];prefix=u+'/'+i+'/'
    def progress(s):
        if not run("update jobs set status=:s,updated=:t where id=:i and state='running'",s=s,i=i,t=now()*1000):raise RuntimeError()
    result={'files':[]}
    redesign=False
    with tempfile.TemporaryDirectory() as tmp:
        out=Path(tmp)/'output';out.mkdir()
        try:
            p=json.loads(read(prefix+'input'))
            redesign=p['mode'] not in ('rebuild','quality') and needs_redesign(p['task'],p['request'])
            writer=profile(u,p['writer']) if p['mode']!='quality' else None
            artist=profile(u,p['artist']) if p.get('requireImage') else None
            result.update(model_tasks.produce(p,out,writer,artist,progress))
            if redesign and not result.get('secondPassReady'):
                raise model_tasks.TaskError('第二轮尚未完成，未交付试稿。')
            status='已返回，请核对结果';state='done'
        except Exception as e:
            result={'files':[],'error':model_tasks.explain(e)};state='failed';status='未完成，请查看原因'
            if redesign:status='重新设计未完成，未交付试稿'
        # Generation order differs from playback order for a full deck.
        def playback(f):
            match=re.fullmatch(r'page-(\d{2,4})\.png',f.name)
            return (int(match[1]) if match else 0,f.name)
        deliver=() if redesign and state!='done' else sorted(out.iterdir(),key=playback)
        for f in deliver:
            if redesign and not re.fullmatch(r'page-\d{2,4}\.png',f.name):continue
            if not f.is_file() or f.is_symlink() or f.suffix not in ('.txt','.png','.md','.pptx'):continue
            if f.suffix=='.pptx' and (state!='done' or not result.get('proof') and not (p['mode']=='quality' and f.name.endswith('检查副本.pptx'))):continue
            put(prefix+f.name,f.read_bytes());result['files'].append(f.name)
    run("update jobs set state=:s,status=:v,result=:r,updated=:n where id=:i and state='running'",s=state,v=status,r=encode(result),i=i,n=now()*1000)

@app.get('/progress/{i}')
def progress(i:str,u=Depends(user)):
    row=get('select * from jobs where id=:i and owner=:u',i=i,u=u)
    return {'status':row['status'],'running':row['state'] in ('queued','running'),'files':[],**json.loads(row['result'])}
@app.get('/result/{i}/{name}')
def result(i:str,name:str,u=Depends(user)):
    if name not in progress(i,u)['files']:raise HTTPException(404)
    return Response(read(u+'/'+i+'/'+name),media_type='image/png' if name.endswith('.png') else 'application/octet-stream')
@app.get('/threads')
def threads(u=Depends(user)):
    rows=run('select t.id,t.category,t.title,j.status from threads t join jobs j on t.id=j.thread where t.owner=:u and j.owner=:u order by j.created desc',u=u)
    unique={}
    for r in rows:unique.setdefault(r['id'],r)
    return list(unique.values())
def history(t,u):
    get('select id from threads where id=:t and owner=:u',t=t,u=u)
    return run('select * from jobs where thread=:t and owner=:u order by created',t=t,u=u)
@app.get('/threads/{t}')
def archived(t:str,u=Depends(user)):
    row=get('select category from threads where id=:t and owner=:u',t=t,u=u)
    jobs=[dict(id=j['id'],**json.loads(j['meta'])) for j in history(t,u)]
    for j in jobs:j['sources']=[f for f in j['sources'] if not re.fullmatch(r'page-\d+\.png|公开场景-\d+-[0-9a-f]{8}\.jpg',f['name'])]
    return dict(id=t,group=row['category'],jobs=jobs,sources=next((j['sources'] for j in reversed(jobs) if j['sources']),[]))
@app.get('/sources/{t}/{index}')
def source(t:str,index:int,u=Depends(user)):
    j=next((j for j in reversed(archived(t,u)['jobs']) if j['sources']),None)
    if not j or not any(s['index']==index for s in j['sources']):raise HTTPException(404)
    p=json.loads(read(u+'/'+j['id']+'/input'))
    return Response(base64.b64decode(p['files'][index]['data']),media_type='application/octet-stream')
@app.delete('/threads/{t}')
def delete_thread(t:str,u=Depends(user)):
    jobs=history(t,u)
    if any(j['state'] in ('queued','running') for j in jobs):raise HTTPException(409,'正在制作，结束后可删除。')
    for j in jobs:
        for name in ['input',*json.loads(j['result']).get('files',[])]:remove(u+'/'+j['id']+'/'+name)
    with db.begin() as c:
        c.execute(text('delete from jobs where thread=:t and owner=:u'),dict(t=t,u=u))
        c.execute(text('delete from threads where id=:t and owner=:u'),dict(t=t,u=u))
    return {}

def worker():
    while True:
        try:
            row=queue.blpop('ppt:jobs',timeout=2) if queue else None
            run("""update jobs set state='failed', status='执行中断，请核对后重试' where state='running' and updated<:n""",n=(now()-1200)*1000)
            if row:process(row[1]);continue
            rows=run("select id from jobs where state='queued' order by created limit 1")
            if rows:process(rows[0]['id'])
            elif not queue:time.sleep(1)
        except Exception:
            print('Worker unavailable. Check database, queue and file storage.',flush=True);time.sleep(3)
if __name__=='__main__':
    init()
    if 'worker' in sys.argv:worker()
