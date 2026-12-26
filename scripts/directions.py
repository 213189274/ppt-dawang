import re

import json,sqlite3,hashlib,collections
from pathlib import Path
EVENTS=[
 ('竞赛答辩','职业规划大赛','职业规划大赛|职规赛|生涯发展赛道|求职赛道|成长赛道|生涯规划大赛'),
 ('竞赛答辩','挑战杯 · 创业计划','挑战杯.{0,15}创业|小挑|创业计划竞赛'),
 ('竞赛答辩','挑战杯 · 学术科技','大挑|课外学术科技作品'),
 ('竞赛答辩','挑战杯 · 赛道待核','挑战杯'),
 ('竞赛答辩','世界职业院校技能大赛','世校赛|世职赛|世界职业院校|世界职校'),
 ('竞赛答辩','全国职业院校技能大赛','全国职业院校技能'),
 ('竞赛答辩','中国国际大学生创新大赛','互联网\\+|中国国际大学生创新大赛|国创赛|中国国际.*创新创业大赛'),
 ('竞赛答辩','大学生市场调查与分析大赛','正大杯|市调赛|市场调查与分析大赛'),
 ('竞赛答辩','电子商务三创赛','三创赛|电子商务.*创意.*创业'),
 ('竞赛答辩','教师教学创新大赛','教创赛|教学创新大赛'),
 ('竞赛答辩','教学能力比赛','教学能力比赛|教师教学能力大赛'),
 ('竞赛答辩','技能赛事 · 赛名待核','技能大赛|技能竞赛|职业技能比赛'),
 ('竞赛答辩','创新创业赛事 · 赛名待核','大创赛|(?<!大学生)创新创业大赛|创新大赛项目|创新创业比赛'),
 ('竞赛答辩','青年教师教学竞赛','青教赛|青年教师教学竞赛'),
 ('竞赛答辩','数学建模竞赛','数学建模竞赛|数学建模大赛'),
 ('竞赛答辩','大学生广告艺术大赛','大广赛|大学生广告艺术大赛'),
 ('竞赛答辩','中国好创意大赛','中国好创意'),
 ('竞赛答辩','机械创新设计大赛','机械创新设计大赛'),
 ('竞赛答辩','全国大学生电子设计竞赛','大学生电子设计竞赛'),
 ('科研学术','国际科技合作项目','政府间国际科技创新合作|国际科技合作专项'),
 ('科研学术','国家科技重大专项','国家科技重大专项'),
 ('科研学术','区域创新发展联合基金','区域创新发展联合基金'),
 ('科研学术','省级自然科学基金','省自然科学基金'),
 ('科研学术','省级重点研发计划','省重点研发计划'),
 ('科研学术','重点研发计划 · 层级待核','^(?!.*国家).*重点研发计划'),
 ('科研学术','博士后项目','博士后|博新计划'),
 ('科研学术','教学成果奖','教学成果奖'),
 ('科研学术','青年科学基金','青年科学基金|青基'),
 ('科研学术','岗位聘任与晋升','预聘|长聘|教授申请|岗位聘任'),
 ('科研学术','引才计划','领军人才|海外优青|引才择优|引才计划'),
 ('科研学术','国家重点研发计划','国家重点研发'),
 ('科研学术','国家自然科学基金','国自然|国家自然科学基金|NSFC'),
 ('科研学术','国家社会科学基金','国社科|国家社会科学基金'),
 ('科研学术','青年科学基金','青年科学基金|青基'),
 ('科研学术','重点实验室','重点实验室'),
 ('科研学术','院士遴选','院士增选|院士候选|院士评选|院士答辩'),
 ('科研学术','人才计划','人才计划|优青|杰青|人才项目|长江学者|青年人才'),
 ('科研学术','职称评审','职称|晋升答辩'),
 ('科研学术','科学技术奖','科技奖励|科技进步奖|科技奖|技术发明奖|科学技术奖|成果报奖|自然科学奖'),
 ('科研学术','学位论文','毕业答辩|学位论文|硕士论文|博士论文|论文答辩'),
 ('科研学术','基金申报 · 基金待核','基金申报|基金答辩|自然基金'),
 ('科研学术','科研项目 · 专项待核','重点项目|科研项目|项目申报|项目验收|课题|科研答辩|科研汇报'),
 ('设计展示','品牌与视觉识别','品牌|视觉识别|标志设计|名片设计|VI设计|名片系统'),
 ('设计展示','包装与产品','包装设计|产品设计|工业设计|包装｜|包装视觉|标签设计'),
 ('设计展示','商业画册与手册','画册|产品手册|宣传册'),
 ('设计展示','文化与工艺','非遗|手工艺|剪纸|竹编|工艺展'),
 ('设计展示','版式与信息图','版式|图表设计|配色|排版|信息图|PPT设计|PPT模板')]
