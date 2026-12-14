'use strict';
(()=>{
 if(!window.localBridge)return;
 const taskLabels={full:'制作 PPT',image:'生成效果图',iterate:'修改效果图',rebuild:'还原可编辑 PPT',tech:'设计技术页',refine:'精修原稿',restyle:'更换模板',part:'重做指定页面',contest:'调整竞赛叙事',assets:'制作独立素材',script:'生成讲稿与手卡',quality:'检查图片质量',papers:'制作配套材料'};
 const levels={none:'关闭',minimal:'极低',low:'低',medium:'中',high:'高',xhigh:'很高',max:'最高',ultra:'超高',persistent:'持续思考'};
 const mountBefore=(node,html)=>node.insertAdjacentHTML('beforebegin',html);
 const pref='ppt-dawang.gpt.v1';
 let config={models:{}},matches=[],files=[],locked=false,revision=0,timer,runId='';
 const cache=new WeakMap();
 const account={chatgpt:'ChatGPT 已登录','signed-in':'已登录','signed-out':'请先登录 Codex',missing:'未找到 Codex',unknown:'未能确认登录状态'};
 $('provider').hidden=true;sheet.querySelector('label[for=provider]').hidden=true;
 $('service').hidden=true;$('pack').hidden=true;
 $('flowBrand').textContent='本机工作台';
 $('best').textContent='制作 PPT';$('best').onclick=()=>openTask(tasks[1]);
 $('continue').textContent='设计效果图';
 $('finish').textContent='制作完整 PPT';
 $('tools').querySelector('.hint').remove();$('photoBtn').hidden=true;$('readplan').hidden=true;
 const how=$('guide').querySelector('details');
 how.querySelector('summary').textContent='怎样选择客户端或 API？';
 how.querySelector('p').textContent='在「模型设置」顶部选择「GPT 客户端」调整模型和思考程度，各功能沿用这套偏好。使用自己的密钥时，点「API 接入」添加模型，再到快速创作中写逐页稿或生成当前页。';
 mountBefore($('toolList'),'<div id="connection"><span id="gptAccount">正在核对登录状态</span><a id="localCount" href="#library">正在读取案例库</a></div>');
 $('globalDefaults').insertAdjacentHTML('beforeend','<div id="modelFields"><label>对话模型<select id="gptModel" aria-label="对话模型"><option value="">跟随本机设置</option></select></label><label>思考程度<select id="gptEffort" aria-label="思考程度"><option value="">跟随本机设置</option></select></label><label>响应速度<select id="gptSpeed" aria-label="响应速度"><option value="">跟随本机设置</option></select></label><p class="hint">速度档位按本机模型目录显示。快速模式可能增加额度消耗。</p></div>');
 const model=$('gptModel'),effort=$('gptEffort');
 const selected=()=>({model:model.value,effort:effort.value,speed:$('gptSpeed').value});
 function persist(){window.modelSummary();try{localStorage.setItem(pref,JSON.stringify(selected()))}catch{}}
 function refreshLevels(initial,speed){
   const item=config.models[model.value],opts=item?.levels||[];
   const current=opts.includes(initial)?initial:item?.default||'';
   effort.replaceChildren(new Option(item?'模型默认':'跟随本机设置',''),...opts.map(x=>new Option(levels[x]||x,x)));
   const tier=$('gptSpeed');
   tier.replaceChildren(new Option('跟随本机设置',''),new Option('标准','default'));
   if(item?.fast)tier.add(new Option('快速 '+item.fast,'priority'));
   tier.disabled=!item;tier.value=item&&speed==='priority'&&item.fast?'priority':item&&speed==='default'?'default':'';
   effort.value=current;effort.disabled=!opts.length;
 }
 model.onchange=()=>{refreshLevels(effort.value);persist()};effort.onchange=$('gptSpeed').onchange=persist;
 const ready=fetch('/settings.json',{headers:{'X-Workspace':window.localBridge}}).then(async r=>{
   if(!r.ok)throw Error();config=await r.json();
   $('gptAccount').textContent=account[config.login]||account.unknown;
   let saved;try{saved=JSON.parse(localStorage.getItem(pref))}catch{}
   for(let name of Object.keys(config.models))model.add(new Option(name.replace(/^gpt-/,'GPT-').replace(/-([a-z])([a-z]*)$/,(s,a,b)=>' '+a.toUpperCase()+b),name));
   model.value=saved&&(saved.model===''||Object.hasOwn(config.models,saved.model))?saved.model:config.model||'';
   refreshLevels(saved?.model===model.value?saved.effort:config.effort,saved?.model===model.value?saved.speed:config.speed);window.modelSummary();
   if(!Object.keys(config.models).length)$('gptAccount').textContent+=' · 暂无本机模型目录，使用默认设置';
 }).catch(()=>{$('gptAccount').textContent='无法读取模型目录，将按本机默认设置运行'});
 $('caseUse').after(el('div'));const cards=$('caseUse').nextElementSibling;cards.id='jobRefs';
 $('notes').after($('caseUse'),cards);
 mountBefore($('caseUse'),'<div id="referenceMode"><label class="tick"><input type="checkbox" id="noCases">本次不参考案例</label><button type="button" id="releasePick" hidden>取消选择</button></div>');
 $('state').insertAdjacentHTML('afterend','<button type="button" id="clearReference" hidden>取消选择，恢复自动匹配</button>');
 function syncPick(){
   $('clearReference').hidden=!chosen;$('releasePick').hidden=!chosen;if(chosen)$('releasePick').textContent=nameOf(chosen)+' · 取消选择';
   if(chosen)$('state').textContent='已选 '+nameOf(chosen)+' · '+forms[chosen.mode];
 }
 function release(){
   const old=chosen;chosen=null;
   for(const deck of decks)if(deck.ref===old)deck.ref=null;
   $('state').textContent=library.length?'已连接本机 · '+library.length.toLocaleString()+' 条检索记录，已恢复自动匹配。':'未连接案例库';
   syncPick();if(!sheet.open)refresh();queue()
 }
 $('clearReference').onclick=$('releasePick').onclick=release;
 $('noCases').onchange=()=>{$('caseTip').hidden=$('noCases').checked;queue()};
 $('notes').placeholder='例如，面向答辩评委，重点讲清技术原理和验证结果。';
 $('run').parentElement.classList.add('runBar');
 mountBefore($('run'),'<span id="cost">本次任务使用 GPT 额度，参考原图仅在勾选后提供。</span>');
 $('jobstatus').after(el('div'));const downloads=$('jobstatus').nextElementSibling;downloads.id='jobDownloads';
 // Feature examples are previews only. Only a deliberate selection or a material match enters the task.
 const picksReady=fetch('/feature-local.txt').then(r=>r.ok?r.json():{}).catch(()=>({}));
 const themes={
  full:/背景需求|应用转化|成果转化/,image:/实物|主视觉|现场|人物/,iterate:/对比|对照|并排/,
  rebuild:/流程|图表|箭头/,tech:/技术路线|机制|验证证据/,refine:/研究贡献|学术积累/,
  restyle:/教学|研究贡献/,part:/局部|放大|标注/,contest:/竞赛|成果报奖/,
  assets:/设备|实物|照片|人物/,script:/职业规划|过程|时间轴/,quality:/曲线|细节|指标|表格/,papers:/预算|进度|计划/
 };
 function examples(mode,config){
  const shown=[],available=library.filter(r=>r.checked&&/^[a-f0-9]{24}$/.test(r.pic)&&!(/封面|目录|封底/.test(r.tag)));
  for(const item of config[mode]||[]){
   const r=available.find(x=>x.layout===item.layout&&x.search.includes(item.subject.toLowerCase()));
   if(r&&!shown.some(s=>s.r===r))shown.push({r,label:item.label,caption:item.caption})
  }
  if(shown.length<3)for(const r of available){
    if(shown.length===3)break;
    if(/致谢/.test(r.tag)||!themes[mode]?.test(r.search)||shown.some(s=>s.r===r||s.r.layout===r.layout))continue;
    shown.push({r,label:r.tag,caption:r.layout||r.tag})
  }
  if(!shown.length)return false;
  const group=shown.map(x=>x.r);
  for(const {r,label,caption} of shown){
   const card=el('button'),img=el('img');card.type='button';card.dataset.task=mode;card.dataset.number=nameOf(r);
   card.onclick=()=>inspect(r,group);card.title=caption;img.alt=label;img.onerror=()=>card.remove();
   img.src='/photo/'+r.pic;card.append(img,el('b',caption),el('span',label));cards.append(card)
  }
  return true
 }
 function queue(){if($('referenceConsent'))$('referenceConsent').checked=false;clearTimeout(timer);revision++;if(currentTask)timer=setTimeout(()=>match(revision),250)}
 async function match(token){
   const [,config]=await Promise.all([libraryReady,picksReady]);if(token!==revision)return;
   cards.replaceChildren();matches=[];if($('shareRow'))$('shareRow').hidden=true;
   syncPick();
   if($('noCases').checked){$('caseUse').textContent='本次仅使用你的材料。';return}
   if(!library.length){$('caseUse').textContent='未接入案例库，本次按材料设计。';return}
   let text=[$('notes').value,$('useText').checked?$('topic').value+' '+$('raw').value.slice(0,6000):''].join(' ').trim();
   if(files.length)$('caseUse').textContent='正在本机匹配参考页…';
   let indexed=0;
   for(let f of files){
     if(!cache.has(f))cache.set(f,/\.(png|webp|jpe?g)$/i.test(f.name)?Promise.resolve(''):extract(f).then(t=>t.slice(0,2000)).catch(()=>''));
     const t=await cache.get(f);if(token!==revision)return;
     if(t)indexed++;text+=' '+f.name.replace(/\.[^.]+$/,'')+' '+t;
   }
   if(!chosen&&!files.length&&!($('useText').checked&&$('raw').value.trim())){
     $('caseUse').textContent=examples(currentTask[3],config)?'功能示例 · 未参与本次匹配':'已连接本地案例库 · 添加材料后自动匹配内页';return
   }
   matches=chosen?[chosen]:(window.matchLocalPages?.(text,true,currentTask[3])||[]);if(!matches.length){
    const {v,hits}=detect(text),words=[...new Set((text.toLowerCase().match(/[\u4e00-\u9fff]{2,}|[a-z]{3,}/g)||[]).flatMap(word=>/^[a-z]/.test(word)?[word]:Array.from({length:word.length-1},(_,i)=>word.slice(i,i+2))))].filter(w=>!['我们','一个','可以','这个','需要','进行','材料','设计','制作','ppt'].includes(w)).slice(0,32);
    const aim={tech:'process',contest:'proof',quality:'proof',script:'time',papers:'matrix'}[currentTask[3]];
    const roles=caseFocus(text),weighted=words.map(w=>[w,Math.min(14,Math.max(1,Math.round(2.3*Math.log(2803/(2+(frequency.get(w)||0))))))]);let ranked=[];
    for(let r of library){
     if(/封面|标题页|致谢|封底/.test(r.tag))continue;
     let points=0;
     for(let h of hits)if(r.search.includes(h))points+=r.scene.includes(h)?9:4;
     for(let [w,weight] of weighted)if(r.search.includes(w))points+=weight;
     if(!points)continue;
     ranked.push([points+(r.checked?14:0)+(roles.some(t=>r.tag.includes(t))?10:0)+(r.form===aim?4:0)+(r.scene.includes(v[0])?5:0),r]);
    }
    ranked.sort((a,b)=>b[0]-a[0]);
    for(let pass of [0,1])for(let [,r] of ranked){
     if(matches.length===3)break;
     if(matches.some(m=>m===r||(!pass&&m.form===r.form)))continue;
     matches.push(r)
    }
   }
   $('caseUse').textContent=(matches.length?(chosen?'手动参考':'自动匹配 '+matches.length+' 张内页')+' · 点击查看':'未匹配到相关内页，按本次材料设计')+(files.length>indexed?' · 部分文件按文件名匹配':'');
   if(!matches.length&&examples(currentTask[3],config))$('caseUse').textContent='未找到相近材料 · 以下为本机精选，仅供浏览';
   if($('shareRow'))$('shareRow').hidden=!matches.some(r=>r.pic&&/^[a-f0-9]{24}$/.test(r.pic));
   for(let r of matches){
    const card=el('button');card.type='button';card.dataset.task=currentTask[3];card.onclick=()=>inspect(r,matches);
    if(r.pic&&/^[a-f0-9]{24}$/.test(r.pic)){const img=el('img');img.src='/photo/'+r.pic;img.alt='';img.onerror=()=>img.remove();card.append(img)}
    card.append(el('b',r.purpose||r.tag),el('span',nameOf(r)));cards.append(card)
   }
 }
 $('notes').addEventListener('input',queue);
 $('ref').addEventListener('close',()=>{if(sheet.open)queue()});
 const originalApply=$('apply').onclick;
 $('apply').onclick=()=>{if(!sheet.open){originalApply();syncPick();return}chosen=active;$('ref').close();queue()};
 sheet.addEventListener('close',()=>{revision++;files=[];matches=[];runId='';downloads.replaceChildren()});
 function update(){
  $('localCount').textContent=library.length?'本地案例库 · '+library.length.toLocaleString()+' 条':'查看本地案例库';
  syncPick();if(!currentTask)return;
  if(!sheet.open){
    $('noCases').checked=false;$('caseTip').hidden=false;files=[];downloads.replaceChildren();$('fileWarn').textContent='';runId='';
    files=[...jobFiles.files]
  }
  $('jobstatus').textContent='';$('run').textContent=taskLabels[currentTask[3]]||'开始制作';queue()
 }
 function progress(id,obj){
  if(!sheet.open||id!==runId)return;$('jobstatus').textContent=obj.status;
  downloads.replaceChildren();
  for(let f of obj.files){const a=el('a','下载 '+f);a.href='/result/'+id+'/'+encodeURIComponent(f);a.download=f;downloads.append(a)}
 }
 window.workbenchUI={
  localSetup:picksReady,async syncRefs(){clearTimeout(timer);const n=++revision;await match(n);if(n!==revision)throw Error('材料有变化，请重新发送。');return matches.slice()},gptReady:ready,modelOptions:()=>({...selected()}),
  get skip(){return $('noCases').checked},get locked(){return locked},unlock(){locked=false},progress,update,
  changed(list){files=[...list];queue()},
  track(id){runId=id},
  async prepare(){
   locked=true;$('run').disabled=true;$('jobstatus').textContent='正在核对模型和参考页…';
   clearTimeout(timer);const token=++revision;
   await Promise.all([ready,match(token)]);
   if(token!==revision||!sheet.open)throw Error('材料有变化，请核对后再开始。');
   if(['missing','signed-out'].includes(config.login))throw Error(account[config.login]+'，请检查本机客户端。');
   const tips=matches.map(structureOf);
   const guide=$('noCases').checked?'\n本次仅使用用户材料，不检索、不调用案例库，不套用旧案例。':'\n\n本机案例匹配结果，仅用于版式和叙事。只在任务目录中读取已授权的参考图，不准另行获取、转发案例或复制案例到成品中，不要把以下提示印在页面上。\n'+(tips.length?tips.join('\n'):'没有匹配结果，按本次材料组织内容。');
   return {direct:true,settings:{...selected(),skipReference:$('noCases').checked,shareReference:!!$('referenceConsent')?.checked,caseIds:matches.map(r=>r.pic).filter(p=>p&&/^[a-f0-9]{24}$/.test(p)),direct:true,consent:'run-selected-material'},guide}
  }
 };
 $('clear').addEventListener('click',()=>{syncPick()});


 libraryReady.then(update)
})();
