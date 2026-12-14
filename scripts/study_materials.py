"""Offline indexing for local materials. Source documents are data only."""
import json,re,csv,hashlib,html,sys,shutil
from collections import defaultdict,Counter
from pathlib import Path
from urllib.parse import quote
from import_local_materials import DEFAULT_LIBRARY as d,save_json,tsv,sha,SKILL
from material_types import classify
from prepare_local_reviews import index_learning
from PIL import Image,ImageStat
w=Path(__file__).parent
old=SKILL/'cases/2026-12-13-wechat-ppt'
def read(p):return json.loads(p.read_text('utf-8-sig'))
def table(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,dialect='excel-tab'))
def put(p,s):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding='utf8')
def install_assets():
 a=w/'html-assets/articles.json'
 db=d/'网页配图/索引.json'
 web=read(a) if a.exists() else read(db) if db.exists() else {}
 if a.exists():
  for items in web.values():
   for x in items:
    target=d/x['file'];target.parent.mkdir(parents=True,exist_ok=True)
    if not target.exists():shutil.copyfile(a.parent/x['key'],target)
    assert sha(target)==x['sha256']
  save_json(db,web)
 for k,items in web.items():
  p=d/'条目'/k/'manifest.json'
  m=read(p)
  if m['images']:continue
  for i,x in enumerate(items,1):
   m['images'].append(dict(x,number=i,order='HTML正文图序',slide_candidate=x['width']>=600 and 1.2<=x['width']/x['height']<=2.05))
  m['image_count']=len(m['images'])
  m['slide_candidates']=sum(a['slide_candidate'] for a in m['images'])
  save_json(p,m)
 print('HTML images',sum(map(len,web.values())),flush=True)
def clean(m):
 f=d/'条目'/m['id']/'原文.txt'
 text=f.read_text('utf8')
 if '听过\n'+m['account']+'\n' in text and text.index('听过\n'+m['account']+'\n')<300:text=text.split('听过\n'+m['account']+'\n',1)[1]
 text=re.split(r'预览时标签不可点|微信扫一扫\n关注该公众号',text)[0]
 return '\n'.join(l.strip() for l in text.splitlines() if re.search('[a-zA-Z0-9\u4e00-\u9fff]',l) and l.strip() not in ['使用小程序','允许','取消','知道了','在小说阅读器读本章','去阅读','听过','分享','收藏','微信扫一扫','留言','推荐','轻点两下取消赞','轻点两下取消推荐'])
rules=[
('问题与背景','痛点|瓶颈|难点|背景|需求|困境|缘起|必要性|立项依据'),
('目标与定位','目标|定位|选题|职业认知|研究问题'),('调研与样本','问卷|走访|样本|调研|访谈|调查对象'),
('方法与过程','工艺|流程|方法|路径|教学设计|实施过程|技术路线|研究内容|机理|原理|实验设计'),
('产品与创新','产品|创新|突破|解决方案|核心技术'),('验证与成果','测试|验证|检测|成果|实证|成效|效果|应用证明|获奖|专利|论文'),
('运营与推广','渠道|推广|商业模式|运营|营销|客户|转化|订单'),('经营与财务','销售|财务|成本|收益|利润|营收|融资|预算|经费'),
('团队与能力','岗位|团队|专家|分工|简历|能力|个人经历|研究基础|项目基础|工作条件'),
('风险与计划','风险|预案|计划|未来|展望|下一步|里程碑|进度安排|复盘'),('结尾','总结|谢谢|感谢|致谢')]
def outline(t):
 a=[(m.start(),label) for label,pat in rules if (m:=re.search(pat,t))]
 return [l for _,l in sorted(a)]
def ocr(x):
 f=w/'ocr'/(x['sha256']+'.txt')
 if not f.exists():return '',''
 lines=f.read_text('utf-8-sig').splitlines()
 W,H=map(int,lines[0].split()); boxes=[]
 for l in lines[1:]:
  a,b,c,e,t=l.split('\t',4);t=t.replace(' ','')
  if len(t)>1:boxes.append((int(a),int(b),int(c),int(e),t))
 if not boxes:return '','未识别到成行文字'
 main=max(boxes,key=lambda b:(b[3]-b[1])*(1-.3*b[1]/H))
 side=((main[0]+main[2])/2)/W
 pos=('上' if main[1]<H*.34 else '中' if main[1]<H*.67 else '下')+('左' if side<.36 else '右' if side>.64 else '部')
 left=sum(c<W*.56 for a,b,c,e,t in boxes);right=sum(a>W*.44 for a,b,c,e,t in boxes)
 dist='两侧均有短行' if min(left,right)>=len(boxes)*.23 else '左侧文字较多' if left>2*right else '右侧文字较多' if right>2*left else '跨栏或混排'
 return ' '.join(b[-1] for b in boxes),f'大字位于{pos}「{main[4][:25]}」，{dist}，识别到{len(boxes)}行'
