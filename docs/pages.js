'use strict';
(()=>{
 const sections=['job','ref','showcase','settings'];
 const header=document.querySelector('header .bar');
 const prefs=el('button','模型设置','settingsLink');prefs.id='preferences';
 header.querySelector('.git').before(prefs);
 document.querySelector('footer').insertAdjacentHTML('beforebegin','<section class="pageView" id="settings" hidden tabindex="-1"><button id="backSettings">← 返回</button><div id="prefBody"><small>工作台偏好</small><h2>模型设置</h2><p id="prefHelp"></p><div id="globalDefaults"></div><button class="cta" id="keepPrefs">保存并返回</button></div></section>');
 const global=$('globalDefaults'),select=$('provider');
 const stack=[];
 const pageName=id=>id==='job'?'task-'+currentTask[3]:id;
 const getPage=()=>stack.at(-1)?.id;
 const main=document.querySelector('main');
 function repaint(y=0){
  let id=getPage();
  for(let s of sections)$(s).hidden=id!==s;
  main.hidden=!!id;
  if(id){document.body.dataset.page=id;$(id).focus({preventScroll:true})}
  else delete document.body.dataset.page;
  prefs.hidden=id==='settings';
  scrollTo({top:y,behavior:'instant'})
 }
 function pop(){
  let prev=stack.pop();if(!prev)return;
  let n=$(prev.id);n.open=false;n.dispatchEvent(new Event('close'));
  repaint(prev.y)
 }
 function goHome(){
  while(stack.length)pop()
 }
 window.returnToStudio=goHome;
 for(let id of sections){
  let n=$(id);n.open=false;
  n.showModal=()=>{
   if(n.open)return;
   stack.push({id,y:scrollY});n.open=true;
   history.pushState({pptPage:id,depth:stack.length},'','#'+pageName(id));
   repaint()
  };
  n.close=()=>{if(getPage()!==id)return;
   if(history.state?.pptPage===id)history.back();else pop()
  }
 }
 history.scrollRestoration='manual';
 addEventListener('popstate',e=>{
  const depth=e.state?.depth||0;
  while(stack.length>depth)pop();
  if(stack.length<depth){history.replaceState(null,'',getPage()?'#'+pageName(getPage()):'#tools');if(!stack.length)$('tools').scrollIntoView()}
 });
 addEventListener('keydown',e=>{
  if(!getPage()||e.target.closest('textarea,input,select'))return;
  if(e.key==='Escape')$(getPage()).close();
  if(['ArrowLeft','ArrowRight'].includes(e.key)&&e.target===$('ref'))return;
 });
 document.querySelectorAll('header a[href^="#"],footer a[href^="#"]').forEach(a=>a.addEventListener('click',()=>goHome()));
 prefs.onclick=()=>$('settings').showModal();
 $('backSettings').onclick=$('keepPrefs').onclick=()=>$('settings').close();
 const status=el('small','','engineStatus');
 $('flowBrand').after(status);
 if(bridge){
  $('prefHelp').textContent='以下设置用于这台电脑的所有 GPT 制作任务。更改后自动保存，不影响其他对话。';
 }else{
  global.append(sheet.querySelector('label[for=provider]'),select);
  $('prefHelp').textContent='每个软件分别记住模型、思考程度和速度偏好。设置写入任务说明，实际模型和速度请在对应客户端选择。';
  global.insertAdjacentHTML('beforeend','<label for="desiredModel">对话模型</label><input list="modelIdeas" id="desiredModel" maxlength="80" placeholder="可从列表选择，也可以直接填写"><datalist id="modelIdeas"></datalist><label for="desiredEffort">思考程度</label><select id="desiredEffort"></select><label for="desiredSpeed">速度偏好</label><select id="desiredSpeed"></select><p class="hint" id="prefTip"></p>');
  const key='ppt-dawang.online.v2',names={codex:['GPT-6.3 Astra','GPT-6.2 Sol','GPT-6.2 Astra','GPT-6.1 Terra','GPT-6.1 Sol','GPT-6 Astra','GPT-6 Sol','GPT-6 Luna','GPT-5.6 Luna'],claude:['Opus','Sonnet','Haiku'],deepseek:['DeepSeek','DeepSeek Reasoner'],hermes:[],workbuddy:[]};
  select.querySelector('[value="image-api"]').hidden=true;
  let saved={};try{saved=JSON.parse(localStorage.getItem(key))||{}}catch{}
  if(Object.hasOwn(names,saved.current))select.value=saved.current;
  function loadPref(){
   let id=select.value,s=saved[id]||{},gpt=id==='codex';
   $('modelIdeas').replaceChildren(...(names[id]||[]).map(n=>new Option(n,n)));$('desiredModel').value=s.model||'';
   const fill=(k,options,d)=>{$(k).replaceChildren(new Option('跟随客户端',''),...options.map(v=>new Option(v,v)));if(options.includes(d))$(k).value=d};
   fill('desiredEffort',gpt?['低','中','高','很高','最高','超高','持续思考']:['关闭','低','中','高','很高','最高'],s.effort);
   fill('desiredSpeed',gpt?['标准','快速 1.5×','快速 2×']:['标准','快速'],s.speed);
   $('prefTip').textContent=gpt?'持续思考和快速模式依模型、账号而定，开启快速模式可能增加用量。':'仅记录偏好，客户端不支持的设置不会生效。'
  }
  function savePrefs(){
   saved.current=select.value;saved[select.value]={model:$('desiredModel').value,effort:$('desiredEffort').value,speed:$('desiredSpeed').value};
   try{localStorage.setItem(key,JSON.stringify(saved))}catch{}
   if(currentTask&&sheet.open)setService();summary()
  }
  select.onchange=()=>{loadPref();savePrefs()};$('desiredModel').oninput=savePrefs;$('desiredEffort').onchange=$('desiredSpeed').onchange=savePrefs;
  window.preferenceText=()=>[$('desiredModel').value.trim(),$('desiredEffort').value?'思考程度 '+$('desiredEffort').value:'',$('desiredSpeed').value].filter(Boolean).join(' · ');
  loadPref()


 }
 function summary(){
  status.textContent=bridge?[$('gptModel')?.selectedOptions[0]?.textContent,$('gptEffort')?.selectedOptions[0]?.textContent,$('gptSpeed')?.selectedOptions[0]?.textContent].filter(Boolean).join(' · '):[providers[select.value][0],window.preferenceText()].filter(Boolean).join(' · ');
 }
 window.modelSummary=summary;
 const show=sheet.showModal;
 const tip=el('details');tip.id='caseTip';tip.append(el('summary','查看制作方法和示例'));$('resultType').after(tip);
 const learn=el('p'),sample=el('img'),check=el('p');sample.loading='lazy';tip.append(learn,sample,check);
 function example(){
  let [,img,method,verify]=flowMap[currentTask[3]];
  tip.open=false;learn.textContent=method;sample.src=img+'.jpg';sample.alt='示例内页';check.textContent=verify
 }
 sheet.showModal=()=>{example();summary();show()};
 addEventListener('hashchange',()=>{
  if(location.hash==='#settings'&&!getPage())document.getElementById('settings').showModal();
  if(!location.hash.startsWith('#task-')||getPage())return;
  const task=tasks.find(t=>t[3]===location.hash.slice(6));if(task){history.replaceState(null,'','#tools');openTask(task)}
 });
 if(location.hash==='#settings'){history.replaceState(null,'','#top');addEventListener('DOMContentLoaded',()=>$('settings').showModal())}
 else if(location.hash.startsWith('#task-')){let task=tasks.find(t=>t[3]===location.hash.slice(6));if(task){history.replaceState(null,'','#tools');addEventListener('DOMContentLoaded',()=>setTimeout(()=>openTask(task),0))}}
 else if(['#showcase','#ref'].includes(location.hash))location.hash='story';
})();
