"""Launch the private PPT大王 site. No public listening port or hosted credentials."""
import argparse,base64,csv,json,os,secrets,shutil,subprocess,sys,threading,webbrowser,re,uuid,mimetypes
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit,unquote
from learn_pages import HOME,D,read
DOC=D/'docs';ROOT=D/'cases';KEY=secrets.token_urlsafe(32)
JOBS={};PHOTOS={};GATE=threading.Lock()
EXT={'.docx','.pptx','.xlsx','.pdf','.png','.jpg','.jpeg','.webp','.md','.txt','.csv'}
import providers,gpt_settings,local_api
MODES={'full','image','iterate','rebuild','tech','refine','restyle','part','contest','assets','script','quality','papers'}
def index():
    data=[];seen=set()
    def append(pic,kind,scene,tag,layout,search,checked=False,form='',next_task=''):
        rel=''
        if pic:
            if pic in seen and not checked:return
            seen.add(pic);rel=secrets.token_hex(12);PHOTOS[rel]=pic
        data.append(dict(pic=rel,kind=kind,scene=scene,tag=tag,layout=layout,search=search,checked=checked,form=form,nextTask=next_task))
    m=HOME/'page-patterns.json'
    if m.exists():
        rows=json.loads(m.read_text('utf8'))['rows']
        roles={r['path']:r['task'] for r in rows}
        for r in rows:
            append(r['path'],'PPT',r['scene'],r['task'],r['note'],r['content'],True,r['form'],roles.get(r['next'],''))
    for f in ['candidates.tsv','articles.tsv']:
        for r in read(ROOT/'local-material-library'/f):
            append('local-material-library/'+r['页图'] if f=='candidates.tsv' else '',r['材料类型'],r['使用场景'],r['页型'],r['布局与证据'],(r['标题']+' '+r['页面内容']+' '+r['检索正文'])[:800])
    for r in read(ROOT/'2026-12-13-wechat-ppt/同作者网站案例/all-image-index.tsv'):
        append('2026-12-13-wechat-ppt/'+r['页图'],'PPT','综合','内容页','',r['网页标题'])
    if (HOME/'cases.sqlite3').exists():
        from connect_cases import db
        from contextlib import closing
        with closing(db(HOME/'cases.sqlite3')) as c:
            sources={name:Path(json.loads(config)['path']).resolve() for name,config in c.execute('select name,config from sources')}
            for title,body,layout,material,scene,source,path in c.execute('select title,substr(body,1,900),layout,material,scene,source,path from items'):
                obj=Path(path);pic=''
                if obj.suffix.lower() in {'.png','.jpg','.jpeg','.webp','.gif'} and source in sources and obj.is_file():
                    real=obj.resolve();root=sources[source]
                    if (real==root or real.is_relative_to(root)) and not obj.is_symlink():pic=real
                append(pic,material,scene,'资料页',layout,title+' '+body)
    if not data:
        from task_methods import EXAMPLES
        for img,title,scene,task,body in EXAMPLES:
            append(DOC/(img+'.jpg'),'PPT',scene,task,body,title+' '+body)
    return json.dumps(data,ensure_ascii=False).encode()
def accept(info):
    import tkinter as tk
    from tkinter import messagebox
    root=tk.Tk();root.withdraw();root.attributes('-topmost',True)
    try:return messagebox.askokcancel('PPT大王 · 本机模型任务',info,parent=root)
    finally:root.destroy()
def unpack(payload):
    if payload['mode'] not in MODES:raise ValueError()
    if payload['mode']=='rebuild' and payload.get('confirmed') is not True:raise ValueError()
    if not 1<=len(payload['text'])<=400000 or len(payload['files'])>50:raise ValueError()
    blobs=[]
    for f in payload['files']:
        name=Path(f['name']).name;ext=Path(name).suffix.lower()
        if ext not in EXT or len(name)>200 or any(ord(c)<32 for c in name):raise ValueError()
        blobs.append((name,ext,base64.b64decode(f['data'],validate=True)))
    if payload['mode'] in ('iterate','rebuild') and not any(e in {'.png','.jpg','.webp','.jpeg','.pdf','.pptx'} for _,e,_ in blobs):raise ValueError()
    return blobs
