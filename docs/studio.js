'use strict';
const categories=[
 ['管理学案例分析','管理学 跨组织协同 产地直发 案例分析 风险管理 责任边界 交接记录',['案例分析','管理决策','课堂讨论'],'案例背景|协作过程|风险与证据|应对方案'],
 ['宣传画册','画册 品牌手册 宣传册 产品手册 形象册 品牌形象 产品目录 包装',['品牌推介','产品发布','招商展示'],'品牌定位|系列亮点|使用场景|合作方式'],
 ['活动策划书','活动策划 策划书 活动流程 活动主题 执行方案 物料 应急预案',['活动提案','执行汇报','资源协调'],'目标人群|活动设计|执行安排|预算与保障'],
 ['商业计划书','创业 计划书 路演 融资 商业模式 市场规模 商业计划 营收 挑战杯 竞品 客户 产品 订单',['创业路演','产品推介','投资沟通'],'需求与痛点|产品方案|市场验证|商业模式'],
 ['申报书','申报书 申报 项目申请 立项依据 申请书 任务书 经费 立项',['立项答辩','可行性论证','任务汇报'],'立项依据|主要任务|实施基础|预期成果'],
 ['科研材料','科研 研究方法 研究 论文 文献 课题 实验 假设 开题 摘要 基金 试验 科学问题 技术路线',['科研答辩','学术交流','项目评审'],'研究问题|技术路线|研究发现|价值与局限'],
 ['调研报告','调查问卷 问卷 访谈 调查 样本 调研 抽样 受访者 市调',['调研答辩','洞察汇报','决策建议'],'调查问题|样本与方法|关键发现|行动建议'],
 ['教学材料','教学 课程 学生 学情 教案 课堂 授课 教学目标 说课',['教学创新','说课展示','课堂讲授'],'学情分析|教学设计|课堂实践|学习评价'],
 ['职规与简历','职业规划 职业生涯 生涯 求职 就业 岗位 成长赛道 职规赛 简历 实习',['成长赛道','就业赛道','求职面试'],'职业目标|能力要求|实践成果|成长计划'],
 ['技能赛材料','技能大赛 技能赛 工序 质量控制 操作规范 实操 世界职业院校',['技能展示','工艺说明','质量复盘'],'岗位任务|操作步骤|关键难点|验收标准'],
 ['证明材料','获奖证书 荣誉 证明材料 证明人 资格证书',['成果举证','个人述职','项目验收'],'申报事项|本人职责|成果证明|核验依据'],
 ['演讲稿','尊敬的 评委 大家好 汇报稿 演讲稿 讲稿 谢谢大家',['现场演讲','项目答辩','主题分享'],'演讲主题|核心主张|事实依据|行动倡议'],
 ['项目材料','工作 总结 进度 计划 汇报 复盘 年度 项目',['项目汇报','阶段复盘','方案提案'],'目标与背景|关键行动|阶段成果|下一步计划']
];
categories.push(
 ['农技服务记录','巡田 田间 农技员 稻田 叶色 地块 巡诊 农户 水稻 航拍',['田间服务方案','技术路线答辩','试点工作汇报'],'田间难题|巡田流程|现场记录|后续复查'],
 ['工艺设计提案','竹编 竹篾 灯罩 编织 试挂 灯具 胎具 收边',['产品设计提案','工艺说明','使用体验评审'],'材料与光线|制作工序|场景试挂|方案比较'],
 ['工程技术方案','水下 滑翔机 海试 传感器 水温 断面 观测 浮力',['观测方案','工作原理答辩','试验复核报告'],'观测目标|工作原理|数据核查|海试复核']);
