'use strict';
const frequency=new Map();
let library=[],chosen=null,folder=null,viewURL='',pool=[],limit=12,active=null;
const clean=x=>String(x||'').replace(/https?:\S+|公众号|微信|网站|原帖|网页|[a-z0-9._-]+\.(com|cn|net|org)\b/gi,'').slice(0,56);
function table(txt){
 let [names,...rows]=txt.replace(/^\uFEFF/,'').trimEnd().split(/\r?\n/),keys=names.split('\t');
 return rows.map(line=>Object.fromEntries(line.split('\t').map((x,i)=>[keys[i],x])))
}
function parseIndex(text,path=''){
 if(/^[\s\ufeff]*[\[{]/.test(text)){let a=JSON.parse(text.replace(/^\ufeff/,''));return (a.cases||a).map(x=>({kind:x.material,scene:x.scene,tag:x.tag||'内容页',layout:x.layout,search:[x.title,x.body,x.content].join(' ')}))}
 return table(text).map(r=>({kind:r.材料类型||r.材料类型预分类||'PPT',scene:r.使用场景||r.场景预分类,tag:r.页型||'内容页',layout:r.布局与证据||'',search:[r.标题,r.图内主题,r.案例,r.页面内容,r.检索正文].join(' '),pic:r.页图?path+r.页图:'',checked:!!r.覆盖状态&&/page-(type-)?index/.test(path+' '+(text.slice(0,160).includes('图内主题')?'page-index':''))}))
}
function styleFor(s){
 return /左|两侧|并排|双栏|对照/.test(s)?1:/下方|上下|通栏|横向|上半/.test(s)?2:0
}
function nameOf(r){return r.pic?.startsWith('sample/')?'公开案例 '+r.scene:r.pic?.startsWith('own/')?'个人案例 '+r.tag:'本地案例 '+String(r.id).padStart(5,'0')}
let browseType='';
function guessDirection(scene,text){
 const q=scene+' '+String(text||'').slice(0,80);
 if(/竞赛|挑战杯|职规赛|大赛|职业规划|技能赛|创新创业/.test(q))return 'contest';
 if(/科研|研究生|学术|科技奖励|基金|职称|答辩|课题|实验室|论文/.test(q))return 'research';
 if(/设计|工艺|美术|工坊|画册|包装|品牌|版式|非遗/.test(q))return 'design';
 return ''
}
function mount(items){
 let seen=new Set();frequency.clear();library=[];chosen=null;
 for(let x of items){if(!x||typeof x!=='object')continue;
 let {kind,scene,tag,layout,search,pic,checked}=x;let form=x.form||(/流程|工序|链条|路径/.test(layout)?'process':/对照|并列|三栏|证书/.test(layout)?'matrix':'hero');kind=clean(kind)||'综合';scene=clean(scene)||'通用';tag=clean(tag)||'内容页';
 if(pic&&seen.has(pic)&&!checked)continue;if(pic)seen.add(pic);
 if(/广告|引流|装饰|图标|二维码|页眉|头像/.test(tag))continue;
 if(checked)for(const k of new Set((String(search||'').toLowerCase().match(/[\u4e00-\u9fff]{2,}|[a-z]{3,}/g)||[]).flatMap(s=>/^[a-z]/.test(s)?[s]:Array.from({length:s.length-1},(_,i)=>s.slice(i,i+2)))))frequency.set(k,1+(frequency.get(k)||0));
 library.push({topic:x.topic||kind,detail:x.detail||tag,lane:x.lane??guessDirection(scene,search),project:x.project||scene,caption:x.caption||"",layout,follow:referenceStep(x.nextTask||''),id:library.length+1,kind,scene,tag,form,mode:styleFor(layout),hue:String(layout||'').match(/#[0-9a-f]{6}/i)?.[0],checked,pic,search:[x.topic,x.detail,kind,scene,x.project,x.caption,tag,search,layout].join(' ').toLowerCase()})
 }
 for(let [k,f,t] of [['category','kind','全部材料'],['scene','scene','全部场景']]){
 let options=[...new Set(library.flatMap(r=>r[f].split(' / ')))].sort();$(k).replaceChildren(new Option(t,''),...options.map(v=>new Option(v,v)))}
 $('browser').hidden=!library.length;$('forget').hidden=!library.length;$('state').textContent=library.length?'已连接案例库 · '+library.length.toLocaleString()+' 条检索记录。输入一句话或选择筛选条件查找案例。':'当前没有连接案例库，可使用内置方法。';
 searched=$('query').value='';browseAll=true;window.browseLane('');window.workbenchUI?.update();if(typeof refresh==='function')refresh()
}
let searched='',browseAll=true;
// Match the requested part of a slide before scoring the subject of the deck.
const pageGoals=[
 [/封面|首页|第一页|开场|扉页/,/封面|开场|扉页/],
 [/目录|章节过渡|过渡页/,/目录|提纲|章节过渡|过渡页/],
 [/致谢|结尾|封底/,/致谢|封底|结束语/],
 [/岗位|职业目标|职业定位|人岗/,/岗位|职业目标|职业定位|人岗|职业认知/],
 [/自我认知|自我分析|个人优势/,/自我认知|自我分析|自我评估|个人优势/],
 [/成长|行动计划|职业路径/,/成长路径|成长历程|发展路径|行动计划|成长行动|成长规划/],
 [/技术路线|研究思路|技术路径/,/技术路线|研究思路|技术路径|研究路线|路线图/],
 [/攻关|迭代|研发过程/,/攻关|迭代|研发历程|研发过程|版本演进/],
 [/机理|原理|核心技术|技术创新/,/技术原理|机理|工作原理|技术创新|核心技术|关键技术/],
 [/产业价值|企业合作|落地|应用成效|产业化/,/产业价值|落地|产业化|经济效益|企业合作|应用成效|应用案例/],
 [/调研|访谈|问卷|抽样/,/调研|样本|访谈|问卷|抽样|走访/],
 [/团队|分工|成员|指导老师/,/团队|分工|成员|指导教师|指导老师/],
 [/风险|应对|防范/,/风险|应对措施|应急预案|防控措施|安全保障/],
 [/实验|研究方法|试验|对照组/,/实验|样本|变量|对照组|试验|研究方法/],
 [/数据图|图表|统计分析|结果分析/,/图表|柱状图|折线图|曲线|统计分析|结果分析|回归分析/],
 [/优势对比|竞品|竞争力/,/竞品|竞争力|同类产品|优势对比|竞对/],
 [/预算|经费|财务|盈利|成本/,/经营|财务|预算|经费|成本|收支|盈利/],
 [/痛点|背景|现状|需求/,/痛点|背景|现状|需求/],
 [/造型|材质|工艺|作品细节/,/造型|材质|工艺|细节|纹理|实物/],
 [/交接|协同|衔接|协作|流程/,/交接|协同|衔接|分工|协作|责任划分|上下游|供应链|流程/],
 [/生鲜|运输|配送|发货|物流/,/冷链|物流|供应链|交付|履约|运输|配送/]
];
const featureFocus={
 tech:/原理|技术|攻关|路线|机理/,script:/讲稿|手卡|答辩|路演|过程/,full:/目标|背景|问题|应用/,
 contest:/痛点|竞赛|成果|效益|赛道/,assets:/实物|设备|照片|部件|拆解/,image:/主视觉|现场|实物|海报|效果图/,
 restyle:/母版|风格|版式|设计/,refine:/成果|验证|优化/,part:/放大|标注|细节|对照/,iterate:/比较|改进|对照/,
 rebuild:/结构|分层|图表|流程/,quality:/曲线|刻度|证据|证书/,papers:/经费|计划|表格|申报|画册/
};
function pageIntent(query){
 const target=query.split(/(?:只改|修改|重做|优化|调整|美化|换成|改成|重画|重点看)/).at(-1);
 return pageGoals.filter(([trigger])=>trigger.test(target||query))
}
function rankCases(rows,query,feature='',direction=''){
 if(!query)return rows;
 query=query.trim().toLowerCase().replace(/职规赛|职规大赛/g,'职业规划');
 const id=query.match(/^(?:本地案例\s*)?(\d{5})$/);
 if(id)return rows.filter(r=>r.id===Number(id[1]));
 const words=query.replace(/请帮我|帮我|给我|我想|我需要|有没有|找一[些张套个]|找能|用来|说明|解释|关于|如何|怎么|怎样|展示|呈现|体现|相关|适合|案例|内页|一页|修改|优化|调整|美化|页面|这张|的|找|哪种|可以|处理|各方|需要|进行/g,' ').match(/[\u4e00-\u9fff]+|[a-z0-9]+/g)||[];
 const tokens=[...new Set(words.flatMap(w=>w.length>2&&/^[\u4e00-\u9fff]/.test(w)?[w,...Array.from({length:w.length-1},(_,i)=>w.slice(i,i+2))]:[w]))].filter(k=>k.length>1||words.length===1).slice(0,40);
 const goals=pageIntent(query),opening=goals.some(g=>pageGoals.indexOf(g)<3);
 const focus=featureFocus[feature],result=[];
 for(const r of rows){
   if(direction&&r.lane!==direction)continue;
   const headline=[r.tag,r.detail,r.caption,r.layout].join(' ').toLowerCase();
   const body=r.search.replace(/职规赛|职规大赛/g,'职业规划');
   if(query.includes('职业规划')&&!/职业规划|职业生涯/.test(body))continue;
   const major=goals.filter(([,re])=>re.test(headline)).length;
   const hits=goals.filter(([,re])=>re.test(body)).length;
   if(goals.length&&!hits||opening&&!major&&!r.entry)continue;
   if(!opening&&/封面|致谢|封底|目录|过渡页/.test(r.tag)&&(/内页/.test(query)||goals.length||feature))continue;
   let score=body.includes(query)?72:0;
   for(const k of tokens)if(body.includes(k)){
     const specificity=Math.min(4,Math.log(1+rows.length/(1+(frequency.get(k)||0))));
     score+=Math.min(24,3*k.length+specificity)+(headline.includes(k)?9:0)
   }
   if(!score&&!hits)continue;
   const task=focus?.test(headline)?31:focus?.test(body)?12:0;
   result.push([r,score+major*65+hits*30+task+(r.pic?5:0)+(r.checked?5:0)])
 }
 return result.sort((a,b)=>b[1]-a[1]).map(x=>x[0])
}
function distinctPages(rows,limit=3){
 const out=[],seen=new Set();
 for(const r of rows){
   if(!r.pic||seen.has(r.pic))continue;
   seen.add(r.pic);out.push(r);if(out.length>=limit)break
 }
 return out
}


const directionTray=el('div',null,'caseDirections');directionTray.setAttribute('aria-label','按用途浏览');
$('category').before(Object.assign(el('select'),{id:'caseProject'}));$('category').after($('caseProject'));
$('caseProject').setAttribute('aria-label','具体赛事或项目');
$('category').parentNode.before(directionTray);
for(const [k,title] of [['','全部'],['contest','竞赛答辩'],['research','科研学术'],['design','设计展示'],['other','待核实']]){
 const b=el('button',title);b.dataset.lane=k;b.onclick=()=>window.browseLane(k);directionTray.append(b)
}
const facets=el('div',null,'caseFacets');
for(const [id,title] of [['caseTopic','应用分类'],['caseDetail','细分内容']]){
 const label=el('label',title),field=el('select');field.id=id;label.append(field);facets.append(label)
}
directionTray.after(facets);
function syncFilters(changed){
 let list=library.filter(r=>!browseType||(r.lane||'other')===browseType),reset=!changed;
 for(const b of directionTray.children)b.setAttribute('aria-pressed',String(b.dataset.lane===browseType));
 for(const [key,attr,title] of [['caseTopic','topic','全部应用分类'],['caseDetail','detail','全部细分内容'],['category','kind','全部材料'],['caseProject','project',browseType==='contest'?'全部赛事':browseType==='design'?'全部设计主题':'全部项目'],['scene','scene','全部场景']]){
   const elem=$(key);
   if(reset){const values=[...new Set(list.map(r=>r[attr]).filter(Boolean))].sort();elem.replaceChildren(new Option(title,''),...values.map(v=>new Option(v,v)))}
   if(elem.value)list=list.filter(r=>r[attr]===elem.value);
   if(changed===key)reset=true
 }
}
window.browseLane=k=>{browseType=k;syncFilters('');browseAll=true;filterRows()};
function filterRows(){
 const project=$('caseProject').value;
 const kind=$('category').value,scene=$('scene').value,photo=$('withPic').checked;
 const topic=$('caseTopic').value,detail=$('caseDetail').value;
 const active=topic||detail||searched||kind||scene||photo||browseAll||browseType||project;
 pool=active?rankCases(library.filter(r=>(!topic||r.topic===topic)&&(!detail||r.detail===detail)&&(!browseType||(r.lane||"other")===browseType)&&(!project||r.project===project)&&(!photo||r.pic)&&(!kind||r.kind===kind)&&(!scene||r.scene===scene)),searched,window.currentFeature?.()):[];
 limit=12;showRows()
}
function findCases(){
 searched=$('query').value.trim().toLowerCase();browseAll=!searched&&!$('category').value&&!$('scene').value&&!$('withPic').checked;filterRows()
}
$('findCases').onclick=findCases;
$('query').onkeydown=e=>{if(e.key==='Enter'&&!e.isComposing){e.preventDefault();findCases()}};
$('query').oninput=()=>{if(!$('query').value.trim())findCases()};
let view='grid',epoch=0,thumbs=[],gallerySet=[];
try{view=localStorage.getItem('case-view')||'grid'}catch{}
if(!['grid','large','list'].includes(view))view='grid';
$('count').insertAdjacentHTML('beforebegin','<div id="viewTools"><div id="viewModes" role="group" aria-label="案例查看方式"><button data-view="grid">缩略图</button><button data-view="large">大图</button><button data-view="list">列表</button></div><label class="tick"><input type="checkbox" id="withPic">只看有图的案例</label></div>');
const browse=el('button','浏览全部','link');browse.id='browseAll';
$('viewTools').append(browse);
browse.onclick=()=>{browseAll=!browseAll;browseType='';syncFilters('');searched=$('query').value=$('category').value=$('scene').value='';$('withPic').checked=false;filterRows()};
$('withPic').onchange=findCases;
for(const b of $('viewModes').children)b.onclick=()=>{view=b.dataset.view;try{localStorage.setItem('case-view',view)}catch{}showRows()};
function showRows(){
 let token=++epoch;thumbs.forEach(s=>URL.revokeObjectURL(s));thumbs=[];
 browse.textContent=browseAll?'收起全部':'浏览全部';
 $('count').textContent=pool.length?'找到 '+pool.length.toLocaleString()+' 条记录':searched||browseType||$('caseProject').value||$('category').value||$('scene').value||$('withPic').checked?'没有找到相符的案例，请换个说法或调整筛选条件。':'';$('rows').replaceChildren();$('more').hidden=pool.length<=limit;
 $('rows').dataset.mode=view;
 for(const b of $('viewModes').children)b.setAttribute('aria-pressed',b.dataset.view===view);
 for(let r of pool.slice(0,limit)){
 const b=el('button'),box=el('div',null,'casePhoto'),info=el('div',null,'caseInfo');
 info.append(el('strong',nameOf(r)+' · '+r.tag),el('span',r.topic+' · '+r.detail+' · '+r.project+' · '+r.scene+' · '+(r.checked?'已审阅':'索引参考')));
 b.append(box,info);b.onclick=()=>inspect(r);$('rows').append(b);
 if(!r.pic){box.textContent=r.kind+' · 文字';continue}
 const img=el('img');img.alt=nameOf(r);img.loading='lazy';img.decoding='async';
 const missing=()=>{box.textContent='结构参考'};
 img.onerror=missing;box.append(img);
 if(isHosted(r))img.src=caseURL(r);else if(window.localBridge&&/^[a-f0-9]{24}$/.test(r.pic))img.src='/photo/'+r.pic;
 else if(folder)fileAt(folder,r.pic).then(f=>{if(epoch!==token)return;let u=URL.createObjectURL(f);thumbs.push(u);img.src=u}).catch(missing);
 else if(location.protocol==='file:'&&window.ownLibrary&&/^(local-material-library|2026-12-13-wechat-ppt)\//.test(r.pic)&&!r.pic.includes('..'))img.src='../'+r.pic.split('/').map(encodeURIComponent).join('/');
 else missing()
 }
}
$('picture').insertAdjacentHTML('afterend','<div id="browseNav"><button id="backPic">← 上一张</button><button id="zoomPic">放大查看</button><button id="nextPic">下一张 →</button></div>');
function movePic(delta){
 let n=gallerySet.indexOf(active);if(n<0||gallerySet.length<2)return;
 inspect(gallerySet[(n+delta+gallerySet.length)%gallerySet.length],gallerySet)
}
$('backPic').onclick=()=>movePic(-1);$('nextPic').onclick=()=>movePic(1);
$('ref').addEventListener('keydown',e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();movePic(e.key==='ArrowLeft'?-1:1)}});
$('zoomPic').onclick=()=>{$('zoomPic').textContent=$('ref').classList.toggle('zoomed')?'还原大小':'放大查看'};
$('picture').onclick=()=>$('zoomPic').click();

for(let k of ['caseTopic','caseDetail','category','caseProject','scene'])$(k).onchange=()=>{syncFilters(k);findCases()};

$('more').onclick=()=>{limit+=12;showRows()};
async function fileAt(root,path){
 let parts=path.replace(/\\/g,'/').split('/');if(parts.some(k=>!k||k==='.'||k==='..'||k.includes(':')))throw Error();
 let tail=parts.pop();for(let k of parts)root=await root.getDirectoryHandle(k);return (await root.getFileHandle(tail)).getFile()
}
const forms=['先看现场，再解释细节','左右对照，标题与论据分区','上方标题，下方展开证据'];
async function inspect(r,group=pool){
 gallerySet=group;$('browseNav').hidden=group.length<2&&!r.pic;$('zoomPic').hidden=!r.pic;
 if(viewURL){URL.revokeObjectURL(viewURL);viewURL=''}
 if(!r)return;active=r;$('refname').textContent=nameOf(r)+' · '+r.tag;$('detail').textContent=r.kind+' · '+r.scene+' · '+structureOf(r);$('picture').replaceChildren();if(!$('ref').open)$('ref').showModal();
 try{
 if(!r.pic||(!isHosted(r)&&!window.localBridge&&!/\.(png|webp|jpe?g|gif)$/i.test(r.pic)))throw Error();
 let img=el('img');img.alt='本地参考页';
 if(isHosted(r))img.src=caseURL(r);else if(window.localBridge&&/^[a-f0-9]{24}$/.test(r.pic))img.src='/photo/'+r.pic;else if(folder){let f=await fileAt(folder,r.pic);if(active!==r)return;img.src=viewURL=URL.createObjectURL(f)}
 else if(location.protocol==='file:'&&window.ownLibrary&&/^(local-material-library|2026-12-13-wechat-ppt)\//.test(r.pic)&&!r.pic.includes('..'))img.src='../'+r.pic.split('/').map(encodeURIComponent).join('/');
 else throw Error();
 img.onerror=()=>{$('picture').textContent='本页只显示结构参考。'};$('picture').append(img)
 }catch{$('picture').textContent='已读取结构索引。连接含图片的文件夹可查看对应原图。'}
}
$('close').onclick=()=>$('ref').close();$('ref').addEventListener('close',()=>{$('ref').classList.remove('zoomed');$('zoomPic').textContent='放大查看';active=null;if(viewURL)URL.revokeObjectURL(viewURL);viewURL='';$('picture').replaceChildren()});
$('apply').onclick=()=>{chosen=active;$('ref').close();$('state').textContent='已选 '+nameOf(chosen)+' · '+forms[chosen.mode];window.workbenchUI?.update()};
async function remember(v){
 let req=indexedDB.open('ppt-dawang-handles',1);req.onupgradeneeded=()=>req.result.createObjectStore('local');
 return new Promise((resolve,reject)=>{req.onerror=reject;req.onsuccess=()=>{let d=req.result,t=d.transaction('local','readwrite'),s=t.objectStore('local'),q=v===undefined?s.get('folder'):v?s.put(v,'folder'):s.delete('folder');t.oncomplete=()=>{resolve(q.result);d.close()};t.onabort=reject}})
}
async function connect(h){
 let rows=[];$('state').textContent='正在读取本地索引…';
 for(let prefix of ['','local-material-library/','2026-12-13-wechat-ppt/']){
 for(let file of ['page-type-index.tsv','同作者网站案例/page-index.tsv','page-index.tsv','candidates.tsv','articles.tsv','同作者网站案例/all-image-index.tsv']){
 try{let f=await fileAt(h,prefix+file);rows.push(...parseIndex(await f.text(),prefix))}catch(e){if(e.name!=='NotFoundError')throw e}
 }}
 if(!rows.length)throw Error('请选择包含索引的案例库文件夹，普通资料夹请先按下方指南建库。');
 folder=h;mount(rows);$('resume').hidden=true;await remember(h).catch(()=>{})
}
function report(e){if(e.name!=='AbortError')$('state').textContent='未能读取。请在桌面版 Edge 或 Chrome 打开，或使用「选择索引文件」导入 JSON、TSV。'}
$('link').onclick=async()=>{if(window.localBridge&&!library.length){mount(await(await fetch('/index.json')).json());if(library.length)return}if(!window.showDirectoryPicker){$('index').click();return}try{await connect(await showDirectoryPicker({mode:'read'}))}catch(e){report(e)}};
$('import').onclick=()=>$('index').click();
$('index').onchange=async e=>{try{let a=[];for(let f of e.target.files)a.push(...parseIndex(await f.text()));folder=null;await remember(null).catch(()=>{});mount(a)}catch(e){report(e)}e.target.value=''};
$('forget').onclick=async()=>{folder=null;mount([]);$('resume').hidden=true;await remember(null).catch(()=>{})};
let libraryReady=Promise.resolve();
if(window.localBridge){$('state').textContent='正在接入本机案例库…';libraryReady=fetch('/index.json').then(r=>r.json()).then(a=>mount(a)).catch(report)}else if(location.protocol==='file:'&&window.ownLibrary)mount(window.ownLibrary);
else remember().then(async h=>{if(!h)return;if(await h.queryPermission({mode:'read'})==='granted')return connect(h);$('resume').hidden=false;$('resume').onclick=async()=>{try{if(await h.requestPermission({mode:'read'})==='granted')await connect(h)}catch(e){report(e)}}}).catch(()=>{});

function isHosted(r){return /^(sample|own)\//.test(r.pic)}
function caseURL(r){
 if(/^sample\/(weave|field|ocean)[1-4]\.jpg$/.test(r.pic)||/^sample\/sample-(cover|case|detail)\d{2}\.jpg$/.test(r.pic))return r.pic.slice(7);
 if(/^own\//.test(r.pic))return window.cloud?.pics.get(r.pic)||'';
 return '/photo/'+r.pic
}
async function caseFile(r){
 if(folder&&!isHosted(r))return fileAt(folder,r.pic);
 const res=await fetch(caseURL(r));if(!res.ok)throw Error('未能读取参考图，请重新选择。');return res.blob()
}
async function showReference(img,r){
 if(!r.pic)return;
 if(isHosted(r)||!folder){img.src=caseURL(r);return}
 try{let url=URL.createObjectURL(await caseFile(r));img.onload=img.onerror=()=>URL.revokeObjectURL(url);img.src=url}catch{img.alt='请重新连接文件夹'}
}
