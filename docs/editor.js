'use strict';
document.addEventListener('DOMContentLoaded',()=>{
 const before=(n,s)=>n.insertAdjacentHTML('beforebegin',s);
 const svg=(d,w=22)=>'<svg width="'+w+'" height="'+w+'" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.65" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+d+'"/></svg>';
 
 const gear=svg('M3 6h7m4 0h7M3 18h11m4 0h3M3 12h2m4 0h12 M10 4h4v4h-4zM5 10h4v4H5zM14 16h4v4h-4z',18);
 const curve='<svg class="threads" viewBox="0 0 700 210" preserveAspectRatio="none" aria-hidden="true">'+Array.from({length:37},(_,i)=>'<path fill="none" stroke="currentColor" stroke-width=".75" d="M-5 '+(192+i*2.7)+' C240 '+(192-i*5)+',290 '+(10+i*6)+',470 '+(54+i*3.8)+' S645 '+(40-i*5)+',790 '+(50+i*1.9)+'"/>').join('')+'</svg>';
 const names={full:'制作完整 PPT',image:'设计整页效果图',iterate:'修改效果图',rebuild:'还原可编辑 PPT',tech:'核心技术与攻关历程',refine:'原稿接续精修',restyle:'整套换模板',part:'局部重设计',contest:'竞赛叙事与赛道重排',assets:'独立素材与分层拆件',script:'逐页讲稿与手卡',quality:'图片体检与压缩',papers:'配套材料制作'};
 const shortcuts={full:['答辩 5 分钟','突出技术创新','保留原始图证'],image:['先做 3 页','16:9 宽屏','保留原图'],iterate:['只改标注处','保持构图','交付前后对照'],rebuild:['文字可编辑','拆分素材','保留原比例'],tech:['画清技术原理','标明验证条件','区分实测和推算'],refine:['保留母版','保留字体','只改批注处'],restyle:['沿用样稿配色','先试 3 页','保持原文'],part:['保留页序','仅修改指定页','附前后对照'],contest:['按评分项重排','突出落地证据','保留原始数据'],assets:['透明背景','分层导出','附组合预览'],script:['5 分钟讲稿','按页标时','制作手卡'],quality:['仅检查','压缩副本','保护图表细字'],papers:['撰写策划书','按原表申报','制作产品画册']};
 const labels={full:'从材料中找出主线，按听众关心的问题安排每一页。',image:'先看完整画面，选定方向后再继续制作。',iterate:'圈定要改的地方，保留上一版已确认的细节。',rebuild:'把文字、图形和图片拆开，让每一层都能单独调整。',tech:'用一幅图讲清工作原理，再用一组证据说明效果。',refine:'保留原稿的风格和页序，沿着批注逐处打磨。',restyle:'按参考稿重新设计，用不同类型的内页验证新风格。',part:'选定页码和区域，只改这次指定的地方。',contest:'对照评分要求，把评委最关心的证据放到前面。',assets:'从版面中取出独立图片、图标和标注。',script:'跟着最终页序写讲稿，让翻页和讲述对得上。',quality:'找出影响清晰度的图片，按交付要求控制大小。',papers:'按任务书、策划书、宣传册或申报表的用途组织材料。'};
 const aside=sheet.querySelector('aside'),body=$('taskBody'),modelLine=sheet.querySelector('.engineStatus');
 before(sheet.querySelector('.workGrid'),'<div id="taskBand" class="pageBand">'+curve+'<div class="breadcrumbs"></div><div class="bandLine"><h1></h1><button id="jumpModel">'+gear+'<span></span> ›</button></div><p></p></div>');
 const band=$('taskBand');
 band.querySelector('.breadcrumbs').append($('end'),el('span','/'),$('flowBrand'));
 $('jumpModel').onclick=()=>$('preferences').click();
 const copySummary=()=>{$('jumpModel').querySelector('span').textContent=modelLine.textContent||'模型设置'};
 new MutationObserver(copySummary).observe(modelLine,{childList:true,subtree:true});
 modelLine.hidden=true;$('jobname').hidden=true;
 const taskLabel=body.querySelector('label');
 taskLabel.innerHTML='<i>01</i> 添加材料';
 $('jobDrop').insertAdjacentHTML('afterbegin','<div class="uploadGlyph">'+svg('M3 15v4a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-4M12 16V3M6 9l6-6 6 6',23)+'</div>');
 $('jobDrop').querySelector('b').innerHTML='拖放文件到这里，或 <em>选择文件</em>';
 $('jobDrop').querySelector('span').textContent='PPTX · DOCX · PDF · XLSX · 图片 · 文本　总计 120 MB 以内'.replace('\u3000','  ');
 sheet.querySelector('label[for=notes]').innerHTML='<i>02</i> 制作要求 <span id="noteCount"></span>';
 $('notes').insertAdjacentHTML('afterend','<div id="quickNotes"></div>');
 function count(){$('noteCount').textContent=$('notes').value.length+' 字'}
 $('notes').addEventListener('input',count);
 $('caseTip').append($('resultType'));
 const shot=$('caseTip').querySelector('img');
 aside.insertAdjacentHTML('afterbegin','<div class="lookHead"><strong>设计参考</strong><span id="lookNum"></span></div><button id="mainExample" type="button"><img alt="查看参考内页"><b>'+svg('M4 10V4h6M14 4h6v6M20 14v6h-6M10 20H4v-6',17)+'</b></button><div id="lookCaption"></div>');
 const big=$('mainExample'),photo=big.querySelector('img');
 shot.hidden=true;
 if(bridge)aside.append($('referenceMode'),$('caseUse'),$('jobRefs'));
 else aside.append($('caseUse'));
 aside.append($('caseTip'));
 const principle=el('p','成品逐页对照案例，未达标先返工，未通过不交付。','gateText');
 aside.append(principle);
 if(bridge)$('jobRefs').insertAdjacentHTML('afterend','<label class="tick" id="shareRow" hidden><input type="checkbox" id="referenceConsent">允许 GPT 查看上方匹配的参考图，逐页对照</label>');
 if(!bridge)$('caseUse').hidden=true;
 $('requirements').hidden=true;
 $('service').hidden=true;
 const actions=body.querySelector('.actions');actions.classList.add('craftActions');
 if(!bridge)actions.prepend(el('span','将任务带到所选软件后，请另附原件。','publicHint'));
 sheet.append(actions);
 function feature(){
  const mode=currentTask[3],key=flowMap[mode][1];
  const group=exhibits.findIndex(a=>key.startsWith(a[0]));
  const item=exhibits[group],page=Number(key.at(-1))||0;
  big.hidden=!!$('noCases')?.checked;photo.src=key+'.jpg';
  $('lookNum').textContent=item[2]+'   /   '+pad(page+1);
  $('lookCaption').textContent=page?item[4][page-1][1]:item[3];
  big.onclick=()=>showDeck(group,page);
  let btns=[...($('jobRefs')?.children||[])].filter(b=>b.dataset.task===mode);
  const preview=(b,i)=>{
   const image=b.querySelector('img');if(!image)return;
   photo.src=image.src;$('lookNum').textContent=b.dataset.number||b.querySelector('span').textContent;
   $('lookCaption').textContent=b.querySelector('b').textContent;
   big.onclick=()=>b.click();btns.forEach(x=>x.classList.toggle('currentRef',x===b));
  };
  btns.forEach((b,i)=>{b.onmouseenter=b.onfocus=()=>preview(b,i)});
  const initial=btns.find(b=>b.querySelector('img'));if(initial)preview(initial);
  $('lookCaption').hidden=big.hidden;$('lookNum').hidden=big.hidden;
 }
 if(bridge){
   new MutationObserver(()=>{if(currentTask)feature()}).observe($('jobRefs'),{childList:true});
   $('noCases').addEventListener('change',feature)
 }
 function taskUI(){
  if(bridge)$('referenceConsent').checked=false;const k=currentTask[3];band.querySelector('h1').textContent=names[k];band.querySelector('p').textContent=labels[k];
  $('notes').placeholder='例如，'+currentTask[1]+'。可补充听众、页数、时长或希望保留的内容。';
  $('quickNotes').replaceChildren();count();
  for(let t of shortcuts[k]){
    const b=el('button','＋ '+t);b.type='button';
    b.onclick=()=>{let parts=$('notes').value.split('\n');let on=parts.includes(t);
     $('notes').value=(on?parts.filter(x=>x!==t):[...parts,t]).filter(Boolean).join('\n');b.setAttribute('aria-pressed',!on);b.textContent=(on?'＋ ':'✓ ')+t;
     $('notes').dispatchEvent(new Event('input',{bubbles:true}))};
    $('quickNotes').append(b)
  }
  copySummary();feature()
 }
 let original=sheet.showModal;sheet.showModal=()=>{original();taskUI()};
 if(currentTask&&sheet.open)taskUI();
 $('keepPrefs').textContent='完成设置';
 const pref=$('prefBody');
 before(pref,'<div class="pageBand" id="prefBand">'+curve+'<div class="breadcrumbs"></div><h1>模型设置</h1><p></p></div>');
 $('prefBand').querySelector('.breadcrumbs').append($('backSettings'),el('span','/'),el('span','工作台偏好'));
 $('prefBand').querySelector('p').textContent=bridge?'选好一次，所有制作任务沿用这套设置。':'每个软件单独保存一组偏好，切换时自动恢复。';
 pref.querySelector('small').hidden=pref.querySelector('h2').hidden=true;
 const readout=el('aside');readout.id='nowModel';
 readout.innerHTML='<small>当前配置</small><h3></h3><div class="speedMark">'+svg('M3 17a10 10 0 0 1 18 0M12 16l5-7M5 20h14',24)+'<span></span></div><p></p>';
 pref.prepend(readout);readout.append($('prefHelp'));
 const form=$('globalDefaults');form.append($('keepPrefs'));
 function segment(id){
  const sel=$(id);if(!sel)return;
  const box=el('div',null,'segments');sel.after(box);sel.classList.add('sourceSelect');
  function draw(){
    box.replaceChildren();for(let opt of sel.options){
     if(opt.hidden||opt.disabled)continue;
     const b=el('button',opt.text);b.type='button';b.setAttribute('aria-pressed',opt.selected);b.disabled=sel.disabled;
     b.onclick=()=>{sel.value=opt.value;sel.dispatchEvent(new Event('change',{bubbles:true}));draw()};
     box.append(b)
    }
  }
  new MutationObserver(draw).observe(sel,{childList:true,attributes:true});sel.addEventListener('change',draw);draw()
 }
 const keys=bridge?['gptModel','gptEffort','gptSpeed']:['desiredModel','desiredEffort','desiredSpeed'];
 const display=k=>$(k)?.selectedOptions?.[0]?.textContent||$(k)?.value||'默认模型';
 function paintSettings(){
  readout.querySelector('h3').textContent=display(keys[0]);readout.querySelector('span').textContent=[...new Set([display(keys[1]),display(keys[2])])].join('  ·  ');
  readout.querySelector('p').textContent=bridge?$('gptAccount').textContent:providers[$('provider').value][0]+' · 在线版'
 }
 for(let k of keys){if(!$(k))continue;$(k).addEventListener('input',paintSettings);$(k).addEventListener('change',paintSettings);new MutationObserver(paintSettings).observe($(k),{childList:true})}
 if(bridge)new MutationObserver(paintSettings).observe($('gptAccount'),{childList:true});
 else {$('provider').addEventListener('change',paintSettings);segment('provider')}
 keys.slice(1).forEach(segment);paintSettings()
});
