'use strict';
const tasks=[
 ['这一次，讲什么？','在对话里添加材料','确认要求后设计、修改和导出。','studio'],
 ['按选定方向制作完整 PPT','本次材料与选中的样稿','从完整原文重新组织讲法，逐页查找相配的本地案例。按实际材料制作有标题、图注、对比、机理图及支撑证据的完整可编辑 PPTX，逐页渲染核验。不要照搬试样中的提取错误。','full'],
 ['材料或旧稿出效果图','项目资料、原 PPT、喜欢的参考页','使用 Image 严格按所选页码逐张设计完整图文。没有选定范围时按材料设计全套。保存一张再继续，遇错即停，报告页码，不重发成功页。输出逐页 PNG 和文案清单，等待我的反馈，本阶段不要转换为可编辑稿。若工具不可用，明确告知，不用截图或代码排版代替 Image。','image'],
 ['按反馈改效果图','上一版效果图和本轮批注','用 Image 编辑效果图，锁定已认可区域。按批注逐项改图并对照上一版，不提前转可编辑。','iterate'],
 ['认可稿分层还原','选定的效果图、原稿和真实素材','以我选定的视觉稿为准，重建原生文字、图形和图表，照片、背景和蒙层分离。隐藏前景检查底图残字，和认可图逐页对照，交可编辑 PPTX 与对照预览。','rebuild'],
 ['核心技术与攻关历程','产品原图、原理说明、真实指标','先核对真实构型，标出技术难点。主图展示部件联系，局部放大解释作用机理，算法与硬件对应，交技术页和可替换素材。攻关历程统一起点与方向。设计指标、实测与推算分开。','tech'],
 ['原稿接续精修','最新版 PPTX 和逐页要求','直接编辑原稿副本，保护母版、字体、导航和未指定区域，按稳定页锚点处理替换、移动、增删，交完整可编辑 PPTX。','refine'],
 ['整套换模板','旧稿、目标风格和保护项','提取旧稿事实和可用原件，按听众重建母版。先做成果、证据密集、分析规划页，再铺开全套，交可编辑 PPTX。','restyle'],
 ['局部重设计','原稿、指定页码与锁定区域','按标题和邻页定位，只改变指定对象，其他区域与页序保持，交修改后的整稿及指定页对照。','part'],
 ['竞赛叙事与赛道重排','赛事要求、项目资料与旧稿','按评分点核实赛道、场景与证据，合并重复亮点，保持关键证据完整，按时长重排页序并制作 PPT。','contest'],
 ['独立素材与分层拆件','页面、图示或原始照片','提取或制作可独立替换的插图、无字底图和图层，逐项命名，保留比例与透明边界。只交素材和清单。','assets'],
 ['逐页讲稿与手卡','新版 PPT 和原讲稿','按最新页序同步口述稿。保留原字体和未变措辞，核对删改和转场。输出逐页讲稿及可打印手卡。','script'],
 ['图片体检与压缩','PPTX 和交付大小要求','核对有效像素、拉伸裁切与重复使用，递归看组合图。按需分级压缩副本，保护证书、人脸、图表和标志。交质量报告与指定副本。','quality'],
 ['配套材料制作','任务书、策划书、宣传册或原表','按指定类型制作任务书、策划书、宣传册、申报书、画册、简历或证明目录，与 PPT 的数据、人物、时间和署名一致。申报表原位填，画册按实物、规格、应用编排。','papers'],
 ['我的案例库','使用自己的文件夹或数据库','检索同类内页。只借鉴视觉层级和讲法，保留原始资料。','library']
];
let currentTask,bridge=!!window.localBridge,jobTimer;
const sheet=$('job'),jobFiles=$('attachments');
function openTask(t){
 if(t[3]==='studio'||t[3]==='library'){location.hash=t[3];return}
 currentTask=t;jobFiles.value='';$('ready').checked=false;$('confirm').hidden=t[3]!=='rebuild';$('jobname').textContent=t[0];$('requirements').textContent='准备材料 · '+t[1];$('resultType').textContent=t[2];$('notes').value='';
 $('useText').checked=false;$('useText').disabled=!$('raw').value.trim();$('caseUse').textContent=chosen?'本次参考 '+nameOf(chosen)+' · '+forms[chosen.mode]:'按材料和页型自动查找本机参考页';
 $('useText').checked=false;window.materialIntake?.open();sheet.showModal();sheet.scrollTop=0
}
const taskBenefits=Object.fromEntries(tasks.map((t,i)=>[t[3],['拖入材料，选参考页，确认后开始制作', '从原文梳理页序，逐页设计整套演示', '按原稿和指定页码生成完整设计图', '只改你指出的地方，也可弃用后重做', '把选中的设计图还原为可编辑 PPTX', '用原理图、过程和实测结果解释突破', '沿用母版和原图，保留未指定的页面', '替换整套视觉风格，保留原有证据', '只改指定页面或区域，保护其余内容', '按评分标准重组项目证据与讲述顺序', '拆出产品、人物或背景，按需生成素材', '按页写口述稿和翻页提示，导出 Word 或 PDF', '批量检查图片与文件体积，输出压缩副本', '制作任务书、策划书、宣传册等配套文稿', '按用途、材料和场景找参考页'][i]]));
for(let t of tasks){
 if(t[3]==='studio')continue;
 let b=el('button');b.append(el('strong',t[0]),el('span',taskBenefits[t[3]]));b.onclick=()=>openTask(t);$('toolList').append(b)
}
$('end').onclick=()=>sheet.close();
const toData=f=>new Promise((ok,no)=>{let r=new FileReader();r.onload=()=>ok(r.result.split(',')[1]);r.onerror=no;r.readAsDataURL(f)});
const methods={proof:'引用已有原件，在原件旁标注对应事实。没有原件不画证明。',time:'沿时间顺序排出事件，区分已完成和计划。',process:'用对象的变化串起过程，标出关键操作与结果。',compare:'同一尺度对照，标出差异发生的位置。',matrix:'对齐相同指标，把最有解释力的差别放在标题下。',hero:'以实际使用场景为主体，把说明标在对应物件上。',numbers:'选择与数据关系相符的图表，标注口径、单位和关键点。',other:'围绕核心对象展开，标题写清本页发现。'};

