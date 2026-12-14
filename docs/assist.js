'use strict';
(()=>{
const raw=$('raw'),topic=$('topic'),current=()=>decks[selected]?.pages[pos];
const undo=new WeakMap(),historyByPage=new WeakMap(),suggestions=new WeakMap(),cache=new Map();
const button=(name,cb)=>{const b=el('button',name);b.type='button';b.onclick=cb;return b};
const box=(where,id)=>{const d=el('div',null,'advice');d.id=id;$(where).after(d);return d};
const topics=box('topic','topicAdvice'),titles=box('title','titleAdvice'),bodies=box('body','bodyAdvice'),media=box('pickPhoto','mediaAdvice');
topic.placeholder='输入主题，或根据下方材料自动推荐';
const bulk=el('div');bulk.id='bulkAdvice';
bulk.innerHTML='<div><button id="applyAdvice" class="cta">整套采用推荐</button><button id="restoreAdvice" class="link" hidden>撤回整套推荐</button><label><input type="checkbox" id="webAll">同时联网配图</label></div><small id="bulkTip">自动匹配各页标题、正文和已上传的图片，保留手动修改。</small><span id="bulkFeedback" role="status"></span>';
$('expand').parentElement.after(bulk);
const lex=[
 [/稻田|水稻|巡田|稻谷/,'rice paddy field'],[/无人机|航拍/,'agricultural drone'],[/小麦|麦田/,'wheat field'],[/农户|农田|农业|农技/,'agriculture farm'],[/竹编|竹篾|编织/,'bamboo weaving'],[/灯罩|灯具|试挂/,'pendant lamp'],[/海洋|水下|海试|浮力/,'ocean underwater'],[/剪纸/,'Chinese paper cutting'],[/光伏|太阳能/,'solar panels'],[/风电/,'wind turbine'],[/传感器/,'electronic sensor'],[/芯片|集成电路/,'microchip'],[/机器人/,'robotics'],[/生产线|车间|制造/,'factory production line'],[/课堂|授课|教学|学生/,'classroom'],[/科研|实验|试验/,'research laboratory'],[/医院|医疗/,'hospital'],[/问卷|调研|访谈/,'interview'],[/电商|物流/,'logistics warehouse'],[/乡村|村庄/,'village landscape'],[/水质|河流|湖泊/,'river landscape'],[/生态|森林|碳汇/,'forest'],[/城市|建筑/,'city architecture'],[/咖啡/,'coffee'],[/茶叶|茶园/,'tea plantation'],[/水果|果树/,'orchard'],[/地铁|高铁/,'railway station'],[/汽车|交通/,'transportation'],[/博物馆|文物/,'museum'],[/航天|卫星/,'space satellite'],[/光学|显微镜/,'microscope'],[/公益|志愿者/,'volunteer'],[/体育|运动员/,'sports'],[/软件|编程|算法/,'computer programming']
];
const cleanLine=s=>s.replace(/^[#*\s•·-]+|[，；。！？、.\s]+$/gu,'').trim();
const unique=a=>[...new Set(a.filter(Boolean))];
const suitable=t=>t.length>=3&&t.length<=29&&!/https?:|[a-zA-Z0-9]{12}|待补充|^[0-9\s.,]+$/.test(t);
const clauses=s=>s.split(/[\n。！？；]+/).map(cleanLine).filter(Boolean);
function terms(text){
 const words=text.toLowerCase().match(/[\u4e00-\u9fff]{2,}|[a-z]{3,}/g)||[];
 return unique(words.flatMap(x=>/^[a-z]/.test(x)?x:Array.from({length:x.length-1},(_,i)=>x.slice(i,i+2)))).filter(x=>!['我们','采用','通过','一个','研究','本次','工作','进行','项目','相关','问题','设计','材料','主要','已经','结果','需要','方案','汇报','使用','不同','可以','下一','一步','计划','以及','实现','数据','内容','展示','方法','这些','以下'].includes(x)).slice(0,40)
}
function subject(text){
 const {hits}=detect(text),first=clauses(text)[0]||'';
 if(suitable(first)&&first.length<=26&&!/[，：:]/.test(first))return first;
 const named=text.slice(0,100).match(/《([^》\n]{2,24})》|(?:项目名称|课题名称|演示主题|标题)[：:]\s*([^\n，。；]{2,22})/);
 if(named)return named[1]||named[2];
 if(suitable(first)&&first.length<=18&&!/[，：:]/.test(first))return first;
 const words=lex.map(([r])=>text.match(r)?.[0]).filter(Boolean);
 return unique([...words,...hits.filter(x=>!['问题','方案','项目','工作','报告','研究','计划','汇报'].includes(x))]).slice(0,2).join('与')
}
function topicOptions(text){
 if(!text)return [];
 const v=detect(text.slice(0,300)).v,key=subject(text),lines=clauses(text.slice(0,160)).filter(t=>suitable(t)&&!/^\d{4}年.*报告$|^参考文献|^\[\d+/.test(t));
 const headline=lines.find(x=>!/[，：:]/.test(x)&&x.length<=22);
 return unique([key,headline,...(key?v[2].map(x=>key+' · '+x):[]),...lines]).filter(suitable).slice(0,3)
}
let topicTimer;
function updateTopics(){
 const src=raw.value.trim(),q=topic.value.trim();
 topics.replaceChildren();if(!src&&!q)return;
 const options=topicOptions(src);
 if(options.length){
  topics.append(el('small','主题参考 · 点选采用'));
  for(const text of options){const b=button(text,()=>{topic.value=text;topic.dispatchEvent(new Event('input',{bubbles:true}))});b.setAttribute('aria-pressed',q===text);topics.append(b)}
 }
 if(!bridge||window.talkUpload||window.studioUsesCases?.()===false||!library.length)return;
 const keys=terms(q+' '+src.slice(0,300));if(!keys.length)return;
 const ranked=library.filter(r=>r.checked&&r.pic&&!/封面|目录|致谢/.test(r.tag)).map(r=>[keys.reduce((n,k)=>n+(r.search.includes(k)?1/(1+Math.log(1+(frequency.get(k)||0))):0),0),r]).filter(([n])=>n>0).sort((a,b)=>b[0]-a[0]);
 const refs=ranked.slice(0,3).map(x=>x[1]);if(!refs.length)return;
 const grid=el('div',null,'miniRefs');topics.append(el('small','相关内页 · 点击查看'),grid);
 for(const r of refs){const b=button('',()=>inspect(r,refs)),im=el('img');im.src='/photo/'+r.pic;im.alt=nameOf(r);im.onerror=()=>b.remove();b.append(im,el('span',r.tag));grid.append(b)}
}
function schedule(){clearTimeout(topicTimer);topicTimer=setTimeout(updateTopics,330)}
for(const f of [topic,raw])f.addEventListener('input',schedule);
$('manualType').addEventListener('change',schedule);$('clear').addEventListener('click',()=>{clearTimeout(topicTimer);topics.replaceChildren();$('webAll').checked=false});
libraryReady.then(schedule);new MutationObserver(schedule).observe($('state'),{childList:true});
const scope=p=>p.n?p.body:raw.value.trim();
function propose(p){
 const src=scope(p).trim(),none={titles:[],bodies:[]};
 if(!src||/^待补充/.test(src))return none;
 const lines=clauses(src).filter(t=>!t.includes('待补充'));
 const actual=lines.filter(t=>!/^.{0,5}(各位评委|大家好|谢谢大家)/.test(t));
 const concise=actual.filter(suitable);
 const fact=concise.find(t=>/\d|发现|表明|说明|受限|不足|降低|提高|增加/.test(t));
 const phrase=subject(src),keys=detect(src).v[3].split('|');
 const tt=p.n?[fact,...concise.slice(0,2),phrase&&phrase.length<16?phrase+' · '+(keys[p.section]||'关键问题'):'',phrase]:topicOptions(src);
 const body=p.n?p.body:src,limit=p.n?180:94;
 const edited=body.replace(/(?:在这里我们可以看到|下面我将介绍|值得一提的是|众所周知|总的来说|综上所述|需要指出的是)[，,：:\s]*/g,'').replace(/[ \t]+/g,' ').trim();
 const parts=clauses(edited).filter(t=>!/^大家好$|^谢谢大家$/.test(t));
 const out=[];
 function add(label,value){if(value&&value!==p.body&&value.length<=limit&&!out.some(x=>x.text===value))out.push({label,text:value})}
 const full=parts.join('。')+(parts.length?'。':'');
 const risks=/不|仅|尚|限于|如果|但是|不过|可能|预计|估算|初步|以外|范围|不足|未|约|条件|样本|口径|前提|相比|%|\d/;
 if(!p.n){add('副标题',actual.find(t=>t!==p.heading&&suitable(t)));add('汇报方向',detect(src).v[2].slice(0,2).join(' · '))}
 else{
  if(parts.length>1&&parts.length<=5)add('分点讲',parts.join('\n'));
  if(edited!==body)add('更精简',edited);
  if(parts.length>=3&&!parts.slice(1,-1).some(x=>risks.test(x)))add('首尾摘要',parts[0]+'。'+parts.at(-1)+'。');
  if(!out.length||p.body.includes('\n'))add('连贯表述',full);
  if(!out.length&&parts.length===1&&/，/.test(edited))add('分行讲',edited.replace(/，(?=.{5})/,'，\n'));
  if(!out.length&&parts.length===1&&parts[0].length>5)add('口述提示','请看这一点，'+parts[0]+'。')
 }
 return {titles:unique(tt).filter(t=>suitable(t)&&t!==p.heading).slice(0,3),bodies:out.slice(0,3)}
}
const getAdvice=p=>{if(!suggestions.has(p))suggestions.set(p,propose(p));return suggestions.get(p)};
const mark=(p,k)=>{p.manual={...p.manual,[k]:true}};
function valid(p){try{const c=el('canvas');c.width=1600;c.height=900;render(p,c);return true}catch{return false}}
function change(p,k,value){
 if(p!==current()||p.art)return;
 if(!valid({...p,[k]:value})){$('saveMsg').textContent='建议文字放不下，已保留原稿。';return}
 const h=historyByPage.get(p)||{};if(!(k in h))h[k]=[p[k],p.manual?.[k]];historyByPage.set(p,h);
 p[k]=value;mark(p,k);draw()
}
function renderAdvice(p){
 const a=getAdvice(p);
 for(const [node,k,items] of [[titles,'heading',a.titles.map(text=>({text}))],[bodies,'body',a.bodies]]){
  node.replaceChildren();node.hidden=!!p.art;if(p.art)continue;
  const prev=historyByPage.get(p)?.[k];
  node.append(el('small',items.length?(k==='heading'?'标题参考':'正文参考')+' · 点击采用':'补充本页内容后再推荐'));
  if(prev)node.append(button('撤回',()=>{p[k]=prev[0];p.manual={...p.manual,[k]:prev[1]};delete historyByPage.get(p)[k];draw()}));
  for(const item of items){
   const b=button('',()=>change(p,k,item.text));if(item.label)b.append(el('strong',item.label));b.append(document.createTextNode(item.text));b.setAttribute('aria-pressed',item.text===p[k]);node.append(b)
  }
 }
}
let delay;
for(const [id,k] of [['title','heading'],['body','body']])$(id).addEventListener('input',()=>{
 const p=current();if(!p)return;mark(p,k);if(k==='body')suggestions.delete(p);
 clearTimeout(delay);delay=setTimeout(()=>{if(p===current())renderAdvice(p)},240)
});

function keyword(p){
 const src=p.n?p.heading+' '+p.body:p.heading+' '+raw.value.slice(0,150);
 const best=lex.map(([r,k])=>[src.search(r),k]).filter(([i])=>i>=0).sort((a,b)=>a[0]-b[0]);
 return best[0]?.[1]||''
}
function fileMatch(p){
 const text=(p.heading+' '+p.body).toLowerCase(),keys=terms(text);
 return pics.map((item,i)=>[keys.reduce((s,k)=>s+(item.name?.toLowerCase().includes(k)?k.length:0),0),i]).filter(([n])=>n>0).sort((a,b)=>b[0]-a[0])[0]?.[1]
}
function link(url,name){const a=el('a',name);a.href=url;a.target='_blank';a.rel='noreferrer noopener';return a}
async function findImages(q){
 if(cache.has(q))return cache.get(q);
 const url='https://commons.wikimedia.org/w/api.php?'+new URLSearchParams({action:'query',generator:'search',gsrnamespace:6,gsrsearch:q+' filetype:bitmap',gsrlimit:12,prop:'imageinfo',iiprop:'url|extmetadata|mime|size',iiextmetadatafilter:'Artist|LicenseShortName|LicenseUrl',iiurlwidth:1600,format:'json',origin:'*'});
 const res=await fetch(url,{credentials:'omit',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(14000)});
 if(!res.ok)throw Error();
 const json=await res.json();if(json.error)throw Error();
 let list=[];
 for(const f of Object.values(json.query?.pages||{}).sort((a,b)=>a.index-b.index)){
  const info=f.imageinfo?.[0],m=info?.extmetadata,license=m?.LicenseShortName?.value||'';
  if(!info||!/^image\/(jpeg|png|webp)$/.test(info.mime)||info.width<880||info.width/info.height<1.05||info.width/info.height>2.8||!/^((CC BY(-SA)? [0-9.]+)|CC0|Public domain)$/i.test(license))continue;
  const src=info.thumburl||info.url;
  if(!/^https:\/\/(thumb|upload)\.wikimedia\.org\//.test(src)||!info.descriptionurl.startsWith('https://commons.wikimedia.org/'))continue;
  const author=(m.Artist?.value||'').replace(/<[^>]*>/g,' ').replace(/\s+/g,' ').trim().slice(0,145);
  if(!author&&/CC BY/.test(license))continue;
  list.push({url:info.descriptionurl,src,author,license,terms:m.LicenseUrl?.value||'',name:f.title.replace(/^File:/,''),w:info.width,h:info.height})
 }
 list=list.slice(0,6);cache.set(q,list);return list
}
async function loadImage(src){
 const img=new Image();img.referrerPolicy='no-referrer';img.crossOrigin='anonymous';img.src=src;await img.decode();return img
}
function cite(row){return [row.name,row.author,row.license,row.terms,row.url,'Wikimedia Commons · 示意配图，版面中可能有裁切'].filter(Boolean).join('\n')}
const file=el('input');file.type='file';file.hidden=true;file.accept='image/jpeg,image/webp,image/png';file.id='pageFile';media.before(file);
let adding;
file.onchange=async()=>{
 const f=file.files[0],p=adding;file.value='';if(!f||!p)return;
 if(f.size>30*1024*1024){$('saveMsg').textContent='请选择 30 MB 以内的图片。';return}
 const url=URL.createObjectURL(f);
 try{const img=await loadImage(url);if(p===current())setPic(p,{img,name:f.name,file:f})}
 catch{$('saveMsg').textContent='图片无法读取，请改用 PNG、JPG 或 WebP。'}
 finally{URL.revokeObjectURL(url)}
};
function setPic(p,item){
 if(p!==current()||p.art)return;
 const patch={customPhoto:item,photo:''};
 if(!valid({...p,...patch})){$('saveMsg').textContent='加入此图后文字放不下，请先精简本页。';return}
 Object.assign(p,patch);mark(p,'photo');draw()
}
function choose(p,value){
 const patch={customPhoto:null,photo:value};
 if(valid({...p,...patch})){Object.assign(p,patch);mark(p,'photo');draw()}
 else{draw();$('saveMsg').textContent='切换后文字放不下，已保留原设置。'}
}
$('pickPhoto').onchange=()=>choose(current(),$('pickPhoto').value);
function mediaUI(p){
 media.replaceChildren();media.hidden=$('pickPhoto').hidden=!!p.art;if(p.art)return;
 const sel=$('pickPhoto'),rec=fileMatch(p);
 sel.options[0].textContent=pics.length?'按导入顺序配图':'尚未添加图片';
 pics.forEach((item,i)=>sel.options[i+2].textContent=(i===rec?'推荐 · ':'')+(item.name||'配图 '+(i+1)));
 if(p.customPhoto){sel.add(new Option('本页 · '+p.customPhoto.name,'custom'));sel.value='custom'}
 const grid=el('div',null,'photoGrid'),line=el('small'),panel=el('div',null,'imageSearch');
 const add=button('自己上传',()=>{adding=p;file.click()});
 const web=button('联网找图',()=>{panel.hidden=!panel.hidden;if(!panel.hidden){if(keyword(p))run();else query.focus()}});
 media.append(add,web,button('不配图',()=>choose(p,'-1')),line,grid,panel);
 const picked=p.customPhoto;
 if(picked?.url)line.append(link(picked.url,'示意图来源 ↗'),document.createTextNode(' · '+picked.license+' · 署名见 PPT 备注'));
 else line.textContent='联网仅向维基共享资源发送搜索词。配图只用于示意。';
 const thumb=(item,cb,pressed)=>{const b=button('',cb),img=item.img.cloneNode();img.alt=item.name||'上传的配图';if(item.img.src.startsWith('blob:')){const c=el('canvas');c.width=160;c.height=90;c.getContext('2d').drawImage(item.img,0,0,160,90);img.src=c.toDataURL()}b.title=img.alt;b.append(img);b.setAttribute('aria-pressed',pressed);grid.append(b)};
 if(picked)thumb(picked,()=>{},true);
 for(let i=0;i<pics.length;i++)thumb(pics[i],()=>choose(p,String(i)),!picked&&p.photo===String(i));
 panel.hidden=true;const row=el('div'),query=el('input'),msg=el('small'),results=el('div',null,'webResults');
 query.placeholder='输入景物、产品或场景关键词';query.value=keyword(p)||terms(p.heading+' '+p.body).slice(0,2).join(' ');query.maxLength=48;query.setAttribute('aria-label','图片搜索词');
 const search=button('搜索',run);row.append(query,search);panel.append(row,msg,results);
 query.onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();run()}};
 let turn=0;
 async function run(){
  let q=query.value.trim();if(!q)return;
  const token=++turn;msg.textContent='正在查找相关图片…';results.replaceChildren();
  try{
   const items=await findImages(q);if(token!==turn||current()!==p)return;
   msg.textContent=items.length?'点击图片应用，使用前请核对来源与许可。':'没有合适的图片，请换个词或自己上传。';
   for(const item of items){
    const card=el('div'),img=el('img'),b=button('',async()=>{
      msg.textContent='正在载入原图…';
      try{const pic=await loadImage(item.src);if(panel.isConnected)setPic(p,{...item,img:pic,credit:cite(item)})}catch{msg.textContent='这张图片无法读取，请换一张。'}
    });
    img.referrerPolicy='no-referrer';img.alt=item.name;img.loading='lazy';img.src=item.src;img.onerror=()=>{card.remove();if(!results.children.length)msg.textContent='图库图片加载失败，请重试或上传。'};
    b.title=item.name;b.append(img);card.append(b,link(item.url,item.license+' ↗'));results.append(card)
   }
  }catch{if(token===turn)msg.textContent='图库暂时不可用，请稍后再试或自己上传。'}
 }
}
const help='自动匹配各页标题、正文和文件名相关的图片，保留手动修改。';
$('webAll').onchange=()=>{$('bulkTip').textContent=$('webAll').checked?'向维基共享资源发送识别出的通用场景词。按页选图，署名写入备注，发布前请核对图片与许可。':help};
let running=false;
$('applyAdvice').onclick=async()=>{
 if(running)return;
 const deck=decks[selected],online=$('webAll').checked,pages=deck.pages;
 const orig=pages.slice(),before=orig.map(p=>({...p})),ready=[],seen=new Set();
 running=true;$('applyAdvice').disabled=true;$('restoreAdvice').disabled=true;
 let words=0,photos=0,skipped=0;const log=$('bulkFeedback');
 try{
  for(let i=0;i<pages.length;i++){
   let p=orig[i];if(p.art||/^待补充/.test(p.body)){skipped++;ready.push(p);continue}
   let a=getAdvice(p),r={...p};
   if(!p.manual?.heading&&(i||!sourceTopic)&&a.titles[0]&&valid({...r,heading:a.titles[0]})){r.heading=a.titles[0];words++}
   if(!p.manual?.body){
    const plan=a.bodies.find(x=>/分点讲|更精简|副标题|连贯表述/.test(x.label)&&valid({...r,body:x.text}));
    if(plan){r.body=plan.text;words++}
   }
   if(!p.manual?.photo&&!p.customPhoto&&p.photo!=='-1'){
    const own=fileMatch(p),key=keyword(p);
    if(own!=null&&valid({...r,photo:String(own)})){r.photo=String(own);photos++}
    else if(online&&key){
     log.textContent='正在匹配第 '+(i+1)+' 页 · '+key;
     try{
      const items=await findImages(key),item=items.find(x=>!seen.has(x.url));
      if(item){const pic={...item,credit:cite(item),img:await loadImage(item.src)};if(valid({...r,customPhoto:pic})){r.customPhoto=pic;seen.add(pic.url);photos++}}
     }catch{}
    }
   }
   ready.push(r)
  }
  if(deck!==decks[selected]||pages!==deck.pages||pages.length!==before.length||pages.some((p,i)=>Object.keys({...p,...before[i]}).some(k=>before[i][k]!==p[k]))||$('results').hidden){log.textContent='原稿已经改变，已保留最新编辑，请重新匹配。';return}
  if(words||photos){undo.set(deck,{old:pages,after:ready.map(p=>({...p}))});deck.pages=ready;draw()}
  log.textContent='采用 '+words+' 处文案、'+photos+' 张配图。'+(skipped?'跳过 '+skipped+' 页效果稿或待补页。':'')+'未匹配的内容保持原样。'
 }finally{running=false;$('applyAdvice').disabled=false;$('restoreAdvice').disabled=false}
};
$('restoreAdvice').onclick=()=>{
 const d=decks[selected],snapshot=undo.get(d);if(!snapshot||d.pages.length!==snapshot.old.length)return;
 d.pages.forEach((p,i)=>{for(const k of ['heading','body','photo','customPhoto'])if(p[k]===snapshot.after[i]?.[k])p[k]=snapshot.old[i][k];suggestions.delete(p);historyByPage.delete(p)});
 undo.delete(d);draw();$('bulkFeedback').textContent='已撤回整套推荐。'
};
window.refreshAdvice=(p,d)=>{
 $('bulkFeedback').textContent='';bulk.hidden=d.pages.every(x=>x.art);
 $('restoreAdvice').hidden=!undo.has(d);
 renderAdvice(p);mediaUI(p)
};
window.refreshTopics=schedule;
})();