def visual(file):
 try:
  with Image.open(file) as im:
   im.draft('RGB',(96,96)); im.thumbnail((96,96)); rgb=im.convert('RGB')
   val=ImageStat.Stat(rgb.convert('L')).mean[0]
   colors=rgb.quantize(8,method=2); pal=colors.getpalette()
   sels=sorted(colors.getcolors(),reverse=True)
   accent=next((pal[k*3:k*3+3] for _,k in sels if max(pal[k*3:k*3+3])-min(pal[k*3:k*3+3])>=30),None)
   return ('亮调' if val>178 else '暗调' if val<100 else '中间调')+('，色样#%02X%02X%02X'%tuple(accent) if accent else '，灰度为主')
 except Exception:return '色调待核'
def output():
 rows,images,groups,cat=[],[],defaultdict(list),[]
 previous=table(d/'page-index.tsv')
 checked={(r['案例ID'],int(r['页序'])):r for r in previous}
 cache=d/'图像特征.json'
 features=read(cache) if cache.exists() else {}
 def feature(x,file):
  h=x['sha256']
  if h not in features or (not features[h][0] and not features[h][1] and (w/'ocr'/(h+'.txt')).exists()):
   t,pos=ocr(x);features[h]=[t,pos,visual(file)]
  return features[h]
 def describe(x,file):
  a,b,c=feature(x,file)
  ratio=x['width']/x['height']
  fmt='宽屏比例' if 1.6<ratio<1.9 else '横图' if ratio>1.1 else '竖长图' if ratio<.55 else '竖图' if ratio<.9 else '近方形'
  return a,'，'.join(filter(None,[fmt,c,b]))
 def row(m,x,t,layout,path):
  return {'案例ID':m['id'],'公众号':m['account'],'标题':m['title'],'材料类型':' / '.join(m['material_types']),'使用场景':' / '.join(m['scenarios']),'页序':x['number'],'页型':'、'.join(outline(t)[:3]) or '配图','页面内容':t[:200],'检索正文':t,'布局与证据':layout,'页图':path,'网站来源':m['source_url'],'覆盖状态':'自动识别候选，原图待审'}
 for j,p in enumerate(sorted((d/'条目').glob('*/manifest.json'))):
  m=read(p);id=m['id'];text=clean(m);title=m['title'];account=m['account']
  families,scenes=classify(title,text,m['slide_candidates'],account)
  m['material_types'],m['scenarios']=families,scenes
  tags=' / '.join(families);scene=' / '.join(scenes)
  rp=p.parent/'review.json'; review=read(rp) if rp.exists() else {}
  sections=[];figs=[];inferred=[]; pics=[]
  for x in m['images']:
   n=x['number'];file=d/x['file']; path=quote('../../'+x['file'],safe='/')
   if note:=checked.get((id,n)):
    note.update({'材料类型':tags,'使用场景':scene})
    desc=note['页面内容']+' · '+note['布局与证据'];state='已阅'
   elif max(x['width'],x['height'])<380:
    desc='小图或标识，保留原图';state='附图'
   else:
    t,layout=describe(x,file)
    if re.search('添加客服|扫码获取|扫码咨询|关注公众号|扫码添加|长按识别|版权声明|联系客服',t[:110]):
     desc='疑似推广或说明 · '+layout;state='附图'
    else:
     images.append(row(m,x,t,layout,x['file']))
     desc=layout+' · '+(t[:110] or '图像为主，查看原图');state='机器初读'
     inferred.extend(outline(t)[:2])
     pics.append(x)
   figs.append(f'<figure><a href="{path}"><img loading="lazy" src="{path}"></a><figcaption>图 {n} · {state} · {html.escape(desc)}</figcaption></figure>')
   sections.append(f'- [图 {n}]({path}) · {state} · {desc}')
  keylines=[l for l in text.splitlines() if 4<len(l)<130 and re.search('项目|调研|方案|报告|证据|结构|案例|申报|讲稿|简历|布局|设计|对比|主题|色彩|留白|版式|创新|策略|步骤|职业|成长|复盘|答辩|计划',l) and not re.search('扫码|关注|购买|咨询|添加|领取|转发|下单|加微',l)]
  keys=' / '.join(dict.fromkeys(keylines[:5]))[:300] or text[:180].replace('\n',' ')
  order=' → '.join(dict.fromkeys(outline(re.sub(r'[#＃][^\s#＃]+','',text))+inferred)) or '按正文及图序浏览'
  r={'案例ID':id,'公众号':account,'标题':title,'材料类型':tags,'使用场景':scene,'页型':'HTML正文与图片','页面内容':keys,'布局与证据':order,'检索正文':text.replace('\n',' '),'页图':f'条目/{id}/INDEX.html','网站来源':m['source_url'],'覆盖状态':m['review_status'],'保存图片':len(m['images']),'实际载体':' / '.join(m['carriers'])}
  rows.append(r)
  cat.append(dict(r,材料类型预分类=tags,场景预分类=scene,学习状态=m['review_status'],逐套清单=f'条目/{id}/INDEX.md',横版页候选=m['slide_candidates'],原文链接=m['source_url']))
  for field,labels in [('材料类型',families),('使用场景',scenes)]:
   for label in labels:groups[field,label].append(r)
  notes=review.get('notes','') if review.get('image_hashes')==[i['sha256'] for i in m['images']] else ''
  intro=f'{account} · {tags} · {scene}'
  readout=f'正文与图中文字线索（自动归纳，按首次出现排序）\n\n{order}\n\n{keys}'
  put(p.parent/'INDEX.html',f"""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{html.escape(title)}</title><style>body{{max-width:1180px;margin:3em auto;padding:0 4%;font:16px/1.7 system-ui;color:#142f43}}a{{color:#00685a}}h1{{line-height:1.3}}article{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:20px}}figure{{margin:0;padding:1em;background:#f2f6f7}}img{{max-width:100%;max-height:640px;display:block;margin:0 auto 10px}}pre{{white-space:pre-wrap;overflow-wrap:anywhere}}</style><a href="../../案例库.html">全部案例</a><h1>{html.escape(title)}</h1><p>{html.escape(intro)}</p><p>{html.escape(notes)}</p><pre>{html.escape(readout)}</pre><details {'open' if not pics else ''}><summary>展开 HTML 正文</summary><pre>{html.escape(text)}</pre></details><article>{''.join(figs)}</article>""")
  put(p.parent/'INDEX.md',f'# {title}\n\n{intro}\n\n[浏览图文](INDEX.html) · [原文](原文.txt) · {m["review_status"]}\n\n'+ ' '.join(f'[{k}]({quote("../../"+v)})' for k,v in m['carriers'].items())+'\n\n'+notes+'\n\n'+readout+'\n\n'+'\n'.join(sections))
  save_json(p,m)
  if j%400==0:print(j,len(images),flush=True);save_json(cache,features)
 for r in (table(old/'同作者网站案例/all-image-index.tsv') if (old/'同作者网站案例/all-image-index.tsv').exists() else []):
  if r['已逐页查看']=='True':continue
  file=old/r['页图'];x=dict(sha256=r['SHA256'],width=int(r['宽']),height=int(r['高']),number=r['页序'])
  t,l=describe(x,file)
  m=dict(id=r['案例ID'],account='同作者网站',title=r['网页标题'],material_types=['PPT展示与制作'],scenarios=classify(r['网页标题'],'',3)[1],source_url=r['网站来源'])
  if not re.search('扫码添加|二维码|版权声明|联系客服',t[:120]):images.append(row(m,x,t,l,'../'+old.name+'/'+r['页图']))
 save_json(cache,features)
 if not rows:raise SystemExit('未找到 来源/文章名.html 格式的条目')
 tsv(d/'articles.tsv',rows,list(rows[0]))
 tsv(d/'candidates.tsv',images,list(images[0]) if images else ['案例ID','页图'])
 if previous:tsv(d/'page-index.tsv',previous,list(previous[0]))
 tsv(d/'catalog.tsv',cat,['案例ID','公众号','标题','材料类型预分类','场景预分类','实际载体','保存图片','横版页候选','学习状态','逐套清单','原文链接'])
 head=['# PPT大王 · 本地案例库','[打开图文检索](案例库.html) · [文章目录](catalog.tsv) · [逐图笔记](page-index.tsv) · [方法手册](../../references/material-playbook.md)',f'{len(rows)} 篇 HTML，{sum(r["保存图片"] for r in rows)} 张关联图片。材料和场景可交叉归类。按原文与页图提取的标签和文字用于查找，使用前核对原件。']
 for (field,label),matches in sorted(groups.items()):
  key=field+'/'+label+'.md'
  file=d/key
  head.append(f'- [{label}]({key}) · {len(matches)} 篇')
  put(file,'# '+label+'\n\n'+'\n'.join(f'- [{r["标题"]}]({"../"*(len(Path(key).parts)-1)+r["页图"]}) · {r["公众号"]} · {r["保存图片"]} 图' for r in matches))
 put(d/'INDEX.md','\n\n'.join(head))
 bundle=[[r[k] for k in ['标题','公众号','材料类型','使用场景','页面内容','布局与证据','页图','保存图片','覆盖状态']] for r in rows]
 put(d/'案例库.html',(w/'catalogue.html').read_text('utf8').replace('/*DATA*/',json.dumps(bundle,ensure_ascii=False).replace('<',r'\u003c')))
 print('articles',len(rows),'candidates',len(images),'groups',len(groups),'features',len(features),'images',sum(r['保存图片'] for r in rows))
if __name__=='__main__':
 install_assets()
 if '--assets' not in sys.argv:
  index_learning(d);output()
