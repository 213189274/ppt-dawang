'use strict';
const clients={
 codex:['ChatGPT / Codex','https://chatgpt.com/'],dsh:['DeepSeek Harness','https://www.deepseek.com/zh/harness/'],
 claude:['Claude / Claude Code','https://claude.ai/new'],kimi:['Kimi / Kimi Code','https://www.kimi.com/'],
 workbuddy:['腾讯 WorkBuddy / CodeBuddy','https://www.codebuddy.cn/'],deepseek:['DeepSeek','https://chat.deepseek.com/'],
 doubao:['豆包','https://www.doubao.com/chat/'],qwen:['通义千问','https://www.qianwen.com/'],
 yuanbao:['腾讯元宝','https://yuanbao.tencent.com/'],gemini:['Google Gemini','https://gemini.google.com/'],
 zhipu:['智谱清言','https://chatglm.cn/'],wenxin:['文心一言','https://yiyan.baidu.com/'],
 spark:['讯飞星火','https://xinghuo.xfyun.cn/'],copilot:['Microsoft Copilot','https://copilot.microsoft.com/']
};
const ideas={
 'OpenAI · Responses':['gpt-5','gpt-5-mini','gpt-4.1'],'OpenAI · Chat Completions':['gpt-4.1','gpt-4.1-mini'],
 '火山方舟 · Seedream':['doubao-seedream-4-5-251128'],
 'OpenAI · Image':['gpt-image-1.5','gpt-image-1'],'DeepSeek':['deepseek-v4-pro','deepseek-v4-flash','deepseek-chat','deepseek-reasoner'],
 'Kimi · 月之暗面':['kimi-k2.5','kimi-k2-thinking'],'小米 MiMo':['mimo-v2-pro','mimo-v2-flash'],
 '中国电信 · 星辰 TeleChat3-438B-A24B':['TeleChat3-438B-A24B'],
 '中国电信 · 星辰 TokenHub':['qwen3.7-max','Qwen3-Omni-Flash'],
 '阿里云百炼 · 通义千问':['qwen-plus','qwen-max','qwen-turbo'],'智谱 GLM':['glm-5','glm-4.6'],
 '火山方舟 · 豆包':['doubao-seed-1-6-250615'],'腾讯混元':['hunyuan-turbo','hunyuan-t1-latest'],
 '百度智能云 · 千帆':['ernie-4.5-turbo-128k'],'科大讯飞 · 星火':['4.0Ultra'],
 '硅基流动':['Qwen/Qwen3-32B'],'Google Gemini':['gemini-2.5-pro','gemini-2.5-flash'],
 'Claude · Messages':['claude-sonnet-4-6','claude-opus-4-6']
};
document.addEventListener('DOMContentLoaded',()=>{
 const grid=el('div',null,'clientList'),hint=el('p',null,'hint'),title=el('strong','选择客户端');
 const host=bridge?$('globalDefaults'):$('cloudAccount');
 host.prepend(title,grid,hint);
 let current=localStorage.getItem('ppt.client.v2')||(bridge?'codex':'handoff'),installed={};
 if(!Object.hasOwn(clients,current))current='codex';
 function update(){
  for(const b of grid.children)b.setAttribute('aria-pressed',b.dataset.key===current);
  if(bridge)$('modelFields').hidden=current!=='codex';
  const direct=bridge&&!!installed[current];
  hint.textContent=clients[current][0]+(direct?' · 已发现命令行客户端，提交后在本机执行。模型权限由客户端决定。':' · 复制任务并打开对应网站，附件需自行添加，结果不会自动回传。');
  if($('talkModel')&&current!=='codex')$('talkModel').textContent=clients[current][0];
  if(bridge&&current==='codex'&&$('talkModel'))$('talkModel').textContent=[$('gptModel').selectedOptions[0]?.text,$('gptEffort').selectedOptions[0]?.text].join(' · ');
  window.modelSummary();window.clientSummary?.()
 }
 for(const [id,[name]] of Object.entries(clients)){
  const b=el('button',name);b.dataset.key=id;grid.append(b);b.onclick=()=>{
   current=id;localStorage.setItem('ppt.client.v2',id);
   $('defaultWriter').value='';$('defaultWriter').dispatchEvent(new Event('change'));update()
  }
 }
 window.clientChoice={id:()=>current,direct:()=>bridge&&!!installed[current],
  async handoff(text,row){
   const [name,url]=clients[current],link=el('a','打开 '+name+' ↗','link');link.href=url;link.target='_blank';link.rel='noopener noreferrer';
   try{await navigator.clipboard.writeText(text);row.textContent='已复制任务。请粘贴到 '+name+' 并另附原件。';window.open(url,'_blank','noopener,noreferrer')}
   catch{row.textContent='请复制以下任务并另附原件。';const t=el('textarea');t.readOnly=true;t.value=text;row.append(t)}
   row.append(link)
  }
 };
 window.clientSummary=()=>{
  const name=clients[current][0],native=bridge&&!!installed[current],status=native?'本机执行':'复制后打开';
  if(!bridge||current!=='codex'){
   $('nowModel').querySelector('h3').textContent=name;
   $('nowModel').querySelector('.speedMark span').textContent=status;
   $('nowModel').querySelector('p').textContent=native?'已找到命令行客户端':'请到客户端粘贴任务并添加原件。'
  }else $('gptModel').dispatchEvent(new Event('input'));
  if($('modelLink'))$('modelLink').textContent=($('writer').value?'模型设置':name+' · '+status)+' ↗';
  if($('talkModel')&&current!=='codex')$('talkModel').textContent=name;
  if($('jumpModel'))$('jumpModel').querySelector('span').textContent=window.apiChoice?.selection().writer?window.apiChoice.label():name+' · '+status;
 };
 update();
 window.clientChoice.ready=bridge?fetch('/settings.json',{headers:{'X-Workspace':window.localBridge}}).then(r=>r.json()).then(x=>{installed=x.clients||{codex:x.login!=='missing'};update()}).catch(()=>{}):Promise.resolve()
});
