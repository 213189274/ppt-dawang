'use strict';
document.addEventListener('DOMContentLoaded',()=>{
 const pref=$('prefBody'),form=$('globalDefaults'),modes=el('div'),help=el('aside'),card=el('div'),picker=el('div');
 modes.id='connectMode';help.id='apiHelp';card.id='apiSettings';picker.id='roundKeys';
 pref.prepend(modes);pref.append(help,card);
 const client=el('button','客户端'),api=el('button','API 接入');
 client.id='clientMode';api.id='apiMode';modes.append(client,api);
 const note=bridge?'本机密钥只存于本次服务进程，重启后失效。':'登录后密钥加密保存，可在其他设备使用。';
 help.append(el('small',bridge?'本机工作台':'在线工作台'),el('h3','按任务选择模型'),el('p',note+' 同一模型可添加多把密钥。建议用用途命名，方便在对话里切换。'));
 card.innerHTML='<label>服务接口<select id="apiType"></select></label><p id="apiUrl"></p><label>配置名称<input id="apiAlias" maxlength="36" placeholder="例如，工作账号、个人账号"></label><label>模型 ID<input id="apiModel" list="modelOptions" autocomplete="off" maxlength="120" placeholder="填写服务商控制台中的模型 ID"></label><datalist id="modelOptions"></datalist><small>列表为常用示例，以对应服务商为准，也可直接填模型或接入点 ID。</small><label>API 密钥<input type="password" id="apiSecret" autocomplete="off" maxlength="4096" placeholder="仅用于上方地址"></label><button id="addKey" class="cta">添加模型</button><p id="keyState" role="status"></p><div id="apiList"></div><div class="choices"><label>默认对话<select id="defaultWriter"></select></label><label>默认图片<select id="defaultArtist"></select></label></div><button id="apiDone" class="cta">完成设置</button>';
 picker.innerHTML='<label>本轮对话<select id="writer"></select></label><label>本轮图片<select id="artist"></select></label><label id="reasoning" hidden>思考<select id="think"><option value="">模型默认</option><option value="low">低</option><option value="medium">中</option><option value="high">高</option></select></label><button class="link" id="modelLink">模型设置 ↗</button>';
 $('taskBody').append(picker);
 const state=$('keyState'),profile=id=>info.profiles.find(p=>p.id===id),label=p=>p.alias+' · '+p.name+' · '+p.model;
 let info={endpoints:window.serviceCatalog,profiles:[]},current='',defaults={},map=new Map();
 const storageKey=()=> 'ppt-v2-defaults.'+(bridge?'local':window.cloud.user());
 function switchMode(active){
  client.setAttribute('aria-pressed',!active);api.setAttribute('aria-pressed',active);
  help.hidden=card.hidden=!active;form.hidden=$('nowModel').hidden=active;
  $('prefBand').querySelector('p').textContent=active?'核对接收地址和模型 ID，再填写对应密钥。':'在这里设置一次，所有对话都能使用。';
  $('apiSecret').value=''
 }
 client.onclick=()=>switchMode(false);api.onclick=()=>switchMode(true);$('apiDone').onclick=()=>$('settings').close();
 $('settings').addEventListener('close',()=>$('apiSecret').value='');
 $('modelLink').onclick=()=>{$('preferences').click();switchMode(bridge||!!window.cloud.user())};
 async function keys(data){
  if(!bridge)return window.cloud.keys(data);
  const r=await fetch('/keys',{headers:{'Content-Type':'application/json','X-Workspace':window.localBridge},method:data?'POST':'GET',body:data?JSON.stringify(data):undefined});
  if(!r.ok)throw Error('配置无效或连接测试失败，请核对密钥和模型。');return r.json()
 }
 function fill(node,pics,value){
  node.replaceChildren(new Option(pics?'请选择图片密钥':'使用所选客户端',''),...info.profiles.filter(p=>(p.kind==='image')===pics).map(p=>new Option(label(p),p.id)));
  if(profile(value))node.value=value
 }
 function refresh(){
  const local=bridge&&!$('writer').value;
  $('artist').parentElement.hidden=local||!info.profiles.some(p=>p.kind==='image');
  $('reasoning').hidden=!/^OpenAI/.test(profile($('writer').value)?.name||'');
  if($('talkModel'))$('talkModel').hidden=!local;
  window.modelSummary();window.clientSummary?.()
 }
 function choose(id){
  current=id;const obj=map.get(id)||defaults;
  fill($('writer'),false,obj.writer);fill($('artist'),true,obj.artist);$('think').value=obj.think||'';refresh()
 }
 for(const id of ['writer','artist','think'])$(id).onchange=()=>{map.set(current,{writer:$('writer').value,artist:$('artist').value,think:$('think').value});refresh()};
 for(const id of ['defaultWriter','defaultArtist'])$(id).onchange=()=>{
  defaults={writer:$('defaultWriter').value,artist:$('defaultArtist').value};
  try{localStorage.setItem(storageKey(),JSON.stringify(defaults))}catch{}
  map.delete(current);choose(current)
 };
 function render(data){
  info=data;const type=$('apiType'),old=type.value;
  type.replaceChildren(...Object.keys(data.endpoints).map(s=>new Option(s,s)));if(Object.hasOwn(data.endpoints,old))type.value=old;
  type.onchange=()=>{$('modelOptions').replaceChildren(...(ideas[type.value]||[]).map(s=>new Option(s,s)));$('apiUrl').textContent=data.endpoints[type.value][1];$('apiSecret').value='';$('apiModel').value=''};
  type.onchange();$('apiList').replaceChildren();
  for(const p of info.profiles){
   const line=el('div',null,'apiRow'),del=el('button','移除'),test=el('button','测试连接');
   line.append(el('span',label(p)),test,del);$('apiList').append(line);
   del.onclick=async()=>{try{render(await keys({remove:p.id}));state.textContent='已移除。'}catch(e){state.textContent=e.message}};
   test.onclick=async()=>{if(!confirm('将发起一次小型请求，图片模型会实际生成一张图，可能计费。继续吗？'))return;
    test.disabled=true;state.textContent='正在测试…';try{await keys({test:p.id});state.textContent='已收到有效回复。'}catch(e){state.textContent=e.message}finally{test.disabled=false}}
  }
  try{defaults=JSON.parse(localStorage.getItem(storageKey()))||{}}catch{}
  if(!bridge&&!profile(defaults.writer))defaults.writer=info.profiles.find(p=>p.kind!=='image')?.id;
  if(!profile(defaults.artist))defaults.artist=info.profiles.find(p=>p.kind==='image')?.id;
  fill($('defaultWriter'),false,defaults.writer);fill($('defaultArtist'),true,defaults.artist);
  $('writer').parentElement.hidden=!info.profiles.length;
  choose(current);
  const off=!bridge&&!window.cloud.user();$('apiSecret').disabled=$('addKey').disabled=off;
  if(off)state.textContent=window.cloud.enabled?'请先在「客户端」登录。':'在线服务尚未接入，可先查看支持的服务商。'
 }
 $('addKey').onclick=async()=>{
  const data={name:$('apiType').value,alias:$('apiAlias').value.trim(),model:$('apiModel').value.trim(),key:$('apiSecret').value.trim()};
  if(!data.key||!data.model){state.textContent='请填写密钥及模型 ID。';return}
  $('apiSecret').value='';$('addKey').disabled=true;
  try{render(await keys(data));$('apiAlias').value='';state.textContent='已添加，可设为默认或在对话框中切换。'}catch(e){state.textContent=e.message}finally{$('addKey').disabled=false}
 };
 window.apiChoice={mount(box){box.querySelector('#composer').before(picker)},choose,
  label:()=>profile($('writer').value)?label(profile($('writer').value)):'模型设置',
  selection:()=>({writer:$('writer').value,artist:$('artist').value,think:$('reasoning').hidden?'':$('think').value}),
  async reload(){render(await keys());state.textContent=''}
 };
 switchMode(new URLSearchParams(location.search).get('connect')==='api');
 render(info);if(bridge||window.cloud.user())window.apiChoice.reload().catch(e=>state.textContent=e.message)
});
