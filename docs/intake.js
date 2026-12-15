'use strict';
(()=>{
 const mountBefore=(node,html)=>node.insertAdjacentHTML('beforebegin',html);
 let files=[];
 function queue(){window.workbenchUI?.changed(files)}
 const dropLabel=sheet.querySelector('label[for=attachments]');
 dropLabel.id='legacyUploadLabel';dropLabel.removeAttribute('for');dropLabel.textContent='任务原件和参考图';jobFiles.hidden=true;
 mountBefore(jobFiles,'<button type="button" id="jobDrop"><b>拖入文件，或点击添加</b><span>支持 PPTX、Word、PDF、Excel、图片和文本 · 共 120 MB</span></button><ul id="jobList"></ul><div role="status" id="fileWarn"></div>');
 const zone=$('jobDrop');
 function renderFiles(){
  const transfer=new DataTransfer();$('jobList').replaceChildren();
  files.forEach((f,i)=>{
   transfer.items.add(f);const li=el('li'),del=el('button','移除');
   del.type='button';del.setAttribute('aria-label','移除 '+f.name);
   del.onclick=()=>{files.splice(i,1);$('fileWarn').textContent='';renderFiles()};
   li.append(el('span',f.name),el('small',f.size>=1048576?(f.size/1048576).toFixed(1)+' MB':Math.ceil(f.size/1024)+' KB'),del);$('jobList').append(li)
  });
  jobFiles.files=transfer.files;queue()
 }
 function add(list){
  let denied=[],size=files.reduce((s,f)=>s+f.size,0);
  for(let f of list){
   if(!/\.(docx|pptx|xlsx|pdf|png|jpe?g|webp|md|txt|csv)$/i.test(f.name)||!f.size||f.name.length>200){denied.push(f.name+' 格式或大小无效');continue}
   if(files.some(a=>a.name===f.name&&a.size===f.size&&a.lastModified===f.lastModified))continue;
   if(files.length>=50||f.size+size>125829120){denied.push(f.name+' 超过 50 份或 120 MB');continue}
   files.push(f);size+=f.size;
  }
  $('fileWarn').textContent=denied.join('，');renderFiles()
 }
 zone.onclick=()=>jobFiles.click();jobFiles.onchange=()=>add([...jobFiles.files]);
 sheet.addEventListener('dragover',e=>{if(e.dataTransfer.types.includes('Files')){e.preventDefault();zone.classList.add('over');e.dataTransfer.dropEffect='copy'}});
 sheet.addEventListener('dragleave',e=>{if(!sheet.contains(e.relatedTarget))zone.classList.remove('over')});
 sheet.addEventListener('drop',e=>{e.preventDefault();zone.classList.remove('over');add([...e.dataTransfer.files])});
 const raw=$('raw');
 const attach=/\.(docx|pptx|xlsx|pdf|png|jpe?g|webp|md|txt|csv)$/i;
 const extracts=new WeakMap();let sources=[],generation=0,reading=false;
 function reset(){generation++;sources=[];$('rawFiles').replaceChildren()}
 raw.insertAdjacentHTML('afterend','<div id="rawFiles" aria-live="polite"></div>');
 function showSources(){
  $('rawFiles').replaceChildren();
  for(let f of sources){
   const b=el('button',f.name+' ×');b.type='button';b.title='移除原件及对应文字';b.setAttribute('aria-label','移除原件 '+f.name);
   b.onclick=()=>{sources=sources.filter(a=>a!==f);showSources();
   if(window.talkUpload){const t=extracts.get(f);if(t)raw.value=raw.value.replace(t,'').trim();if(!sources.length)raw.value='';$('topic').value='';raw.dispatchEvent(new Event('input',{bubbles:true}));$('notice').textContent='';window.talkUpload()}
   else $('notice').textContent='已移除原件。已提取的正文可以在输入框编辑或清空。'};
   $('rawFiles').append(b)
  }
 }
 const same=(a,b)=>a.name===b.name&&a.size===b.size&&a.lastModified===b.lastModified;
 async function intake(list){
   if(!list.length)return;
   const msg=$('notice');
   if(reading){msg.textContent='正在读取上一批文件，请稍后再添加。';return}
   const token=++generation,added=[],texts=[],failed=[],ignored=[];
   let total=sources.reduce((s,f)=>s+f.size,0);
   reading=true;window.refreshSend?.();
   try{
    for(let f of list){
     if([...sources,...added].some(a=>same(a,f)))continue;
     if(!f.size||(!attach.test(f.name)&&!/\.html?$/i.test(f.name))||f.name.length>200||sources.length+added.length>=50||total+f.size>125829120){ignored.push(f.name);continue}
     total+=f.size;msg.textContent='正在读取 '+f.name;
     if(attach.test(f.name)||window.talkUpload)added.push(f);
     if(/\.(png|webp|jpe?g)$/i.test(f.name))continue;
     try{let t=await extract(f);if(!t)throw Error();extracts.set(f,t);texts.push(t)}catch{failed.push(f.name)}
    }
    if(token!==generation)return;
    sources.push(...added);showSources();
    if(texts.length){
      raw.value=[raw.value,...texts].filter(Boolean).join('\n\n');
      raw.dispatchEvent(new Event('input',{bubbles:true}));
    }
    if(texts.length||added.length)setTimeout(()=>{if(generation===token)window.talkUpload?.()},0);
    msg.textContent=[texts.length?'已读入 '+texts.length+' 份正文。':'',failed.length?'未提取到文字，请核对原件或补充说明。'+failed.join('、'):'',ignored.length?'格式或大小不支持，已跳过 '+ignored.join('、'):''].join('')
   }finally{reading=false;window.refreshSend?.();}
 }
 $('files').onchange=e=>{const list=[...e.target.files];e.target.value='';intake(list)};

 sheet.addEventListener('close',()=>{files=[];$('jobList').replaceChildren();$('fileWarn').textContent=''});
 window.materialIntake={snapshot(){return {sources:sources.slice(),text:raw.value,topic:$('topic').value}},
 restore(v){generation++;sources=v?.sources||[];raw.value=v?.text||'';$('topic').value=v?.topic||'';$('notice').textContent='';showSources()},
 get reading(){return reading},reset,intake,add,clearTask(){files=[];renderFiles()},get sources(){return sources.slice()},open(){
  files=[];$('fileWarn').textContent='';
  renderFiles()
 }};
})();
