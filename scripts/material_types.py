"""Classify candidate materials independently of file format and review state."""
import re

FAMILIES = {
 '策划书与商业计划':r'策划书|商业计划书|项目计划书|创业计划书|商业计划|项目策划方案|营销策划方案|(?<![a-z])BP(?![a-z])',
 '申报书与申请材料':r'申报书|申请书|申报材料|申请材料|申请表|立项书|申报表',
 '讲稿与答辩问答':r'讲稿|演讲稿|汇报稿|逐字稿|答辩题|答辩问答|答辩问题|路演稿|讲解词|说课稿',
 '简历与证明材料':r'简历|求职材料|证明材料|辅助材料|佐证材料|成果证明|求职信|作品集',
 '报告与调研':r'调查报告|调研报告|市场调查|研究报告|调研分析|生涯发展报告|生涯规划书|职业规划书|调查问卷',
 '画册与品牌设计':r'画册|书册|品牌设计|产品手册|宣传册|包装设计|品牌视觉|视觉设计|书籍装帧|海报设计|折页设计|VI设计|标志设计|LOGO设计',
 '通知与规则':r'通知|名单|评分表|评分标准|细则|政策解读|报名时间|评审标准|评审规则',
 '方法与教程':r'教程|攻略|指南|怎么|如何|技巧|思维|全流程|备赛要点|拆解|避坑|方法论|心法|要点详解',
 '教学方案与课程材料':r'教案|教学设计|课程标准|教学大纲|教学方案|学情分析|课程思政|教学实施报告'}
SCENES = {
 '职业规划/成长赛道':r'成长赛道|成长组|生涯发展报告',
 '职业规划/就业赛道':r'就业赛道|就业组|求职简历|求职能力',
 '职业规划/生涯与求职':r'职规赛|职业规划|生涯|求职|就业|岗位胜任',
 '竞赛/创新创业与挑战杯':r'挑战杯|创新大赛|创赛|大创|创业|互联网\+|小挑|大挑|三创赛|商业模式|商业计划',
 '竞赛/职业技能与世校赛':r'世校赛|世界职业院校|技能大赛|技能竞赛|世赛|职教大赛|职教赛',
 '竞赛/市场调查与营销':r'正大杯|市场调查|市调|营销策划|市场调研',
 '教学/教创与说课':r'教学|教创|说课|课程|课件|课堂|授课',
 '科研答辩/基金与重点项目':r'基金|重点研发|重点专项|重大专项|项目申请|国自然|国社科|重点实验室|科研项目',
 '科研答辩/科技奖励':r'科学技术奖|科技奖|自然科学奖|技术发明奖|科技进步奖|科学技术进步奖|科技三大奖|科技成果奖',
 '科研答辩/人才与职称':r'人才计划|人才项目|人才答辩|人才申报|学者|优青|杰青|青托|职称|教授|博导|医师|青[ABC]|博后|博士后',
 '科研答辩/开题与毕业':r'开题|毕业答辩|论文答辩|博士答辩|硕士答辩|中期答辩',
 '科研答辩/技术与机制图':r'技术路线|机理|机制图|架构图|科研绘图|原理图|技术创新|关键技术',
 '项目汇报/工作总结与述职':r'工作汇报|工作总结|年度总结|年中|年终|汇报总结|述职|复盘|年度工作|工作计划',
 '项目汇报/项目进展与验收':r'项目汇报|中期检查|项目进展|验收|结题|项目总结|项目展示|项目分享',
 '视觉设计/版式与图表':r'排版|版式|图表|逻辑图|时间轴|封面设计|配色|段落|多图|多文段|导航栏',
 '视觉设计/品牌与包装':r'品牌|包装|视觉识别|标志设计|logo|海报|VI设计',
 '视觉设计/画册与产品手册':r'画册|书册|宣传册|手册|书籍|折页|装帧|印刷',
 '文书/申报与立项':r'申报书|申请书|申请表|立项依据|填报说明',
 '文书/策划与执行':r'策划书|计划书|活动策划|项目策划|营销策划'}
def classify(title,body,landscape=0,account=''):
    body='\n'.join(re.sub(r'[#＃][^\s#＃]+','',l) for l in body.splitlines() if not re.search('关注公众号|扫码|获取.*模板|加微信|模板领取|往期推荐|购买|立即咨询|定制服务|欢迎私信',l))
    key=title+' '+body[:800]
    families=[name for name,pat in FAMILIES.items() if re.search(pat,key,re.I)]
    design=bool(re.search('画册|品牌设计|书册|广告设计|印社',account) or re.search(FAMILIES['画册与品牌设计'],title,re.I))
    if design and '画册与品牌设计' not in families: families.append('画册与品牌设计')
    if account.lower().endswith('ppt') or re.search(r'PPT|幻灯片|说课|课件|路演展示',title,re.I) or (not design and ((landscape>=3 and not re.search('生涯',account)) or re.search('答辩|汇报|项目分享|排版|版式|配色',title))):
        families.insert(0,'PPT展示与制作')
    scenes=[name for name,pat in SCENES.items() if re.search(pat,title,re.I)]
    if not scenes:scenes=[name for name,pat in SCENES.items() if re.search(pat,key[:420],re.I)]
    if '生涯' in account and not any('职业规划' in s for s in scenes):scenes.append('职业规划/生涯与求职')
    if account.lower().endswith('ppt') and not any(s.startswith(('项目汇报','视觉设计')) for s in scenes):scenes.append('视觉设计/版式与图表')
    if '策划书与商业计划' in families and '文书/策划与执行' not in scenes:scenes.append('文书/策划与执行')
    if design and not scenes:scenes=['视觉设计/品牌与画册']
    if not scenes and 'PPT展示与制作' in families:scenes=['通用演示/待核题材']
    return families or ['综合资讯与其他资料'], scenes or ['综合/待核题材']
