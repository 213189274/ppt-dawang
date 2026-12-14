"""从逐页笔记建立本机版式样本、邻页关系及页型分布。不会联网。"""
from pathlib import Path
from collections import Counter,defaultdict
import argparse,csv,hashlib,json,math,re,sys,os
D=Path(__file__).resolve().parents[1]
HOME=Path(os.getenv('PPT_DAWANG_HOME',Path.home()/'.ppt-dawang'))
def read(f):
    if f.is_file():
        with f.open(encoding='utf-8-sig',newline='') as a:yield from csv.DictReader(a,dialect='excel-tab')
layouts=[
 ('proof','证明|证书|专利|获奖|报刊|论文截图|证据墙|批件|合同|检测报告'),
 ('time','时间轴|年份|里程碑|年表|阶段|年度|时间线'),
 ('process','流程|步骤|链条|路径|工序|机制图|路线图|箭头|递进|因果'),
 ('compare','前后|对照|对比|差异|两侧|两列|左右|双栏'),
 ('matrix','多栏|两行|并列|三栏|四栏|三列|矩阵|表格|等宽|多列|分栏'),
 ('hero','主图|场景|实物|人物|现场|照片|主视觉|实拍|产品图'),
 ('numbers','指标|数值|数字|折线|柱状|条形|趋势|数据')]
def style(s):return next((k for k,r in layouts if re.search(r,s)),'other')
def tokens(s):
    return set(t for word in re.findall(r'[a-z0-9]+|[\u4e00-\u9fff]+',s.lower()) for t in ([word] if word.isascii() or len(word)<2 else [word[i:i+2] for i in range(len(word)-1)]))
def train(root):
    old=root/'2026-12-13-wechat-ppt';local=root/'local-material-library'
    site={r['案例ID']:r['使用场景'] for r in read(old/'同作者网站案例/catalog.tsv')}
    decks=defaultdict(list);seen=set()
    sources=[(old,'page-type-index.tsv'),(old,'同作者网站案例/page-index.tsv'),(local,'page-index.tsv'),(root,'reviews.tsv')]
    for base,index in sources:
        for r in read(base/index):
            rel=r.get('页图','');p=(base/rel).resolve()
            if not rel or not p.is_relative_to(root.resolve()) or not p.is_file():continue
            topic=r.get('案例') or r.get('案例ID') or r.get('图内主题','')
            task=r.get('页型','');text=r.get('页面内容','');note=r.get('布局与证据','')
            if not note or not topic or not text or re.match('广告|宣传页|推广引流|装饰|头像|界面图标|重复拼图|拼图总览|二维码',text):continue
            dig=hashlib.sha256(p.read_bytes()).hexdigest()
            key=(dig,text,note)
            if key in seen:continue
            seen.add(key)
            scene=r.get('使用场景') or site.get(topic,'综合')
            uid=hashlib.sha256((index+topic).encode()).hexdigest()[:12]
            decks[uid].append(dict(deck=uid,scene=scene,task=task,content=text,note=note,form=style(note),page=r.get('页序') or r.get('可见页序',''),path=p.relative_to(root.resolve()).as_posix(),digest=dig))
    rows=[];df=Counter();counts=defaultdict(Counter);nxt=defaultdict(Counter)
    for group in decks.values():
        for j,row in enumerate(group):
            row['prev']=group[j-1]['path'] if j else ''
            row['next']=group[j+1]['path'] if j+1<len(group) else ''
            for task in row['task'].split(' / '):
                counts[task][row['form']]+=1
                if row['next']:nxt[task][group[j+1]['task']]+=1
            df.update(tokens(' '.join(row[k] for k in ('scene','task','content','note'))));rows.append(row)
    if not rows:raise ValueError('未发现带原图与版式笔记的记录，原有模型保持不变。')
    return dict(decks=len(decks),pages=len(rows),forms=counts,following=nxt,idf={k:round(math.log((len(rows)+1)/(1+v))+1,3) for k,v in sorted(df.items())},rows=rows)
def retrieve(model,query,scene='',task='',limit=5):
    hits=[];q=tokens(query);idf=model['idf']
    for row in model['rows']:
        if '封面' in row['task'] and '封面' not in task+query:continue
        if scene and scene not in row['scene']:continue
        if task and task not in row['task']:continue
        score=sum(m*sum(idf.get(k,1) for k in tokens(row[f])&q) for f,m in [('content',3),('task',4),('scene',2),('note',1)])
        if score or (task and not q):hits.append((score,row))
    results=[];seen=set()
    for score,r in sorted(hits,key=lambda h:-h[0]):
        if r['deck'] in seen:continue
        seen.add(r['deck']);results.append(dict(r,score=round(score,2)))
        if len(results)>=limit:break
    return results
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('op',choices=['train','find','stats'])
    p.add_argument('--root',type=Path,default=D/'cases');p.add_argument('--model',type=Path,default=HOME/'page-patterns.json')
    p.add_argument('--query',default='');p.add_argument('--scene',default='');p.add_argument('--task',default='');p.add_argument('--limit',type=int,default=4)
    a=p.parse_args()
    if a.op=='train':
        model=train(a.root);a.model.parent.mkdir(parents=True,exist_ok=True)
        tmp=a.model.with_suffix('.json.tmp');tmp.write_text(json.dumps(model,ensure_ascii=False),encoding='utf8');tmp.replace(a.model)
        return {k:model[k] for k in ['decks','pages']}
    m=json.loads(a.model.read_text('utf8'))
    if a.op=='stats':return {k:m[k] for k in ['decks','pages','forms','following']}
    return retrieve(m,a.query,a.scene,a.task,max(1,a.limit))
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8')
    try:print(json.dumps(main(),ensure_ascii=False,indent=2))
    except (OSError,ValueError) as e:sys.exit(str(e))
