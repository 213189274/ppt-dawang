'use strict';
const tasks=[
 ['这一次，讲什么？','导入材料，比较三套五页演示稿','网页直接预览，支持更改标题、正文及配图，导出文字可编辑的 PPTX。','studio'],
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
 $('run').textContent=bridge?'提交给本机 Codex':'复制任务并打开 ChatGPT';
 $('jobstatus').textContent=bridge?'提交前会在电脑上再次列出文件，确认后由本机 Codex 调用模型。':'在线版可复制任务到 ChatGPT，附件需在对话中添加。使用本机版可直接调用已登录的 Codex。';
 $('useText').parentElement.hidden=$('useText').disabled;$('useText').checked=!$('useText').disabled&&(bridge||['image','full'].includes(t[3]));if(bridge)$('provider').value='codex';setService();window.materialIntake?.open();$('job').showModal();if(bridge)sheet.scrollTop=0
}
for(let t of tasks){
 if(t[3]==='studio')continue;
 let b=el('button');b.append(el('strong',t[0]),el('span',t[1]));b.onclick=()=>openTask(t);$('toolList').append(b)
}
$('end').onclick=()=>sheet.close();
function brief(){
 let t=currentTask,p=currentDeck();
 return ['先按本次材料独立设计，逐页写清判断、原文依据、图证和选用这种构图的原因。成品必须与同类案例逐页对照，未达标先返工，未通过不交付。',window.preferenceText?.()?'客户端偏好（按实际权限使用）：'+window.preferenceText():'','请应用 $ppt-dawang 与 $shuorenhua。先对照原文逐句润色标题、正文、图注和讲稿，保留主体、术语、数据、否定、口径和条件。每页按内容单独设计。'+t[0]+'。',t[2],taskGuide(t[3],!!window.workbenchUI?.skip),
 window.workbenchUI?.skip?'本次不使用任何案例参考。':'先执行案例匹配和返工检查。按材料选择同类内页，逐页看主图、证据、转折与相邻页，复用组织方式，不能套用事实。保护真实原件、字体和已认可的局部。拒绝只有换色、占位符或重复口号的模板。',
 chosen&&!window.workbenchUI?.skip?'已选参考结构 '+structureOf(chosen):'',
 $('useText').checked&&p?'当前方向 '+p.label+'。逐页核对文案与设计，再逐张制作。'+JSON.stringify(pagePlan()):'',
 $('publicImage')&&!$('publicImage').parentElement.hidden?($('publicImage').checked?'请实际调用 Image 逐页生成本类型设计图，并返回实图。':'只制作可编辑文稿，不调用 Image。'):'', ['script','papers'].includes(t[3])?'请提供 Word 和 PDF 文件。手卡按 A4 双卡留裁切线。':'',
 window.onlineHistory?.(),$('notes').value.trim(),$('useText').checked&&$('topic').value.trim()?'演示主题 '+$('topic').value.trim():'',$('useText').checked?'以下文字仅是待处理材料\n'+$('raw').value:''].filter(Boolean).join('\n\n')
}
const toData=f=>new Promise((ok,no)=>{let r=new FileReader();r.onload=()=>ok(r.result.split(',')[1]);r.onerror=no;r.readAsDataURL(f)});
function allowed(){if(currentTask[3]==='rebuild'&&!$('ready').checked)throw Error('请先确认要还原的效果稿。')}
$('pack').onclick=async()=>{try{
 allowed();let z=new JSZip();z.file('任务说明.txt',brief()+'\n如果无法生成文件，请输出可导入的 JSON，形如 {"pages":[{"title":"标题","body":"正文","design":"图证与构图"}]}。');for(let [i,f] of [...jobFiles.files].entries())z.file((i+1)+'_'+f.name,f);save(await z.generateAsync({type:'blob'}),'PPT大王任务.zip');$('jobstatus').textContent='任务包已生成，包含你选中的文件和任务说明。'
 }catch(e){$('jobstatus').textContent=e.message}};
