'use strict';
if(!bridge){
 const base=window.PPT_SERVICE.replace(/\/$/,'');
 if(base&&!/^https:\/\/[a-z\d.-]+(:\d+)?$|^http:\/\/(127\.0\.0\.1|localhost):\d+$/i.test(base))throw Error('请配置 HTTPS 服务地址');
 const tokenKey='ppt2.session.'+base;
 const token=()=>sessionStorage.getItem(tokenKey),urls=new Map(),pics=new Map();
 const group=el('div');group.id='cloudAccount';$('globalDefaults').append(group);
 $('prefHelp').textContent='可在客户端继续任务。在线服务接通后，可登录并配置个人 API。';
 $('provider').hidden=sheet.querySelector('label[for=provider]').hidden=true;
 $('notes').after(el('span'));$('notes').nextSibling.id='noCases';
 $('state').insertAdjacentHTML('afterend','<button id="clearReference" class="link" hidden>取消引用</button><button id="personalCases" class="link" hidden>个人云端案例</button>');
 $('clearReference').onclick=()=>{chosen=null;$('clearReference').hidden=true};
 $('apply').addEventListener('click',()=>$('clearReference').hidden=false);
 const samples=exhibits.slice(0,3).flatMap(([key,scene,title,subtitle,rows])=>rows.map(([pic,tag,body])=>({kind:'PPT',scene,tag,search:[scene,title,subtitle,body].join(' '),layout:body,pic:'sample/'+pic+'.jpg',checked:true})));
 for(const {lane,title,scene,lead,pages} of libraryDecks){
  for(const page of pages)samples.push({kind:'PPT',lane,project:title,scene,detail:page.label,tag:title+' · '+page.label,
   search:[title,scene,lead,page.copy].join(' '),layout:page.copy,pic:'sample/'+page.url,checked:true})
 }
 if(!library.length)mount(samples);
 const historyList=el('div'),login=el('section'),info=el('p','','hint');
 group.append(login,info,historyList);login.id='loginCard';historyList.id='archiveList';
 const button=(label,fn)=>{const b=el('button',label,'link');b.onclick=async()=>{b.disabled=true;try{await fn()}catch(e){info.textContent=e.message}finally{b.disabled=false}};return b};
 async function request(path,data,method=data?'POST':'GET'){
  if(!base)throw Error('在线服务暂未接入。请使用客户端或本机版。');
  const r=await fetch(base+path,{method,headers:{...(data?{'Content-Type':'application/json'}:{}),...(token()?{Authorization:'Bearer '+token()}:{})},body:data?JSON.stringify(data):undefined,cache:'no-store',redirect:'error',signal:AbortSignal.timeout(450000)});
  if(!r.ok){if(r.status===401&&token()){sessionStorage.removeItem(tokenKey);location.reload()}
   if(r.status===404&&method==='DELETE'&&path.startsWith('/threads/'))return Response.json({})
   throw Error((await r.json().catch(()=>({}))).detail||'在线服务请求失败。')}
  return r
 }
 async function json(...a){return (await request(...a)).json()}
 async function restore(id){
  const data=await json('/threads/'+id);
  data.files=await Promise.all(data.sources.map(async f=>new File([await(await request('/sources/'+id+'/'+f.index)).blob()],f.name)));
  await window.restoreCloud(data)
 }
 async function historySync(){
  if(!token())return;
  const rows=await json('/threads');historyList.replaceChildren(el('strong','历史对话'));
  for(const item of rows){
   const line=el('div',null,'apiRow');line.append(button(item.title+' · '+item.status,()=>restore(item.id)),
   button('删除',async()=>{if(confirm('永久删除该对话及其原件、成品？')){await json('/threads/'+item.id,null,'DELETE');location.reload()}}));historyList.append(line)
  }
 }
 let mine=[];
 async function personal(){
  const cases=await json('/cases');
  for(const value of pics.values())URL.revokeObjectURL(value);pics.clear();mine=[];
  for(const c of cases){
   const pic='own/'+c.id+'.png';pics.set(pic,URL.createObjectURL(await(await request('/cases/'+c.id)).blob()));
   mine.push({kind:'PPT',scene:'个人案例',tag:c.title,search:c.title,layout:c.title,checked:true,pic})
  }
  if(!folder)mount([...mine,...samples]);
  const panel=$('caseManage');panel.replaceChildren();
  for(const c of cases)panel.append(button('删除 · '+c.title,async()=>{if(confirm('删除这张云端参考图？')){await json('/cases/'+c.id,null,'DELETE');await personal()}}))
 }
 async function signed(data){
  sessionStorage.setItem(tokenKey,data.token);account();await window.apiChoice.reload();await Promise.all([personal(),historySync()])
 }
 function account(){
  login.replaceChildren();historyList.replaceChildren();
  if(!base){info.textContent='本站尚未连接在线服务。使用客户端可复制任务，API 服务商可在右侧查看。';return}
  if(token()){
   login.append(button('同步历史',historySync),button('退出登录',async()=>{try{await json('/logout',{})}finally{sessionStorage.removeItem(tokenKey);location.reload()}}));
   info.textContent='提交后的对话、附件和结果将保留到你删除。';$('personalCases').hidden=false;
   login.insertAdjacentHTML('beforeend','<label>添加个人案例<input id="caseTitle" placeholder="主题、结构和用途"></label><input type="file" accept="image/png,image/jpeg,image/webp" id="caseFile"><div id="caseManage"></div>');
   login.append(button('保存到个人案例库',async()=>{const f=$('caseFile').files[0];if(!f||f.size>10485760)throw Error('请选择 10 MB 内的图片。');await json('/cases',{title:$('caseTitle').value||f.name,data:await toData(f)});await personal()}));
   $('personalCases').onclick=()=>{folder=null;mount([...mine,...samples])};return
  }
  login.innerHTML='<h3>账号登录</h3><label>邮箱<input type="email" autocomplete="email" id="accountEmail"></label><label>密码<input type="password" id="accountPass" autocomplete="current-password"></label>';
  for(const [name,path] of [['登录','login'],['注册','register']])login.append(button(name,async()=>{const password=$('accountPass').value;$('accountPass').value='';await signed(await json('/'+path,{email:$('accountEmail').value,password}))}));
  login.append(button('GitHub 登录',async()=>{const res=await json('/oauth');sessionStorage.setItem('ppt.oauth',res.state);location.assign(res.url)}))
 }
 account();
 window.cloud={enabled:!!base,user:()=>token()?'account':'',
  pics,keys:data=>json('/keys',data),submit:data=>request('/job',data),
  result:(id,f)=>urls.get(id+'/'+f),remove:id=>json('/threads/'+id,null,'DELETE'),
  async progress(id){
   const job=await json('/progress/'+id);
   for(const f of job.files){const k=id+'/'+f;if(!urls.has(k))urls.set(k,URL.createObjectURL(await(await request('/result/'+id+'/'+encodeURIComponent(f))).blob()))}
   return {ok:true,json:async()=>job}
  }};
 window.workbenchUI={localSetup:Promise.resolve({}),gptReady:Promise.resolve(),modelOptions:()=>({}),changed(){},update(){}};
 document.addEventListener('DOMContentLoaded',async()=>{
  await new Promise(resolve=>setTimeout(resolve,0));const historyButton=button('历史对话',async()=>{$('preferences').click();$('clientMode').click();await historySync();historyList.scrollIntoView({block:'center'})});
  if(base)$('newTalk').before(historyButton);
  try{
   const qs=new URLSearchParams(location.search);
   if(base&&qs.get('code')&&qs.get('state')===sessionStorage.getItem('ppt.oauth')){
    history.replaceState(null,'',location.pathname+'#settings');sessionStorage.removeItem('ppt.oauth');$('preferences').click();
    await signed(await json('/oauth',{code:qs.get('code'),state:qs.get('state')}))
   }else if(token())await Promise.all([historySync(),personal()])
  }catch(e){info.textContent=e.message}
 });
}
