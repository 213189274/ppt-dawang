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
  $('prefHelp').textContent='登录后管理个人密钥、对话和文件。';
 }
 function summary(){
  status.textContent=window.apiChoice?.selection().writer?window.apiChoice.label():window.clientChoice&&(!bridge||window.clientChoice.id()!=='codex')?clients[window.clientChoice.id()][0]:bridge?[$('gptModel')?.selectedOptions[0]?.textContent,$('gptEffort')?.selectedOptions[0]?.textContent,$('gptSpeed')?.selectedOptions[0]?.textContent].filter(Boolean).join(' · '):window.apiChoice?.label()||'在线模型设置';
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
