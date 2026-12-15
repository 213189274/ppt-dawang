'use strict';
$('try').onclick=()=>{
 const k=storyCase;
 const tray=$('exampleTarget')||el('section');tray.id='exampleTarget';
 tray.replaceChildren(el('strong','用《'+exhibits[k][2]+'》从哪一步开始？'));
 const actions=el('div',null,'clientList');tray.append(actions);
 for(const t of tasks.filter(t=>t[3]!=='library')){
  const b=el('button',t[3]==='studio'?'主对话 · 这一次，讲什么？':t[0]);
  actions.append(b);b.onclick=async()=>{if(tray.inert)return;tray.inert=true;
   try{await window.useExample(k,t[3]);tray.remove()}catch{tray.append(el('p','读取示例失败，请重试。'))}finally{tray.inert=false}}
 }
 const cancel=el('button','收起','link');cancel.onclick=()=>tray.remove();tray.append(cancel);
 $('spread').after(tray);tray.scrollIntoView({block:'center'})
};