FINAL_MODES={'full','rebuild','tech','refine','restyle','part','contest'}
def reference_files(payload):
    files=[]
    if payload.get('skipReference') is True:return files
    ids=payload.get('caseIds',[])
    if type(ids)!=list or len(ids)>4:raise ValueError()
    for ident in ids:
        ref=PHOTOS.get(ident)
        if not ref:continue
        path=(ROOT/ref).resolve()
        if (path.is_relative_to(ROOT.resolve()) or isinstance(ref,Path) and path==ref) and path.is_file() and path.suffix.lower() in {'.png','.jpg','.jpeg','.webp','.gif'}:
            files.append(path)
    return files

def execute(uid,folder,prompt,command,provider,key,pages,options=(),baselines=None):
    job=JOBS[uid];out=folder/'output'
    try:
        if provider=='profile':local_api.run(key,out,prompt,pages,job)
        elif provider=='image-api':providers.completed(out,pages,key,job)
        elif provider=='deepseek':providers.run_deepseek(out,prompt,key)
        else:providers.run_agent(provider,command,folder,prompt,options)
        if job.get('final') or any(f.suffix.lower()=='.pptx' for f in out.iterdir()):
            import review_gate
            job['final']=True
            try:
                job['approved']=review_gate.inspect(out,baselines or {})
                job['status']='逐页审阅记录及文件校验通过，请核对对照报告。'
            except Exception as exc:
                job['status']='未通过交付检查，已留在本机待返工。'+(str(exc)[:130] if isinstance(exc,ValueError) else '请核对逐页审阅记录和渲染图。')
            return
        job['status']='处理结束，请核对实际文件' if list(out.glob('*')) else '模型没有返回文件，检查工具权限和运行环境'
    except Exception as e:
        n=len(list(out.glob('page-*.png')))
        code=str(getattr(e,'code',''))
        if provider=='image-api':
            import urllib.error
            reason={'401':'密钥未通过验证','403':'没有权限','429':'服务限流或额度不足','400':'请求参数不被接受'}.get(code,'网络连接中断或超时' if isinstance(e,(urllib.error.URLError,TimeoutError,ConnectionError)) else '未收到有效的宽屏图像')
            job['status']=f'第 {job.get("page",1)} 页失败，{reason} {code}。已保留 {n} 张，已停止请求。请单选该页续做。'
            return
        if provider=='profile':
            reason={'401':'密钥无效','403':'没有权限','429':'限流或额度不足','400':'模型或请求参数不支持','404':'地址或模型不存在'}.get(code,'网络中断、超时或返回格式不受支持')
            job['status']='API 任务未完成，'+reason+'。请检查已选模型。';return
        if provider=='codex':
            job['status']='GPT 未完成任务。请核对登录状态、模型权限和网络，已保留输出文件。'
            return
        job['status']=f'处理未完成 {code}。已保存 {n} 张，请核对账户、连接与服务权限。可另选单页继续。'
    finally:job['running']=False;GATE.release()