(()=>{
 const menu=$('menuToggle'),nav=$('mainNav'),header=menu.closest('header');
 const setOpen=open=>{
  menu.setAttribute('aria-expanded',String(open));menu.setAttribute('aria-label',open?'收起导航':'展开导航');
  header.classList.toggle('navOpen',open);
 };
 menu.onclick=()=>setOpen(menu.getAttribute('aria-expanded')!=='true');
 document.addEventListener('click',e=>{if(!menu.contains(e.target))setOpen(false)});
 document.addEventListener('focusin',e=>{if(!header.contains(e.target))setOpen(false)});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&header.classList.contains('navOpen')){setOpen(false);menu.focus()}},true);
 matchMedia('(max-width:1080px)').addEventListener('change',()=>setOpen(false));
 const sections=[...nav.querySelectorAll('a')].map(a=>[a,$(a.hash.slice(1))]);
 let pending=false;
 function locate(){
  pending=false;
  const current=sections.filter(([,s])=>s.getBoundingClientRect().top<=Math.min(210,innerHeight*.34)).at(-1);
  for(const [link] of sections){
   if(!document.body.dataset.page&&current?.[0]===link)link.setAttribute('aria-current','location');
   else link.removeAttribute('aria-current')
  }
 }
 function schedule(){if(!pending){pending=true;requestAnimationFrame(locate)}}
 addEventListener('scroll',schedule,{passive:true});addEventListener('resize',schedule);schedule();
 new MutationObserver(schedule).observe(document.body,{attributes:true,attributeFilter:['data-page']});
 const filters=$('taskFilters'),items=[...$('toolList').children];
 const groups={'全部':[],'开始设计':['full','image','tech','contest'],'修改旧稿':['iterate','refine','restyle','part'],'还原与交付':['rebuild','assets','quality'],'讲稿与文档':['script','papers'],'查找案例':['library']};
 const codes=tasks.filter(t=>t[3]!=='studio').map(t=>t[3]);
 for(const [name,ids] of Object.entries(groups)){
  const b=el('button',name);b.type='button';b.setAttribute('aria-pressed',String(!ids.length));
  b.onclick=()=>{
   for(const x of filters.children)x.setAttribute('aria-pressed',String(x===b));
   items.forEach((item,i)=>{item.hidden=!!ids.length&&!ids.includes(codes[i])})
  };
  filters.append(b)
 }
})();