compiled=[(a,b,re.compile(c,re.I)) for a,b,c in EVENTS]
def route(r,title):
    scene=r['scene'];s=title or r['search'][:80]
    for name,label,rx in compiled:
        if rx.search(s):return next(k for k,v in NAMES.items() if v==name),label
    if re.search('节目单|影院艺术生活周|招生网上志愿|活动盘点|暑假实践！免费|普通高等学校本科专业目录|限时抢购|特价秒杀',s):return '','综合资讯 · 待核实'
    lane=classify(s,scene) or classify(scene,r['kind'])
    return lane,{'contest':'竞赛 · 赛事待核','research':'学术汇报 · 项目待核','design':'设计展示 · 主题待核'}.get(lane,'待核实')
def material(k,title):
    for pat,name in [('申报书|申请书','申报与申请书'),('策划书|商业计划书|任务书','策划书与任务书'),('演讲稿|讲稿|答辩稿|手卡','讲稿与手卡'),('证明材料|简历','证明与履历'),('通知|评审规则|赛制说明','通知与规则'),('画册|宣传册|产品手册','画册与手册'),('教程|教学方法','方法与教程')]:
        if re.search(pat,title[:55]):return name
    return 'PPT' if 'PPT' in k else k.split(' / ')[0]
def scenario(title,scene,lane):
    for pat,name in [('中期|进度','中期汇报'),('项目验收|结题','结题与验收'),('申报|申请','申报评审'),('开题','开题报告'),('答辩','现场答辩'),('路演','项目路演'),('说课|课堂','课堂教学'),('样品|作品集','作品展示'),('宣传|推广','宣传推广'),('操作|工艺','工艺讲解'),('演示|展示','现场展示')]:
        if re.search(pat,title):return name
    return scene.split(' / ')[0] or '待核实'
def load_matrix():
    lines=(Path(__file__).resolve().parents[1]/'references/three-directions.md').read_text('utf8').splitlines()
    return {r[1]:dict(zip(NAMES,r[2:5])) for r in (s.split('|') for s in lines) if len(r)==6 and r[1].isascii() and r[1].isalpha()}