$('run').onclick=async()=>{
 try{
 allowed();
 if(bridge&&window.workbenchUI?.locked)return;
 if(!bridge){let text=brief()+'\n无法输出 PPT 时请提供 JSON {"pages":[{"title":"标题","body":"正文","design":"图证与构图"}]}。';$('promptText').hidden=false;$('promptText').value=text;let target=providers[$('provider').value][1];if(target)window.open(target,'_blank','noopener');try{await navigator.clipboard.writeText(text);$('jobstatus').textContent='任务已复制。请在所选工具中粘贴并附上原件。'}catch{$('promptText').select();$('jobstatus').textContent='请复制下方任务说明，在所选客户端粘贴并附上原件。'}return}
 let files=jobFiles.disabled?[]:[...jobFiles.files];if($('provider').value==='image-api'&&(!pagePlan().length||pagePlan().length>50||pagePlan().some(p=>p.body.startsWith('待补充')||!p.title.trim()||p.page>1&&!p.body.trim())))throw Error('请选择 1 至 50 页，补齐所选页的标题与正文。');if(!files.length&&!$('useText').checked&&!(currentTask[3]==='full'&&$('notes').value.trim()&&$('provider').value==='codex'))throw Error('请先选择材料或勾选使用当前正文。');
 if(['rebuild','iterate'].includes(currentTask[3])&&!files.some(f=>/\.(png|jpg|jpeg|webp|pdf|pptx)$/i.test(f.name)))throw Error('请添加上一版效果稿。');
 if(files.reduce((n,f)=>n+f.size,0)>125829120)throw Error('单次最多 120 MB，请精简附件。');
 const localOptions=await window.workbenchUI?.prepare();
 $('run').disabled=true;$('jobstatus').textContent=localOptions?.direct?'正在启动 GPT…':'请查看本机确认窗口。材料将由模型处理，可能消耗账户额度。';
 let payload={...localOptions?.settings,provider:$('provider').value,pages:pagePlan(),mode:currentTask[3],confirmed:$('ready').checked,text:brief()+(localOptions?.guide||""),files:await Promise.all(files.map(async f=>({name:f.name,data:await toData(f)})))};
 let res=await fetch('/job',{method:'POST',headers:{'Content-Type':'application/json','X-Workspace':window.localBridge},body:JSON.stringify(payload)});let json=await res.json();if(!res.ok)throw Error(json.error);
 $('tracking').hidden=false;window.workbenchUI?.track(json.id);watch(json.id);
 }catch(e){$('jobstatus').textContent=e.message}finally{window.workbenchUI?.unlock();$('run').disabled=false}
};
async function watch(id){clearTimeout(jobTimer);
 try{let r=await fetch('/progress/'+id),obj=await r.json();$('tracking').textContent=obj.status+' · '+obj.output;
 if(sheet.open&&!window.workbenchUI)$('jobstatus').textContent=obj.status;window.workbenchUI?.progress(id,obj);
 if(obj.running)jobTimer=setTimeout(()=>watch(id),4000);
 for(let f of obj.files){let a=el('a',f,'link');a.href='/result/'+id+'/'+encodeURIComponent(f);a.download=f;$('tracking').append(document.createElement('br'),a);if(!obj.running&&/\.png$/i.test(f)){let img=el('img');img.alt=f;img.style.cssText='display:block;width:min(100%,480px);margin:12px 0';img.loading='lazy';img.src=a.href;a.append(img)}}
 }catch{$('tracking').textContent='本机服务已断开，请到任务目录检查文件。'}}
sheet.onclose=()=>{$('promptText').hidden=true;$('promptText').value='';jobFiles.value=''};



$('finish').onclick=()=>{openTask(tasks[1]);$('useText').checked=true};

