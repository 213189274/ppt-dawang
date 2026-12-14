"""PPT大王 | 本地文件、表格和 SQLite 只读接入。无网络，无数据库服务依赖。"""
import argparse,csv,hashlib,json,os,posixpath,re,sqlite3,sys,zipfile
from contextlib import closing
from pathlib import Path
from xml.etree import ElementTree as ET
from urllib.parse import unquote
from material_types import classify

HOME=Path(os.getenv('PPT_DAWANG_HOME',Path.home()/'.ppt-dawang'))
EXTS={'.pptx','.pptm','.ppsx','.potx','.docx','.xlsx','.pdf','.txt','.md','.csv','.tsv','.json','.jsonl','.html','.htm','.png','.jpg','.jpeg','.webp','.gif'}
def local(path):
    if str(path).startswith(('//','\\\\')):raise ValueError('仅本地路径')
    return Path(path).expanduser().resolve(strict=True)
def quoted(s):return '"'+s.replace('"','""')+'"'
def db(p):
    c=sqlite3.connect(p.as_uri()+'?mode=ro',uri=True,timeout=3)
    c.execute('PRAGMA query_only=ON')
    c.execute('PRAGMA trusted_schema=OFF')
    return c
def tables(c):
    return {t:[r[1] for r in c.execute('pragma table_info('+quoted(t)+')')] for (t,) in c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' AND upper(sql) NOT LIKE 'CREATE VIRTUAL TABLE%'")}
def records(rows):
    for i,r in enumerate(rows,1):
        if not isinstance(r,dict):r={'内容':r}
        get=lambda keys:next((str(r[k]) for k in keys if k in r and r[k] is not None),'')
        yield (get(['页序','页码','page']) or str(i),get(['标题','案例','title','name','主题']), ' '.join(str(k)+' '+str(v) for k,v in r.items() if v is not None and not isinstance(v,bytes)),get(['版式','布局与证据','layout']),get(['材料类型','material','type']),get(['场景','使用场景','scene']))
def ppt(p):
    with zipfile.ZipFile(p) as z:
        pr=ET.fromstring(z.read('ppt/presentation.xml'))
        rel={r.get('Id'):r.get('Target') for r in ET.fromstring(z.read('ppt/_rels/presentation.xml.rels')) if r.get('TargetMode')!='External'}
        size=pr.find('{*}sldSz')
        W,H=(int(size.get(k)) for k in ['cx','cy']) if size is not None else (0,0)
        for n,r in enumerate(pr.findall('{*}sldIdLst/{*}sldId'),1):
            rid=next(v for k,v in r.attrib.items() if k.endswith('}id'))
            name=posixpath.normpath(posixpath.join('ppt',unquote(rel[rid]))).lstrip('/')
            slide=ET.fromstring(z.read(name));parts=[];layout=[]
            for shape in slide.iter():
                role=shape.tag.split('}')[-1]
                if role not in ['sp','pic','graphicFrame','cxnSp']:continue
                t=' '.join(e.text or '' for e in shape.findall('.//{*}t')).strip()
                if t:parts.append(t)
                box=shape.find('.//{*}xfrm/{*}off');ext=shape.find('.//{*}xfrm/{*}ext')
                label='图' if role=='pic' else '表格' if shape.find('.//{*}tbl') is not None else '图表' if role=='graphicFrame' else '文字' if t else '形状'
                if box is not None and ext is not None and W and H:
                    x=(int(box.get('x','0'))+int(ext.get('cx','0'))/2)/W
                    y=(int(box.get('y','0'))+int(ext.get('cy','0'))/2)/H
                    label=('上' if y<.33 else '下' if y>.67 else '中')+('左' if x<.36 else '右' if x>.64 else '中')+label
                layout.append(label)
            from collections import Counter
            yield str(n),parts[0][:100] if parts else '', ' '.join(parts),'、'.join(f'{k}×{v}' for k,v in Counter(layout).items()),'PPT展示与制作',''
def extract(p,cfg):
    ext=p.suffix.lower()
    if cfg['table']:
        with closing(db(p)) as c:
            fields=cfg['fields'];table=cfg['table'];available=tables(c)
            if table not in available or not fields or not set(fields)<=set(available[table]):raise ValueError('请先用 schema 核对表和列')
            sql='SELECT '+','.join(map(quoted,fields))+' FROM '+quoted(table)
            yield from records(dict(zip(fields,row)) for row in c.execute(sql))
    elif ext in ('.pptx','.pptm','.ppsx','.potx'):yield from ppt(p)
    elif ext=='.pdf':
        from pypdf import PdfReader
        for i,page in enumerate(PdfReader(p).pages,1):yield str(i),'',page.extract_text() or '','PDF 页面待渲染','',''
    elif ext=='.docx':
        with zipfile.ZipFile(p) as z:
            doc=ET.fromstring(z.read('word/document.xml'))
            for i,para in enumerate(doc.findall('.//{*}p'),1):
                t=''.join(e.text or '' for e in para.findall('.//{*}t'))
                if t:yield '段'+str(i),'',t,'文档段落','',''
    elif ext=='.xlsx':
        import openpyxl
        book=openpyxl.load_workbook(p,read_only=True,data_only=True,keep_links=False)
        try:
            for sh in book:
                rows=iter(sh.values);header=list(map(str,next(rows,[])))
                for j,r in enumerate(records(dict(zip(header,row)) for row in rows),2):
                    yield (sh.title+'!'+str(j),*r[1:])
        finally:book.close()
    elif ext in ('.csv','.tsv'):
        with p.open(encoding='utf-8-sig',newline='') as f:yield from records(csv.DictReader(f,delimiter=',' if ext=='.csv' else '\t'))
    elif ext in ('.json','.jsonl'):
        a=p.read_text('utf-8-sig')
        obj=json.loads(a) if ext=='.json' else [json.loads(l) for l in a.splitlines() if l.strip()]
        if isinstance(obj,dict):obj=obj.get('cases',[obj])
        if not isinstance(obj,list):raise ValueError('JSON 需为数组或带 cases 数组的对象')
        yield from records(obj)
    elif ext in ('.png','.jpg','.jpeg','.webp','.gif'):
        from PIL import Image
        with Image.open(p) as im:yield '1','',p.stem,f'{im.width}×{im.height} 原图待审','图像案例',''
    elif ext in ('.txt','.md','.html','.htm'):
        t=p.read_text('utf-8-sig',errors='replace')
        if ext in ('.html','.htm'):
            from import_local_materials import Article
            parser=Article();parser.feed(t);t='\n'.join(parser.text)
        yield '1','',t,'正文','',''
    else:raise ValueError('数据库需指定 --table 和 --fields，或选用支持的文件格式')
def open_index(home):
    home.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(home/'cases.sqlite3',timeout=15)
    c.executescript("""CREATE TABLE IF NOT EXISTS sources(name TEXT PRIMARY KEY,config TEXT);
    CREATE TABLE IF NOT EXISTS items(source TEXT,path TEXT,pos TEXT,title TEXT,body TEXT,layout TEXT,material TEXT,scene TEXT,stamp TEXT);
    CREATE INDEX IF NOT EXISTS by_src ON items(source,path);""")
    return c
def sync(c,name,cfg):
    root=local(cfg['path']);home=Path(c.execute('PRAGMA database_list').fetchone()[2]).parent
    if root==home or root.is_relative_to(home):raise ValueError('不能将索引自身作为来源')
    if cfg['table'] and not root.is_file():raise ValueError('请选择具体的 SQLite 文件')
    files=[root] if root.is_file() else (p for p in root.rglob('*') if p.suffix.lower() in EXTS and p.is_file() and not p.name.startswith('~$') and not p.is_symlink() and p.resolve().is_relative_to(root) and not p.resolve().is_relative_to(home) and not any(k.startswith('.') for k in p.relative_to(root).parts))
    prior=dict(c.execute('SELECT path,max(stamp) FROM items WHERE source=? GROUP BY path',(name,)))
    errors=[];seen=set();changed=0
    for p in files:
        path=str(p);seen.add(path)
        try:
            st=p.stat();stamp=f'{st.st_mtime_ns}/{st.st_size}/{json.dumps(cfg,sort_keys=True)}'
            if not cfg['table'] and prior.get(path)==stamp:continue
            batch=[]
            for pos,title,t,lay,mat,scene in extract(p,cfg):
                title=p.stem+(' · '+title if title else '')
                a,b=classify(title,t)
                batch.append((name,path,pos,title,t,lay,cfg['material'] or mat or ' / '.join(a),cfg['scene'] or scene or ' / '.join(b),stamp))
            if not batch:raise ValueError('无可索引内容')
            if p.stat().st_mtime_ns!=st.st_mtime_ns:raise ValueError('读取过程中文件有变化，请重试')
            c.execute('DELETE FROM items WHERE source=? AND path=?',(name,path))
            c.executemany('INSERT INTO items VALUES (?,?,?,?,?,?,?,?,?)',batch);changed+=1
        except Exception as e:
            errors.append([path,str(e)])
            if root.is_file():raise
            c.execute('DELETE FROM items WHERE source=? AND path=?',(name,path))
    if not seen:raise ValueError('没有发现支持的资料，保留已有索引')
    for obsolete in prior.keys()-seen:c.execute('DELETE FROM items WHERE source=? AND path=?',(name,obsolete))
    c.execute('INSERT OR REPLACE INTO sources VALUES (?,?)',(name,json.dumps(cfg,ensure_ascii=False)))
    return dict(name=name,files=len(seen),updated=changed,rows=c.execute('SELECT count(*) FROM items WHERE source=?',(name,)).fetchone()[0],errors=errors)
def lookup(home,query,limit,material='',scene='',source=''):
    path=home/'cases.sqlite3'
    if not path.is_file():return []
    tokens=list(dict.fromkeys(re.findall(r'[^\s，,、/]+',query.lower())))[:12]
    terms=['instr(lower(material),lower(?))>0','instr(lower(scene),lower(?))>0']
    args=[material,scene]
    if source:terms+=['source=?'];args.append(source)
    for t in tokens:terms.append("instr(lower(title||' '||body||' '||layout||' '||material||' '||scene),?)>0");args.append(t)
    rank='+'.join(['(instr(lower(title),?)>0)*4+(instr(lower(body),?)>0)*2' for _ in tokens]) or '0+0'
    sql='SELECT source,path,pos,title,substr(body,1,360),layout,material,scene,'+rank+' AS relevance FROM items WHERE '+' AND '.join(terms)+' ORDER BY relevance DESC, rowid LIMIT ?'
    with closing(db(path)) as c:
        return [dict(source=a,path=b,page=n,case=t,content=body,layout=l,material=m,scene=s,score=r,status='本地结构索引，使用前打开原件') for a,b,n,t,body,l,m,s,r in c.execute(sql,[x for t in tokens for x in (t,t)]+args+[limit]) if Path(b).is_file()]
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--home',type=Path,default=HOME)
    sub=p.add_subparsers(dest='op',required=True)
    add=sub.add_parser('add');add.add_argument('name');add.add_argument('path')
    add.add_argument('--table',default='');add.add_argument('--fields',nargs='+',default=[]);add.add_argument('--material',default='');add.add_argument('--scene',default='')
    sub.add_parser('schema').add_argument('path')
    sub.add_parser('list')
    sub.add_parser('export').add_argument('output',type=Path)
    sub.add_parser('refresh').add_argument('name',nargs='?')
    sub.add_parser('detach').add_argument('name')
    q=sub.add_parser('search');q.add_argument('query');q.add_argument('--source',default='');q.add_argument('--limit',type=int,default=8)
    a=p.parse_args()
    if a.op=='schema':
        with closing(db(local(a.path))) as src:return tables(src)
    if a.op=='search':return lookup(a.home,a.query,max(1,a.limit),source=a.source)
    with closing(open_index(a.home)) as c,c:
        conf={k:json.loads(v) for k,v in c.execute('SELECT * FROM sources')}
        if a.op=='export':
            if a.output.suffix.lower()!='.json':raise ValueError('索引请使用新的 .json 文件名')
            rows=[dict(material=m,scene=s,body=b,layout=l) for m,s,b,l in c.execute('SELECT material,scene,substr(body,1,900),layout FROM items')]
            with a.output.open('x',encoding='utf8') as out:json.dump(dict(cases=rows),out,ensure_ascii=False)
            return dict(rows=len(rows))
        if a.op=='list':return {k:dict(v,rows=c.execute('SELECT count(*) FROM items WHERE source=?',(k,)).fetchone()[0]) for k,v in conf.items()}
        if a.op=='add':
            if a.name in conf:raise ValueError('名称已使用，请 refresh 或选择不同名称')
            return sync(c,a.name,dict(path=str(local(a.path)),table=a.table,fields=a.fields,scene=a.scene,material=a.material))
        if a.name and a.name not in conf:raise ValueError('来源未注册')
        if a.op=='refresh':return [sync(c,k,v) for k,v in conf.items() if not a.name or k==a.name]
        c.execute('DELETE FROM items WHERE source=?',(a.name,));c.execute('DELETE FROM sources WHERE name=?',(a.name,))
        return dict(detached=a.name)
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8')
    try:print(json.dumps(main(),ensure_ascii=False,indent=2))
    except Exception as e:sys.exit(str(e))