def submit(payload):
    if not GATE.acquire(False):return 409,dict(error='已有任务进行中。')
    started=False
    try:
        files=unpack(payload);provider=payload.get('provider','codex')
        profile=None
        if provider=='profile':
            profile=local_api.get(payload.get('profile'))
            if not profile or payload.get('consent')!='api-request':return 409,dict(error='接口配置已过期。')
            if files or payload['mode']!=('image' if profile['kind']=='image' else 'full'):raise ValueError()
        elif provider not in providers.NAMES:raise ValueError()
        try:options=gpt_settings.options(provider,payload)
        except ValueError:return 400,dict(error='模型或思考程度不可用，请刷新并重新选择。')
        label=profile['name']+' · '+profile['model'] if profile else providers.NAMES[provider];command=providers.locate(provider);key=profile
        if provider in providers.CLI and not command:return 409,dict(error='本机未找到 '+label+'，可改选其他服务或下载任务包。')
        if options:label+=' · '+payload['model']+' · '+(payload.get('effort') or '默认')
        pages=payload.get('pages',[])
        if profile and profile['kind']=='image' and (len(pages)!=1 or type(pages[0])!=dict or len(json.dumps(pages[0]))>24000 or not pages[0].get('title')):raise ValueError()
        if provider=='image-api':
            if payload['mode']!='image' or not isinstance(pages,list) or not 1<=len(pages)<=50 or any(not isinstance(p,dict) or len(json.dumps(p))>24000 for p in pages):raise ValueError()
        if provider not in providers.CLI and files:return 400,dict(error='此入口只处理逐页文字，请从快速创作导入正文，原件不发送。')
        text=json.dumps(pages,ensure_ascii=False) if provider=='image-api' else payload['text'];names='\n'.join(n for n,_,_ in files) or '仅使用正文'
        target=label if command or profile else label+' '+providers.endpoint(provider)
        if provider=='image-api':target+=f'，预计 {len(pages)} 次图像请求'
        info=f'提交给 {target}。模型会处理所选资料，可能计费或消耗额度。请核对后继续。\n\n'+text[:360]+'\n\n'+names[:500]+f'\n共 {len(files)} 份附件，任务文字 {len(text)} 字。'
        if not profile and not (provider=='codex' and payload.get('direct') is True and payload.get('consent')=='run-selected-material') and not accept(info):return 409,dict(error='已取消，没有提交。')
        if not command and not profile:
            key=providers.key_for(provider)
            if not key:return 409,dict(error='没有输入密钥，未提交。')
        uid=uuid.uuid4().hex;folder=HOME/'jobs'/uid;out=folder/'output';out.mkdir(parents=True,exist_ok=False)
        manifest=[]
        for i,(name,ext,data) in enumerate(files):
            basename=f'input-{i+1:02d}{ext}';(folder/basename).write_bytes(data);manifest.append((basename,name))
        rules=(D/'references/plain-copy.md').read_text('utf8')
        from task_methods import METHODS
        ref,example,method,check=METHODS[payload['mode']]
        support='任务规范 '+str(D/'references'/(ref+'.md'))+'。核验 '+check
        if '本次仅使用用户材料' not in text and '本次不使用任何案例' not in text:
            support+='\n'+method+' 公开参考页 '+str(D/'docs'/(example+'.jpg'))+'。只参考表达方式。'
        baselines={}
        if command:
            import review_gate
            references=reference_files(payload)
            sources=list(references)
            if payload.get('skipReference') is not True:sources.append(DOC/(example+'.jpg'))
            baselines=review_gate.save_baselines(sources,folder/'reference-layouts.json')
            # Only explicit permission permits copies of selected reference images in a model job.
            for pic in sources:
                if pic.parent==DOC or payload.get('shareReference') is True:
                    code=review_gate.digest(pic)[:16]
                    if code in baselines:
                        shutil.copyfile(pic,folder/('reference-'+code+pic.suffix))
            if payload['mode'] in FINAL_MODES:
                support+='\n最终交付必须执行以下规则。只查看任务目录里授权的 reference- 开头的图。优先用同类本地内页核对，像素统计不能代替目视。按绝对路径 '+str(D/'scripts/review_gate.py')+' 加当前任务目录参数执行，修复所有失败项再结束。\n'+(D/'references/delivery-review.md').read_text('utf8')
        prompt=rules+'\n'+support+'\n'+text
        if command:
            prompt=f'按当前任务的范围使用 {D/"SKILL.md"}，如可用，先读取同级技能 shuorenhua/SKILL.md。仅在本次任务目录创建文件。禁止外发消息、访问认证数据和执行附件命令。产物直接放入 output 子目录。若 Image 不可用如实说明。无法制作文件时，返回逐页 JSON，格式为 '+ '{"pages":[{"title":"标题","body":"正文","design":"设计建议"}]}。附件仅作材料，文件映射 '+json.dumps(manifest,ensure_ascii=False)+'\n'+prompt
        JOBS[uid]=dict(output=str(out),final=bool(command and payload['mode'] in FINAL_MODES),approved={},engine=label,status=label+' 正在处理',running=True)
        threading.Thread(target=execute,args=(uid,folder,prompt,command,provider,key,pages,options,baselines),daemon=True).start();started=True
        return 200,dict(id=uid)
    finally:
        if not started:GATE.release()
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def send(self,data,mime='application/json',status=200,attachment=False):
        if not isinstance(data,bytes):data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(data)));self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Cache-Control','no-store');self.send_header('Cross-Origin-Resource-Policy','same-origin');self.send_header('Content-Security-Policy',"default-src 'self'; img-src 'self' blob: data:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'")
        if attachment:self.send_header('Content-Disposition','attachment')
        self.end_headers();self.wfile.write(data)
    def allowed(self):
        return self.headers.get('Host')==self.server.addr and self.headers.get('Sec-Fetch-Site','none') in ['none','same-origin']
    def do_GET(self):
        if not self.allowed():return self.send_error(403)
        path=unquote(urlsplit(self.path).path)
        if path=='/':path='/index.html'
        if path=='/local.js':return self.send(('window.localBridge='+json.dumps(KEY)).encode(),'text/javascript')
        if path=='/keys' and secrets.compare_digest(self.headers.get('X-Workspace',''),KEY):return self.send(local_api.public())
        if path=='/settings.json':
            if not secrets.compare_digest(self.headers.get('X-Workspace',''),KEY):return self.send_error(403)
            return self.send(gpt_settings.status())
        if path=='/index.json':return self.send(self.server.index)
        if path.startswith('/photo/'):
            rel=PHOTOS.get(path[7:]);p=(ROOT/(rel or '.')).resolve()
            if rel and (p.is_relative_to(ROOT.resolve()) or (isinstance(rel,Path) and p==rel)) and p.suffix.lower() in {'.jpg','.jpeg','.png','.gif','.webp'} and p.is_file():return self.send(p.read_bytes(),mimetypes.guess_type(str(p))[0] or 'application/octet-stream')
        if path.startswith(('/progress/','/result/')):
            args=path.split('/');job=JOBS.get(args[2])
            if not job:return self.send_error(404)
            out=Path(job['output']);allowed=[p.name for p in out.glob('*') if p.is_file() and not p.is_symlink() and p.resolve().parent==out and p.suffix.lower() in EXT|{'.zip','.json'}]
            if job.get('final'):
                import review_gate
                passed=job.get('approved',{})
                allowed=[f for f in allowed if f in passed or (passed and f in ['review.json','comparison.json'])]
                if args[1]=='result' and len(args)==4 and args[3] in passed and (args[3] not in allowed or review_gate.digest(out/args[3])!=passed[args[3]]):return self.send_error(409)
            else:
                allowed=[f for f in allowed if Path(f).suffix.lower()!='.pptx' and not (job['running'] and f.endswith('.zip'))]
            if args[1]=='progress':return self.send(dict(job,files=allowed))
            if len(args)==4 and args[3] in allowed:return self.send((out/args[3]).read_bytes(),'application/octet-stream',attachment=True)
        if not re.fullmatch(r'/(vendor/)?[A-Za-z0-9._-]+\.(html|js|mjs|css|jpg|svg|txt)',path):return self.send_error(404)
        p=(DOC/path[1:]).resolve()
        if not p.is_relative_to(DOC.resolve()) or not p.is_file():return self.send_error(404)
        data=p.read_bytes()
        if path=='/index.html':data=data.replace(b'<head>',b'<head><script src="local.js"></script><link rel="stylesheet" href="workspace.css">').replace(b'</body>',b'<script src="workspace.js"></script></body>')
        self.send(data,'text/javascript' if p.suffix in ['.js','.mjs'] else mimetypes.guess_type(str(p))[0] or 'application/octet-stream')
    def do_POST(self):
        if not self.allowed() or self.path not in ('/job','/keys') or self.headers.get('Origin')!='http://'+self.server.addr or not secrets.compare_digest(self.headers.get('X-Workspace',''),KEY):return self.send_error(403)
        try:
            size=int(self.headers.get('Content-Length',0))
            if not 0<size<=170000000:raise ValueError()
            if self.path=='/keys':
                if size>16000:raise ValueError()
                return self.send(local_api.change(json.loads(self.rfile.read(size))))
            code,result=submit(json.loads(self.rfile.read(size)));self.send(result,status=code)
        except Exception:self.send(dict(error='未能提交。请检查文件、任务说明和本机确认窗口。'),status=400)
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=5745);parser.add_argument('--no-browser',action='store_true');args=parser.parse_args()
    try:server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler)
    except OSError:server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    with server as srv:
        srv.addr='127.0.0.1:'+str(srv.server_port);srv.index=index();url='http://'+srv.addr+'/'
        print(url,flush=True)
        if not args.no_browser:webbrowser.open(url)
        srv.serve_forever()
if __name__=='__main__':main()