PHOTO_RULE='照片一律优先原件实拍。逐页核对附件和原稿照片，通用场景可用带可核对来源、作者及许可的公开实拍，注明出处。本人经历、现场和试验只能用对应原件。禁止用生成照片、仿真照片代替实拍。Image 用于整页设计和标明性质的原理示意。改动原片细节的结果不得作为实拍，分层时回填原件。缺必要实拍就说明缺口，保留待核稿，不虚构。'
OUTPUT_STANDARD='出品前逐页对照同套好页和获准的同类案例实图，核对页型、信息量、构图、图证和可读性。目录和章节过渡页不可作正文样板。竞赛页须有任务、本人行动和可查成果，职规赛对应岗位要求、本人实践证据、能力差距与改进行动，不得做成科普课。科研方案页应画清分组、变量、测点、单位、方法和可判定边界，研究计划与实测分开。拒绝左侧巨型序号、并排相似照片加几句话。设计页对照作品整体、细节与使用条件。出现选错页、重复图、证据单薄、生成图冒充实拍或数字冲突，直接从原稿返工。'
PRINCIPLE='全功能首要原则：仿照同套其他页面做，首稿就要内容饱满、配图充分。改稿先看整稿、目标页及前后同类页，核对母版、信息量、图文比例和视觉重心。材料充足的内页，按要讲的内容组织多组有用图证，如现场全景与细节、步骤和调整、实物和机理、同口径对比与结果。图片紧贴对应结论，主动补齐原因、过程、对象、条件和结果。新稿先对照同类优质案例，适配比赛、科研、设计各自表达。禁止大面积空白配几行话、堆装饰小图或机械三栏。没有可用实证时明确标注缺口。交付前逐页对照同套好页，信息明显偏少、配图单薄、数据不符或可读性差就返工。用户明确的保护区、简洁页和指定范围优先。未主动选中的旧效果图不得作为材料、模板或学习正例。'
REVISION_RULE='接续旧稿时，先读完整文件索引与页序。区分用户要改的目标页、相邻母版页和只提供证据的支撑页。用户点名的页号或标题优先，同名评分维度、目录或客户案例不能替代目标页。没有独立同名页时说明并按指定主题补页。比照同套至少两张可用的相邻或同类内页，保持标题、导航、字体、色调、图注与页脚，匹配图文密度和投影可读性。原页偏空时主动从原稿补足一组对应的实物或现场图、细节特写、过程图解、前后对比和量化依据，按内容取舍。每幅图支撑一个具体判断，不能只用几句空话、通用图标或一张装饰图。技术攻关逐项讲清困难、方案调整、实测结果。产业价值从企业选择原因切入，逐项解释品质、成本和效率，分清试点实测、产品口径和预期。交付前与同套页面逐页比对，有明显简化、错页、重复配图或证据缺失必须返工。'
# The static client mirrors these sections so handing off a task needs no network request.
def _production_rules():
    text=(Path(__file__).resolve().parents[1]/'references/principles.md').read_text('utf8')
    sections=dict(part.strip().split('\n',1) for part in text.split('\n## ')[1:])
    return [sections[name].strip() for name in ('首稿设计','逐页构图','分层还原')]

DRAFT_RULES,PAGE_RULES,LAYER_RULES=_production_rules()
SLIDE_TASKS=frozenset(('studio','full','image','iterate','tech','refine','restyle','part','contest'))

def spec(lane,feature):
    if feature=='rebuild':
        policy=LAYER_RULES+"\n"+PHOTO_RULE
    elif feature in SLIDE_TASKS:
        policy="\n".join((DRAFT_RULES,PAGE_RULES,OUTPUT_STANDARD,PHOTO_RULE,REVISION_RULE))
    else:
        policy=PHOTO_RULE
    if lane not in NAMES:return policy
    return policy+'\n'+guide(lane)+'\n'+load_matrix().get(feature,{}).get(lane,'')
