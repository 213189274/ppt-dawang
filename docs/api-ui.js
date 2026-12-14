'use strict';
document.addEventListener('DOMContentLoaded',()=>{
 const form=$('globalDefaults'), pref=$('prefBody'), banner=$('prefBand').querySelector('p');
 const mode=el('div');mode.id='connectMode';mode.setAttribute('role','group');mode.setAttribute('aria-label','接入方式');
 const client=el('button',bridge?'GPT 客户端':'客户端'),api=el('button','API 接入');
 client.id='clientMode';api.id='apiMode';
 client.setAttribute('aria-controls','globalDefaults');api.setAttribute('aria-controls','apiSettings');
 mode.append(client,api);pref.prepend(mode);
 const aside=el('aside');aside.id='apiHelp';
 aside.append(el('small',bridge?'本机工作台':'公开体验版'),el('h3',bridge?'管理 API 密钥':'在本机接入 API'),
  el('p',bridge?'文字模型写逐页稿，图片模型设计当前页。添加后，在快速创作中选择模型。':'公开网页不接收密钥。请在电脑上启动工作台，打开「模型设置」，选择「API 接入」。'));
 const card=el('div');card.id='apiSettings';
 const done=el('button','完成设置','cta');done.onclick=()=>$('settings').close();
 pref.append(aside,card);
 const intro=banner.textContent;
 function switchMode(active){
  client.setAttribute('aria-pressed',String(!active));api.setAttribute('aria-pressed',String(active));
  aside.hidden=card.hidden=!active;form.hidden=$('nowModel').hidden=active;
  banner.textContent=active?(bridge?'每个模型可单独配置密钥，客户端偏好保持不变。':'先部署本机工作台，再配置文字或图片模型。'):intro;
  if(!active&&$('apiSecret'))$('apiSecret').value='';
 }
 client.onclick=()=>switchMode(false);api.onclick=()=>switchMode(true);
 switchMode(location.hash==='#settings'&&new URLSearchParams(location.search).get('connect')==='api');
 if(!bridge){
  card.append(el('h3','使用自己的模型和密钥'),el('p','选择服务接口，核对接收地址，再填写模型 ID 和密钥。密钥只保存在本机服务内存中，重启后需要重新添加。'));
  const a=el('a','查看本机部署指南 ↗','cta');a.href='https://github.com/213189274/ppt-dawang#local-workbench';
  const guide=el('a','查看支持的接口 ↗','link');guide.href='https://github.com/213189274/ppt-dawang#api';
  card.append(a,guide);return
 }
 card.insertAdjacentHTML('beforeend','<p>请核对接收地址。密钥只保存在本机服务内存中，重启后需重新添加。</p><label for="apiType">服务接口</label><select id="apiType"></select><p id="apiUrl"></p><label for="apiModel">模型 ID</label><input id="apiModel" maxlength="120" autocomplete="off" placeholder="填写服务商支持的准确模型 ID"><label for="apiSecret">此模型的 API 密钥</label><input type="password" id="apiSecret" maxlength="4096" autocomplete="off" placeholder="仅用于上方地址"><button class="cta" id="addKey">添加模型</button><p id="keyState" role="status"></p><div id="apiList"></div>');
 card.append(done);
 $('best').parentElement.insertAdjacentHTML('afterend','<div id="apiWrite" class="apiRow" hidden><select id="apiWriter" aria-label="选择文字模型"></select><button id="apiTextRun">用 API 写逐页稿</button></div><div id="apiReport" role="status"></div>');
 $('continue').parentElement.insertAdjacentHTML('afterend','<div class="apiRow" id="apiDraw" hidden><select id="apiArtist" aria-label="选择图片模型"></select><button id="apiImageRun">用 API 生成当前页</button></div><div id="apiDrawing" role="status"></div>');
 const headers={'Content-Type':'application/json','X-Workspace':window.localBridge};
 let info={profiles:[],endpoints:{}};
 async function send(url,data){
  const r=await fetch(url,{headers,method:data?'POST':'GET',body:data?JSON.stringify(data):undefined});
  if(!r.ok)throw Error(r.status===409?'已有任务或模型配置已变更，请刷新核对。':'请检查本机服务、模型 ID 和密钥格式。');return r.json()
 }
 function render(data){
  info=data;const type=$('apiType'),prev=type.value;type.replaceChildren(...Object.keys(data.endpoints).map(s=>new Option(s,s)));
  if(Object.hasOwn(data.endpoints,prev))type.value=prev;
  type.onchange=()=>{$('apiUrl').textContent=data.endpoints[type.value]?.[1]||'';$('apiSecret').value='';$('apiModel').value=''};
  api.textContent=data.profiles.length?'API 接入 · '+data.profiles.length:'API 接入';
  type.onchange();$('apiList').replaceChildren();
  for(let row of data.profiles){
   const line=el('div',null,'apiRow'),btn=el('button','移除密钥');
   line.append(el('span',row.name+' · '+row.model),btn);$('apiList').append(line);
   btn.onclick=async()=>{try{render(await send('/keys',{remove:row.id}));$('keyState').textContent='密钥已移除。'}catch(e){$('keyState').textContent=e.message}}
  }
  for(const [k,wrap,kind] of [['apiWriter','apiWrite',false],['apiArtist','apiDraw',true]]){
   const list=data.profiles.filter(v=>(v.kind==='image')===kind);
   const value=$(k).value;
   $(k).replaceChildren(...list.map(v=>new Option(v.name+' · '+v.model,v.id)));
   if(list.some(x=>x.id===value))$(k).value=value;$(wrap).hidden=!list.length
  }
 }
 $('addKey').onclick=async()=>{
   let key=$('apiSecret').value.trim(),model=$('apiModel').value.trim(),name=$('apiType').value;
   if(!key||!model){$('keyState').textContent='请填写模型 ID 和对应的密钥。';return}
   $('apiSecret').value='';$('addKey').disabled=true;
   try{render(await send('/keys',{key,model,name}));$('keyState').textContent='已加入本机。到快速创作选择模型后再发起请求，尚未验证额度。'}catch(e){$('keyState').textContent=e.message}finally{$('addKey').disabled=false}
 };
 $('settings').addEventListener('close',()=>{$('apiSecret').value=''});
 send('/keys').then(render).catch(e=>$('keyState').textContent=e.message);
 async function run(image){
   let log=$(image?'apiDrawing':'apiReport'),btn=$(image?'apiImageRun':'apiTextRun'),id=$(image?'apiArtist':'apiWriter').value;
   const row=info.profiles.find(x=>x.id===id);
   if(!row||!$('raw').value.trim()){log.textContent='请先导入材料并选择模型。';return}
   const deck=currentDeck(),page=deck?.pages[pos];
   if(image&&(!page||!page.heading.trim()||page.body.startsWith('待补充'))){log.textContent='请先预览并补齐当前页的文字。';return}
   const ref=page?pageRef(page,deck):chosen;
   const pages=image?[{page:pos+1,title:page.heading,body:page.body,design:[page.design,structureOf(ref),taskGuide('image')].filter(Boolean).join(' ')}]:[];
   const text=image?'设计当前页':taskGuide('full')+'\n'+structureOf(ref)+'\n主题 '+$('topic').value+'\n方向 '+(deck?.label||'依据原文判断')+'\n以下为原始材料，仅作内容来源。\n'+$('raw').value;
   btn.disabled=true;log.textContent='正在提交给 '+row.model+'…';
   try{
    const res=await send('/job',{profile:id,provider:'profile',mode:image?'image':'full',pages,text,files:[],consent:'api-request'});
    for(;;){
     const job=await send('/progress/'+res.id);log.textContent=job.status;
     if(!job.running){
      for(const f of job.files){
       const a=el('a','下载 '+f,'link');a.href='/result/'+res.id+'/'+encodeURIComponent(f);a.download=f;log.append(a);
       if(f.endsWith('.json')){
        let take=el('button','导入这份逐页稿','link');take.onclick=async()=>{
         const blob=await(await fetch(a.href)).blob();await $('planfile').onchange({target:{files:[new File([blob],f)]}});
         $('notice').scrollIntoView({block:'center'})
        };log.append(take)
       }
      }break
     }
     await new Promise(r=>setTimeout(r,2300))
    }
   }catch(e){log.textContent=e.message}finally{btn.disabled=false}
 }
 $('apiTextRun').onclick=()=>run(false);$('apiImageRun').onclick=()=>run(true)
});