function detect(t){let scores=categories.map((v,i)=>{let hits=v[1].split(' ').filter(k=>t.includes(k));let score=hits.reduce((n,k)=>n+k.length+(t.slice(0,65).includes(k)?3:0)+(/策划书|计划书|画册|申报书|简历|调研报告|职业规划/.test(k)?12:0),0);return {v,hits,score}}).sort((a,b)=>b.score-a.score);return scores[0].score?scores[0]:scores.find(o=>o.v[0]==='项目材料')}
function shortText(t,n){let a=Array.from(t);return a.length>n?a.slice(0,n-1).join('')+'…':t}
function save(blob,name){let a=el('a');a.href=URL.createObjectURL(blob);a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),30000)}
async function doc(d){
 let ppt=new PptxGenJS();ppt.layout='LAYOUT_WIDE';ppt.title=d.pages[0].heading;ppt.author='PPT大王';
 for(let p of d.pages){
 let s=ppt.addSlide();if(p.art){s.addImage({data:"data:image/jpeg;base64,"+await toData(await(await fetch(p.art.src)).blob()),x:0,y:0,w:13.333333,h:7.5});s.addNotes([p.heading+'\n'+p.body]);}
 }
 return ppt.write({outputType:'blob'})
}
async function extract(f){
 if(f.size>120*1024*1024)throw Error('单个文件上限 120 MB');
 let ext=f.name.split('.').pop().toLowerCase(),lines=[];
 if(ext==='pdf'){
 let pdf=await import('./vendor/pdf.min.mjs');pdf.GlobalWorkerOptions.workerSrc=new URL('vendor/pdf.worker.min.mjs',document.baseURI).href;
 let src=await pdf.getDocument({data:await f.arrayBuffer(),isEvalSupported:false,useSystemFonts:true}).promise;
 try{for(let i=1;i<=src.numPages;i++){let p=await src.getPage(i);lines.push((await p.getTextContent()).items.map(t=>(t.str||'')+(t.hasEOL?'\n':'')).join(''));p.cleanup()}}finally{await src.destroy()}
 }else if(['pptx','docx','xlsx'].includes(ext)){
 let zip=await JSZip.loadAsync(await f.arrayBuffer()),names=Object.keys(zip.files),total=0;
 let xml=async path=>{let item=zip.file(path);if(!item||(total+=item._data.uncompressedSize)>64*1024*1024)throw Error();let d=new DOMParser().parseFromString(await item.async('string'),'application/xml');if(d.querySelector('parsererror'))throw Error();return d};
 let tags=(node,t)=>[...node.getElementsByTagNameNS('*',t)];
 if(ext==='xlsx'){let arr=zip.file('xl/sharedStrings.xml')?tags(await xml('xl/sharedStrings.xml'),'si').map(s=>s.textContent):[];
 for(let name of names.filter(k=>/^xl\/worksheets\/sheet\d+\.xml$/.test(k))){for(let row of tags(await xml(name),'row'))lines.push(tags(row,'c').map(c=>c.getAttribute('t')==='s'?arr[+c.textContent]:c.textContent).join(' '))}
 }else{let paths=['word/document.xml'];
 if(ext==='pptx'){
 let rel=new Map(tags(await xml('ppt/_rels/presentation.xml.rels'),'Relationship').map(r=>[r.getAttribute('Id'),r.getAttribute('Target')]));
 paths=tags(await xml('ppt/presentation.xml'),'sldId').map(n=>rel.get(n.getAttribute('r:id'))).filter(Boolean).map(k=>k.startsWith('/')?k.slice(1):'ppt/'+k)}
 for(let path of paths){
  const content=tags(await xml(path),'p').map(p=>tags(p,'t').map(t=>t.textContent).join(''));
  if(content.join('').trim()||ext!=='pptx')lines.push(...content);
  else{
   const relPath=path.replace(/slides\/(.*)$/, 'slides/_rels/$1.rels');
   if(!zip.file(relPath))continue;
   const notes=tags(await xml(relPath),'Relationship').find(n=>n.getAttribute('Type')?.endsWith('/notesSlide'))?.getAttribute('Target');
   if(!notes)continue;
   const part=new URL(notes,'https://local.invalid/'+path).pathname.slice(1);
   if(zip.file(part))for(const sp of tags(await xml(part),'sp')){
     if(tags(sp,'ph').some(n=>n.getAttribute('type')==='body'))lines.push(tags(sp,'t').map(n=>n.textContent).join(' '));
   }
  }
 }}
 }else if(['txt','md','csv','htm','html'].includes(ext)){
 const bytes=await f.arrayBuffer();let s;try{s=new TextDecoder('utf-8',{fatal:true}).decode(bytes)}catch{s=new TextDecoder('gb18030').decode(bytes)}if(ext.startsWith('htm')){let t=document.createElement('template');t.innerHTML=s;t.content.querySelectorAll('script,style,noscript,iframe').forEach(n=>n.remove());t.content.querySelectorAll('p,li,br,div,h1,h2,h3').forEach(n=>n.after('\n'));s=t.content.textContent}lines=[s]
 }else throw Error();
 return lines.join('\n').replace(/[\u0000-\u0008\u000b-\u001f\u00a0\u3000]/g,' ').replace(/\n\s*\n/g,'\n').trim()
}