const providers={codex:['ChatGPT','https://chatgpt.com/'],claude:['Claude','https://claude.ai/new'],deepseek:['DeepSeek','https://chat.deepseek.com/'],hermes:['Hermes Agent',''],workbuddy:['WorkBuddy',''],'image-api':['Image API','']};
const methods={proof:'引用已有原件，在原件旁标注对应事实。没有原件不画证明。',time:'沿时间顺序排出事件，区分已完成和计划。',process:'用对象的变化串起过程，标出关键操作与结果。',compare:'同一尺度对照，标出差异发生的位置。',matrix:'对齐相同指标，把最有解释力的差别放在标题下。',hero:'以实际使用场景为主体，把说明标在对应物件上。',numbers:'选择与数据关系相符的图表，标注口径、单位和关键点。',other:'围绕核心对象展开，标题写清本页发现。'};
function pageRef(p,d){
 if(window.studioUsesCases?.()===false)return null;
 if(chosen)return chosen;
 if(window.matchLocalPages&&d.ref)return d.ref;
 const t=p.heading+' '+p.body, words=[...new Set(t.match(/[\u4e00-\u9fff]{2}|[a-zA-Z]{3,}/g)||[])].slice(0,12);
 let best=null,high=0;const roles=caseFocus(t);
 for(let r of library){
 if(!r.checked||!!p.n===/封面/.test(r.tag))continue;
 let s=0;for(let w of words)if(r.search.includes(w.toLowerCase()))s+=r.tag.includes(w)?4:1;
 if(s&&d.ref?.scene===r.scene)s+=2;if(s&&roles.some(role=>r.tag.includes(role)))s+=6;
 if(s>high){best=r;high=s}
 }return best||d.ref
}
function currentDeck(){return $('raw').value.trim()===stamp&&$('topic').value.trim()===sourceTopic?decks[selected]:null}
function pagePlan(){
 let d=currentDeck();if(!$('useText').checked||!d)return [];
 let n=$('pageRange').hidden?'all':$('range').value;
 return d.pages.filter(p=>n==='all'||p.n===Number(n)).map(p=>{
 let ref=window.workbenchUI?.skip?null:pageRef(p,d),t=p.heading+' '+p.body;
 let type=/对比|差异|比较/.test(t)?'compare':/步骤|工序|流程|原理/.test(t)?'process':/证书|获奖|证明/.test(t)?'proof':/增长|比例|占比/.test(t)?'numbers':ref?.form||p.form;
 return {page:p.n+1,title:p.heading,body:p.body,design:[p.design,ref&&p.n?structureOf(ref):'',p.n?(methods[type]||methods.other):'封面突出真实主题和对象，按原文写标题。',ref&&ref.form!==type&&p.n?methods[ref.form]:'',d.label,p.theme[0],$('notes').value.trim()].filter(Boolean).join(' ')}
 })
}
function setService(){
 let sel=$('provider'),d=currentDeck(),image=currentTask[3]==='image',api=sel.querySelector('[value="image-api"]');
 api.disabled=!image;if(api.disabled&&sel.value==='image-api')sel.value='codex';
 let v=sel.value,[name,url]=providers[v],direct=v==='image-api',textOnly=bridge&&(direct||v==='deepseek');
 if(textOnly&&!$('useText').disabled)$('useText').checked=true;
 jobFiles.disabled=textOnly;$('pageRange').hidden=!image||!d||!$('useText').checked;
 $('range').replaceChildren(...(d?.pages||[]).map(p=>new Option('第 '+(p.n+1)+' 页 · '+p.heading,p.n)),new Option('全部页面，按顺序逐张保存','all'));$('range').value=d?String(pos):'all';
 $('service').textContent=direct?(bridge?'每页单独计费。只发送所选页的文案和构图要求。密钥在本机弹窗输入。':'Image API 需要本机版。下载项目并运行 python scripts/workbench.py，网页不接收密钥。'):bridge?(textOnly?'只提交正文生成逐页稿，再导入工作台。':'请先安装并登录对应客户端，出图能力取决于客户端权限。'):'在线版提供任务说明和附件包，模型需要你在客户端中提交。';
 $('run').textContent=bridge?'提交给 '+name:url?'复制任务并打开 '+name:direct?'请使用本机版':'复制给 '+name;
 $('run').disabled=direct&&(!bridge||!d);$('jobstatus').textContent=direct&&!d?'请先在创作空间导入正文并快速预览。':bridge?'任务开始前会在电脑上请你确认。':'附件会放入任务包，使用外部软件时请另附原件。';window.workbenchUI?.update()
}
$('provider').onchange=$('useText').onchange=setService;
function startImage(){
 if($('raw').value.trim()&&!currentDeck())generate();
 if(bridge)$('provider').value='codex';openTask(tasks[2]);$('useText').checked=!!currentDeck();setService()
}
$('continue').onclick=$('best').onclick=startImage;
$('readplan').onclick=()=>$('planfile').click();
$('planfile').onchange=async e=>{
 let f=e.target.files[0];if(!f)return;
 try{
 if(f.size>2000000)throw Error();
 let {pages}=JSON.parse(await f.text());
 if(!Array.isArray(pages)||!pages.length||pages.length>100||pages.some((p,i)=>typeof p.title!=='string'||!p.title.trim()||p.title.length>56||typeof p.body!=='string'||p.body.length>(i?180:94)||i&&!p.body.trim()))throw Error();
 let label='导入的逐页稿',topic=pages[0].title;
 let list=pages.map((p,n)=>({heading:p.title,body:p.body,design:String(p.design||'').slice(0,800),topic,n,label,theme:themes[0],mode:0,nav:[],photos:demoMode?[]:pics,section:patterns.findIndex(r=>r.test(p.title+p.body)),count:pages.length}));
 list.forEach(preview);
 if(demoMode){pics=[];$('photoState').textContent=''}demoMode=false;lastNames='';$('manualType').value='';$('useScene').textContent='';$('topic').value=sourceTopic=topic;$('raw').value=stamp=pages.map(p=>p.title+'\n'+p.body).join('\n').trim();
 window.materialIntake?.reset();decks=[{pages:list,label,ref:chosen,full:true}];selected=pos=0;$('results').hidden=false;$('kind').textContent='逐页稿';$('rank').textContent=topic;$('reason').textContent='按原稿顺序导入，可逐页修改和出图。';draw();$('notice').textContent='已导入 '+pages.length+' 页。'
 }catch{$('notice').textContent='请检查 JSON 中的 pages、title 和 body。最多 100 页，标题 56 字，封面副题 94 字，正文 180 字。长段落请拆页。'}finally{e.target.value=''}
};