TOPICS=[('岗位与个人成长', '职业规划|求职|职称|成长赛道|岗位|简历|生涯|就业|晋升|人才计划|人才项目|引才|院士遴选'), ('教学与课程', '说课|教学|课堂|师范|课程|讲课|教案|教研|教育|课件|青教赛'), ('创新创业与路演', '挑战杯|双创|创业|商业计划|路演|互联网\\+|创新大赛|大创赛'), ('职业技能与实操', '职业院校|职业技能|技能赛|技能大赛|操作技能|实操'), ('项目申报与验收', '基金|重点研发|重大专项|课题|验收|结题|申报|科研项目|实验室|科技合作'), ('技术成果与评奖', '成果|技术奖|科学奖|科技奖|技术创新|发明奖|专利|技术攻关|科技进步'), ('学术交流与论文', '论文|开题|研究进展|学术|博士|硕士|科研|组会|文献|研究生'), ('调研与数据分析', '调研|调查|正大杯|市调|问卷|数据分析|市场分析|市场研究|统计建模'), ('品牌与产品', '品牌|产品设计|包装|标志|视觉识别|工业设计|产品介绍|产品发布'), ('文化与创意', '文化|艺术|非遗|文创|工艺|剪纸|竹编|美术|展览|博物馆'), ('画册与宣传', '宣传|画册|手册|海报|折页|印刷|图册|广告设计'), ('商务与管理', '商务|企业|经营|管理|工作总结|述职|营销|绩效|商业|战略|财务'), ('版式与可视化', '图表|版式|排版|信息图|配色|字体|模板|美化|图解|PPT设计'), ('备赛与规则', '竞赛|备赛|赛事|赛制|比赛|大赛|章程|通知|指南|答辩')]
DETAILS=[('团队与分工', '成员|团队|分工|组织架构'), ('实验与验证', '实验|实测|验证|检测'), ('方法与技术路线', '路线|方法|流程|步骤|原理|过程'), ('成果与应用', '成果|应用|落地|转化|创新点'), ('需求与背景', '痛点|需求|背景|现状'), ('财务与市场', '市场|财务|营收|营销|融资'), ('风险与规划', '风险|计划|规划|展望'), ('证书与荣誉', '证书|荣誉|获奖|专利'), ('开场与目录', '开场|封面|目录'), ('讲稿与手卡', '讲稿|手卡|演讲'), ('视觉与配色', '配色|版式|模板|字体')]
def labels(title,project,role,kind,scene):
    def match(patterns,values,fallback):
        for v in values:
            for label,rx in patterns:
                if re.search(rx,v,re.I):return label
        return fallback
    return match(TOPICS,[title,project,kind,scene],'综合参考'),match(DETAILS,[role,title,kind],role or '综合页')

def catalog(rows,photos,root,home):
    from PIL import Image
    db=home/'library-directions.sqlite3'
    home.mkdir(exist_ok=True,parents=True)
    from contextlib import closing
    with closing(sqlite3.connect(db,timeout=30)) as con,con:
        con.executescript("""CREATE TABLE IF NOT EXISTS dimensions(path TEXT PRIMARY KEY,stamp TEXT,w INT,h INT);
        CREATE TABLE IF NOT EXISTS exclusions(id TEXT PRIMARY KEY,reason TEXT);
        CREATE TABLE IF NOT EXISTS materials(id TEXT PRIMARY KEY,direction TEXT,material TEXT,project TEXT,scene TEXT,role TEXT,title TEXT,path TEXT);
        CREATE INDEX IF NOT EXISTS by_use ON materials(direction,material,project,scene);""")
        con.execute('CREATE TABLE IF NOT EXISTS categories(id TEXT PRIMARY KEY,topic TEXT,detail TEXT)')
        con.execute('CREATE INDEX IF NOT EXISTS topic_detail ON categories(topic,detail)')
        con.execute('CREATE TABLE IF NOT EXISTS page_roles(id TEXT PRIMARY KEY,role TEXT NOT NULL)')
        verified_roles=dict(con.execute('SELECT id,role FROM page_roles'))
        cats=[]
        dims={a:(b,w,h) for a,b,w,h in con.execute('select * from dimensions')}
        removed=dict(con.execute('select * from exclusions'));data=[];insert=[];measure=[];seen=set()
        for r in rows:
            file=photos.get(r['pic'],'');path=str(file);title=r.pop('title','') or r['search'][:70]
            uid=hashlib.sha256((path or title+r['scene']+r['search']).encode()).hexdigest()
            if uid in seen:continue
            seen.add(uid)
            reason=removed.get(uid,'')
            if re.fullmatch('广告|引流|装饰|图标|二维码|页眉|头像|广告引流',r['tag']) or re.fullmatch('关注公众号|扫码关注|二维码|广告位|客服微信|扫码加群',title.strip()):reason='独立引流或装饰'
            if not reason and file and not r['checked']:
                p=root/file
                try:
                    stat=p.stat();stamp=f'{stat.st_size}-{stat.st_mtime_ns}'
                    old,w,h=dims.get(path,('',0,0))
                    if old!=stamp:
                        with Image.open(p) as im:w,h=im.size
                        measure.append((path,stamp,w,h))
                    if max(w,h)<=128 and re.search('头像|图标|分隔条|关注|扫码',title):reason='独立小图标'
                except (OSError,ValueError,Image.DecompressionBombError):reason='图像无法读取'
            if reason:
                if reason!='图像无法读取':removed[uid]=reason
                photos.pop(r['pic'],None);continue
            if uid in verified_roles:r['tag']=verified_roles[uid]
            lane,project=route(r,title);kind=material(r['kind'],title);scene=scenario(title,r['scene'],lane)
            topic,detail=labels(title,project,r['tag'],kind,scene)
            cats.append((uid,topic,detail))
            r.update(topic=topic,detail=detail,lane=lane,project=project,kind=kind,scene=scene,caption=title[:90])
            insert.append((uid,NAMES.get(lane,'待核实'),kind,project,scene,r['tag'],title,path))
            data.append(r)
        con.executemany('INSERT OR REPLACE INTO dimensions VALUES(?,?,?,?)',measure)
        con.executemany('INSERT OR REPLACE INTO exclusions VALUES(?,?)',removed.items())
        con.execute('DELETE FROM categories')
        con.executemany('INSERT INTO categories VALUES(?,?,?)',cats)
        con.execute('DELETE FROM materials')
        con.executemany('INSERT INTO materials VALUES(?,?,?,?,?,?,?,?)',insert)
    return data

