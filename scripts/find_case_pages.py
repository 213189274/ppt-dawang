"""Query local case notes. Unverified text and OCR are opt-in, never treated as reviews."""
from pathlib import Path
import argparse,csv,json,re,sys
def search(root,query,limit=8,mode='reviewed',material='',scene=''):
    if mode=='connected':
        from connect_cases import HOME,lookup
        return lookup(HOME,query,limit,material,scene)
    root=Path(root).resolve()
    local=root.parent/'local-material-library'
    indexes=[(root,'page-type-index.tsv'),(root,'同作者网站案例/page-index.tsv'),(local,'page-index.tsv')]
    if mode=='articles':indexes=[(local,'articles.tsv')]
    if mode=='candidates':indexes=[(local,'candidates.tsv')]
    tokens=[x.casefold() for x in re.split(r'[\s,，、/]+',query) if x]
    results=[]
    for base,name in indexes:
        index=base/name
        if not index.is_file():continue
        with index.open(encoding='utf-8-sig',newline='') as f:
            for r in csv.DictReader(f,dialect='excel-tab'):
                title=r.get('图内主题') or r.get('案例') or r.get('标题','')
                cat=r.get('页型','')
                kinds=r.get('材料类型') or ('PPT展示与制作' if base==root else cat)
                scenes=r.get('使用场景','')
                content=r.get('页面内容','')
                layout=r.get('布局与证据','')
                if material.casefold() not in kinds.casefold() or scene.casefold() not in (scenes+' '+title+' '+cat).casefold():continue
                if mode!='articles' and re.match('宣传页|装饰|头像|界面图标|网站页眉|重复拼图|拼图总览|广告|推广引流',content):continue
                fields=[(content,5),(cat,4),(layout,3),(title,3 if mode=='articles' else 1),(scenes,2),(kinds,1),(r.get('公众号',''),1),(r.get('检索正文',''),1)]
                scores=[sum(w for v,w in fields if t in v.casefold()) for t in tokens]
                if tokens and not any(scores):continue
                score=sum(scores)+20*sum(bool(s) for s in scores)
                if not r.get('页图'):continue
                dest=(base/r['页图']).resolve()
                if not dest.is_relative_to(root.parent.resolve() if mode=='candidates' else base.resolve()) or not dest.is_file():continue
                results.append(dict(score=score,case=title,page=r.get('页序') or r.get('可见页序'),type=cat,material=kinds,scene=scenes,content=content[:300],layout=layout[:300],path=str(dest),image=str(dest) if mode!='articles' else None,source=r.get('网站来源') or r.get('原帖'),status=r.get('覆盖状态') or mode,index=str(index)))
    results.sort(key=lambda r:-r['score'])
    chosen={}
    for row in results:
        chosen.setdefault(row['path'],row)
        if len(chosen)>=limit:break
    return list(chosen.values())

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]/'cases/2026-12-13-wechat-ppt')
    p.add_argument('--query',default='')
    p.add_argument('--material',default='')
    p.add_argument('--scene',default='')
    p.add_argument('--mode',choices=['connected','reviewed','articles','candidates'],default='reviewed')
    p.add_argument('--limit',type=int,default=8)
    a=p.parse_args()
    if a.limit<1 or not (a.query.strip() or a.material or a.scene):p.error('请指定关键词、类型或场景，且条数应为正数')
    sys.stdout.reconfigure(encoding='utf8')
    print(json.dumps(search(a.root,a.query,a.limit,a.mode,a.material,a.scene),ensure_ascii=False,indent=2))