NAMES={'contest':'竞赛答辩','research':'科研学术','design':'设计展示'}
def classify(scene,content):
    for text in (scene,content[:180]):
        if re.search('竞赛|技能赛|大赛|路演|挑战杯|职规赛|创新创业|创业计划|赛道|参赛|职业规划|生涯规划',text):return 'contest'
        if re.search('科研|科技奖励|论文|学术|学位|职称|院士|人才计划|基金|文献|实验|实证|研究生|课题|开题|结题|研究方法|方差|回归分析',text):return 'research'
        if re.search('设计|画册|品牌|视觉|工艺|创意|作品集|摄影|展陈|文旅|非遗|美术|海报|包装|模板|版式|信息图',text):return 'design'
    return ''
def guide(kind):
    return {'contest':'竞赛答辩。按评分项讲现场难题、团队行动、验证和落地。突出可指认的成果与归属，证据不足写待核。',
     'research':'科研学术。问题、样本、方法、发现、局限。图表优先，保留坐标单位、样本量、误差与来源。严禁重绘数据充当证据。',
     'design':'设计展示。让作品本身承担叙事。用材质、动作、细节、空间与应用场景组织全页。标题用短语点明对象，文字与对象就近。'}.get(kind,'')


def review_summary(response,n):
    """Never turn a model report, missing evidence or a generated preview into user approval."""
    verified=set()
    for line in response.splitlines():
        parts=[s.strip() for s in line.strip(' -*「」。').replace('|','｜').split('｜')]
        if len(parts)!=6 or parts[0]!='核对' or not re.fullmatch(r'[0-9]{1,4}',parts[1]):continue
        if not all(parts[2:]) or re.search(r'待核|未核|缺必要|无法|不合格|待补|待确认|未通过|需返工|生成照片|仿真照片',line):continue
        if parts[4]!='无照片' and not re.search(r'原件实拍.{2,}|公开实拍.*https?://',parts[4]):continue
        if 1<=int(parts[1])<=n:verified.add(int(parts[1]))
    missing=[str(i) for i in range(1,n+1) if i not in verified]
    if missing:return '待核稿 · 第 '+ '、'.join(missing)+' 页还需核实参考页、图证或照片来源，暂不列为成品。'
    return f'已有 {n} 页模型核对记录，待你查看原图和出处。'
