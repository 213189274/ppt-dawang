/* PPT 大王 • 作品与素材浏览。所有预览只使用当前页面已有的图。 */
(()=>{
'use strict';
function startReader(){
if(window.dawangReaderReady)return;
window.dawangReaderReady=true;
const get=id=>document.getElementById(id),one=(q,n=document)=>n.querySelector(q),all=(q,n=document)=>Array.from(n.querySelectorAll(q));
const make=(tag,cl,txt)=>{const n=document.createElement(tag);if(cl)n.className=cl;if(txt!=null)n.textContent=txt;return n};
const paths={zoom:'M16.5 16.5 21 21 M10.5 7v7 M7 10.5h7 M18.5 10.5a8 8 0 1 1-16 0 8 8 0 1 1 16 0Z',close:'M5.5 5.5 18.5 18.5 M5.5 18.5 18.5 5.5',arrow:'m10 5 7 7-7 7',save:'M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4',search:'M17 17 21 21 M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 0 1 15 0Z',expand:'M4 9V4h5 M15 4h5v5 M20 15v5h-5 M4 15v5h5',square:'M3 4h18v16H3z M3 10h18 M11 10v10',play:'m7 4 12 8-12 8z',pause:'M8 5v14 M16 5v14',shapes:'M3 3h8v8H3z M17.5 3 22 11h-9z M3 17.5a4 4 0 1 1 8 0 4 4 0 0 1-8 0Z M14 14h7v7h-7z'};
function glyph(k){
 const s=document.createElementNS('http://www.w3.org/2000/svg','svg'),p=document.createElementNS(s.namespaceURI,'path');
 s.setAttribute('viewBox','0 0 24 24');s.setAttribute('aria-hidden','true');s.setAttribute('class','dwGlyph');p.setAttribute('d',paths[k]);s.append(p);return s
}
const button=(id,text,fn,k,desc)=>{const e=make('button','dwButton');e.type='button';if(id)e.id=id;if(k)e.append(glyph(k));if(text)e.append(document.createTextNode(text));if(desc){e.setAttribute('aria-label',desc);e.title=desc}e.onclick=fn;return e};
const watch=(n,fn,props={childList:true})=>{if(!n)return;const ob=new MutationObserver(fn);ob.observe(n,props);return ob};
const small=matchMedia('(max-width: 760px)'),quiet=matchMedia('(prefers-reduced-motion: reduce)');
const cap=(x,a,b)=>Math.min(b,Math.max(a,x));
const related=(host,k)=>{
   const line=make('div','dwNext'),l=make('span','',k),r=make('div');line.append(l,r);host.append(line);
   return (data)=>{
     const key=data.map(d=>d.title).join('|');if(line.dataset.set===key)return;
     line.dataset.set=key;line.hidden=data.length===0;r.replaceChildren();
     for(const d of data){
       const pick=button('','',()=>{host.scrollTop=0;d.go()});
       const im=new Image();im.alt='';im.loading='lazy';im.decoding='async';im.src=d.src;
       pick.append(im,make('span','',d.title));pick.title=d.title;r.append(pick)
     }
   }
 };
const theatre=get('showcase'),screen=get('board'),panel=get('designViewer'),ref=get('ref');
const command=(a,b)=>{const tb=make('div','dwCommands');tb.append(a,b);return tb};
const sheet=make('dialog','dwLens');sheet.id='dwLens';sheet.setAttribute('aria-label','大图预览');
const area=make('div','dwGlass'),view=make('canvas'),zoomStatus=make('output'),exit=button('dwDone','收起',()=>sheet.close(),'close'),note=make('span');
area.append(view);area.setAttribute('tabindex','0');area.setAttribute('aria-label','拖动查看细节，按加减键缩放');
const top=make('div','dwGlassTop'),ctrl=make('div','dwGlassTools');
const scaleDown=button('dwMinus','−',()=>magnify(-.5),null,'缩小'),scaleUp=button('dwPlus','+',()=>magnify(.5),null,'放大'),reset=button('dwFull','适合屏幕',()=>setZoom(1),'expand');
zoomStatus.setAttribute('aria-live','polite');ctrl.append(scaleDown,zoomStatus,scaleUp,reset);top.append(note,exit);sheet.append(top,area,ctrl);document.body.append(sheet);
let z=1,x=0,y=0,base=1,bh=1,openSource,expander,pointers=new Map(),lastTap=0,startAt,dragging;
const midpoint=()=>{let [a,b]=[...pointers.values()],r=area.getBoundingClientRect();return !a?{x:0,y:0,d:0}:{x:(a.x+(b?.x??a.x))/2-r.left-r.width/2,y:(a.y+(b?.y??a.y))/2-r.top-r.height/2,d:b?Math.max(1,Math.hypot(a.x-b.x,a.y-b.y)):0}};
function draw(){
 const w=area.clientWidth,h=area.clientHeight;if(!w||!h)return;
 base=Math.min(w,h*view.width/view.height);bh=base*view.height/view.width;
 const dx=Math.max(0,(base*z-w)/2),dy=Math.max(0,(bh*z-h)/2);
 x=cap(x,-dx,dx);y=cap(y,-dy,dy);
 view.style.width=base+'px';view.style.height=bh+'px';view.style.transform='translate3d('+x+'px,'+y+'px,0) scale('+z+')';
 scaleDown.disabled=z<=1;scaleUp.disabled=z>=6;zoomStatus.textContent=Math.round(z*100)+'%';area.classList.toggle('wide',z>1);
}
function setZoom(k,c={x:0,y:0},d=c){
 const f=cap(k,1,6)/z;
 x=d.x+(x-c.x)*f;y=d.y+(y-c.y)*f;z=cap(k,1,6);draw()
}
function magnify(step){setZoom(z+step)}
function enlarge(src,trigger,label){
 if(!src?.width||!src?.height||(src.tagName==='IMG'&&!src.naturalWidth))return;
 openSource=src;expander=trigger;note.textContent=label||src.alt||src.getAttribute('aria-label')||'查看大图';
 view.width=src.naturalWidth||src.width;view.height=src.naturalHeight||src.height;
 view.getContext('2d').drawImage(src,0,0);pointers.clear();lastTap=0;z=1;x=y=0;
 sheet.showModal();area.focus({preventScroll:true});setZoom(small.matches?2:1.65)
}
sheet.addEventListener('close',()=>{pointers.clear();view.width=1;view.height=1;openSource=null;if(expander?.isConnected)expander.focus({preventScroll:true})});
new ResizeObserver(()=>{if(sheet.open)draw()}).observe(area);
area.addEventListener('pointerdown',e=>{
 if(e.button!==0)return;area.setPointerCapture(e.pointerId);pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});
 if(pointers.size===1){startAt=midpoint();dragging=false}else dragging=true
});
area.addEventListener('pointermove',e=>{
 if(!pointers.has(e.pointerId))return;const c=midpoint();pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});const d=midpoint();
 if(c.d||Math.hypot(d.x-startAt.x,d.y-startAt.y)>6)dragging=true;
 if(dragging)setZoom(c.d?z*d.d/c.d:z,c,d)
});
function up(e){if(!pointers.has(e.pointerId))return;
 const c=midpoint();pointers.delete(e.pointerId);
 if(!pointers.size&&!dragging&&e.type==='pointerup'){
  if(performance.now()-lastTap<340&&lastTap){setZoom(z>1.15?1:2.5,c);lastTap=0}else lastTap=performance.now()
 }}
for(const type of ['pointerup','pointercancel','lostpointercapture'])area.addEventListener(type,up);
area.addEventListener('wheel',e=>{e.preventDefault();const r=area.getBoundingClientRect();setZoom(z*Math.exp(-e.deltaY*.0025),{x:e.clientX-r.left-r.width/2,y:e.clientY-r.top-r.height/2})},{passive:false});
sheet.addEventListener('keydown',e=>{
 e.stopPropagation();if(e.key==='Escape'){e.preventDefault();sheet.close();return}
 if(e.ctrlKey||e.metaKey)return;
 if(e.key==='+'||e.key==='=')magnify(.25);else if(e.key==='-')magnify(-.25);
 else if(e.key==='0')setZoom(1);
 else if(e.key.startsWith('Arrow')){x+=({'ArrowLeft':64,'ArrowRight':-64}[e.key]||0);y+=({'ArrowUp':64,'ArrowDown':-64}[e.key]||0);draw()}else return;e.preventDefault()
});
function copyBlock(id,zoom){
 const wrap=make('section','dwLegend');wrap.id=id;
 const h=make('h3'),p=make('p'),row=make('div');row.append(h,zoom);wrap.append(row,p);
 return (Object.assign(wrap,{fill(title,body){h.textContent=title||'';p.textContent=body||'';p.hidden=!body;h.hidden=!title;}}))
}
function center(rail,active){
 if(!active||!rail?.clientWidth)return;
 const a=active.getBoundingClientRect(),r=rail.getBoundingClientRect();
 if(a.left<r.left+6||a.right>r.right-6)rail.scrollTo({left:rail.scrollLeft+a.left-r.left+(a.width-r.width)/2,behavior:quiet.matches?'instant':'smooth'})
}
function tapPic(src,zoom,blocked=()=>false){
 let down,moved,last=0;
 src.addEventListener('pointerdown',e=>{if(!e.isPrimary){moved=true;return}down=[e.clientX,e.clientY];moved=false});
 src.addEventListener('pointermove',e=>{if(down&&Math.hypot(e.clientX-down[0],e.clientY-down[1])>8)moved=true});
 src.addEventListener('pointercancel',()=>{moved=true});
 src.addEventListener('click',e=>{if(moved||blocked())return;if(!e.detail||performance.now()-last>350)zoom.click();last=performance.now()})
}
if(theatre&&screen){
 const zoom=button('zoomWork','放大',()=>enlarge(screen,zoom),'zoom','放大当前页'),legend=copyBlock('dwWorkText',zoom);
 screen.after(legend);tapPic(screen,zoom,()=>theatre.classList.contains('projecting'));
 get('saveWork')?.prepend(glyph('save'));
 get('saveWork')?.setAttribute('title','下载整套作品，含讲解备注');
 const rail=get('slides'),reco=related(theatre,'其他精选作品');
 function update(){
  if(theatre.hidden)return;
  let page;try{page=shown?.pages[chosenSlide]}catch{}
  const title=page?.heading||screen.getAttribute('aria-label');
  legend.fill(title,page?.body);
  if(small.matches&&typeof exhibits!=='undefined'){
   const from=exhibits.findIndex(d=>d[2]===get('showName').textContent);
   reco([1,2,3].map(i=>(i+from)%exhibits.length).map(i=>({title:exhibits[i][2],src:fronts[i].src,go:()=>showDeck(i,0)})))
  }
  zoom.title=title?'放大查看'+title:'放大当前页';
  [...rail.children].forEach((b,j)=>{b.dataset.index=String(j+1).padStart(2,'0');b.setAttribute('aria-label','第 '+(j+1)+' 页 '+b.title)});
  requestAnimationFrame(()=>center(rail,one('.on',rail)))
 }
 watch(screen,update,{attributeFilter:['aria-label']});watch(theatre,update,{attributeFilter:['hidden','class']});
 theatre.addEventListener('close',()=>{if(openSource===screen)sheet.close()});
 theatre.addEventListener('keydown',e=>{if(e.key==='Home'||e.key==='End'){e.preventDefault();(e.key==='Home'?rail.firstElementChild:rail.lastElementChild)?.click()}});
 update()
}
// 公开作品的下载沿用原页按钮；选用后先同步原列表的当前页。
if(panel){
 const art=one(':scope > img',panel),strip=get('previewStrip'),rail=one('.previewRail',panel);
 const zoom=button('zoomCase','放大',()=>enlarge(art,zoom,one('strong',panel).textContent+' · '+art.alt),'zoom'),txt=copyBlock('dwCaseText',zoom);
 const dl=button('dwCaseDownload','下载 PPTX',()=>send(1),'save'),use=button('dwCaseUse','用这页创作',()=>send(0)),actions=command(dl,use);
 const close=get('closePreview');close.setAttribute('aria-label','关闭预览');close.replaceChildren(glyph('close'));
 art.after(txt);panel.append(actions);
 tapPic(art,zoom);let selected=null,origin=null,index=0;
 const similar=related(panel,'接着看'),pending=make('div','dwAwait');
 const msg=make('span');const retry=button('dwAgain','重试',()=>{art.src=art.src;wait()});
 pending.append(msg,retry);pending.hidden=true;art.before(pending);
 function wait(){
   if(!panel.open)return;
   art.fetchPriority='high';let fresh=art.complete&&!!art.naturalWidth;
   const failed=art.complete&&!art.naturalWidth;
   pending.hidden=fresh;art.classList.toggle('waiting',!fresh);
   msg.textContent=failed?'本页暂时无法显示':'图片载入中…';retry.hidden=!failed;
   zoom.disabled=!fresh;
 }
 art.addEventListener('load',wait);art.addEventListener('error',wait);
 document.addEventListener('click',e=>{
  const target=e.target.closest('.sampleHero');
  if(target){origin=target.closest('article');selected=null}
 },true);
 function send(i){
  if(!selected||!origin?.isConnected)return;
  const links=all('.sampleActions button, .sampleActions a',origin);
  const source=links[i];if(!source||source.disabled)return;
  all('.sampleStrip button',origin)[index]?.click();
  if(i===0)panel.close();source.click();
  if(i===1&&source.tagName==='BUTTON'){
    dl.disabled=source.disabled;
    const state=one(':scope >small:last-child',origin);
    const done=watch(source,()=>{dl.disabled=source.disabled;if(!source.disabled){done.disconnect();dl.textContent='下载 PPTX';dl.prepend(glyph('save'));if(panel.open&&state?.textContent)txt.querySelector('p').textContent=state.textContent}},{attributeFilter:['disabled']});
    if(source.disabled)dl.textContent='正在导出…';else done.disconnect()
  }
 }
 function sync(){
  if(!panel.open)return;
  let pages=[];try{pages=publicExamples}catch{}
  wait();
  const part=art.getAttribute('src');
  selected=origin&&pages.find(e=>e.pages.some(p=>p.url===part)&&e.title===one('strong',panel).textContent);
  actions.hidden=!selected||!origin?.isConnected;
  if(!actions.hidden){
    index=selected.pages.findIndex(p=>p.url===part);
    const page=selected.pages[index];
    txt.fill(page.label,page.copy||selected.lead);
    dl.title='下载《'+selected.title+'》整套图片版 PPTX';
    use.title='用《'+selected.title+'》的'+page.label+'页创作';
    const link=one('.sampleActions a',origin);
    dl.disabled=!!all('.sampleActions button',origin)[1]?.disabled;
    if(link)dl.title=link.title||dl.title;
    if(small.matches){
      let group=all('article:not([hidden])',origin.parentElement);
      const pos=group.indexOf(origin);group=group.slice(pos+1).concat(group.slice(0,pos));
      const rel=group.sort((a,b)=>Number(b.dataset.lane===selected.lane)-Number(a.dataset.lane===selected.lane)).slice(0,3);
      similar(rel.map(c=>({title:one('h3',c).textContent,src:one('.sampleHero img',c).src,go:()=>{one('.sampleHero',c).click()}})))
    }
  }else {txt.fill(art.alt,'');similar([])}
  [...strip.children].forEach((b,i)=>{b.dataset.index=String(i+1).padStart(2,'0')});
  requestAnimationFrame(()=>center(strip,one('[aria-pressed="true"]',strip)))
 }
 watch(art,sync,{attributeFilter:['src','alt']});watch(panel,sync,{attributeFilter:['open']});
 panel.addEventListener('close',()=>{if(openSource===art)sheet.close();selected=origin=null});
 sync()
}
if(ref&&get('zoomPic')){
 const btn=get('zoomPic'),pic=get('picture');
 let start;
 btn.onclick=()=>enlarge(one('img',pic),btn,get('refname').textContent);
 pic.addEventListener('touchstart',e=>{start=e.touches.length===1?e.touches[0]:null},{passive:true});
 pic.addEventListener('touchend',e=>{
  if(!start)return;const dx=e.changedTouches[0].clientX-start.clientX,dy=e.changedTouches[0].clientY-start.clientY;start=null;
  if(Math.abs(dx)>42&&Math.abs(dx)>Math.abs(dy)*1.5)get(dx<0?'nextPic':'backPic').click()
 },{passive:true});
 const stat=make('span','dwRefCount');stat.setAttribute('role','status');get('close').after(stat);
 const toolbar=make('div','dwRefTop');ref.prepend(toolbar);toolbar.append(get('close'),stat);
 watch(pic,()=>{const img=one('img',pic);btn.hidden=!img;let n=0,i=0;
  try{n=gallerySet.length;i=gallerySet.indexOf(active)}catch{}
  stat.textContent=n>1&&i>=0?(i+1)+' / '+n:'';
  get('backPic').hidden=get('nextPic').hidden=n<2;
  get('browseNav').hidden=n<2&&!img;
 });
 ref.addEventListener('close',()=>{if(sheet.open)sheet.close()})
}

const titles=(typeof publicExamples==='undefined'?[]:publicExamples);
const store='dawang-marked-decks-v1';
let stars=new Set();
try{for(const a of JSON.parse(localStorage.getItem(store)||'[]'))if(titles.some(t=>t.title===a))stars.add(a)}catch{}
function installSearch(){
 const list=get('caseCollection'),group=get('collection'),see=get('viewAll');
 if(!list||!group)return;
 const bar=make('div','dwFind'),search=make('label','dwQuery'),filter=make('input'),report=make('span','dwHits'),empty=make('p','dwNoMatch'),box=make('div','dwRun');
 let saved=false;
 filter.type='search';filter.maxLength=80;filter.placeholder='搜标题、场景或页内内容';filter.setAttribute('aria-label','搜索案例集');filter.id='dwSearch';
 const only=button('dwSaved','收藏',()=>{saved=!saved;apply()});
 search.append(glyph('search'),filter);bar.append(search,only,report);report.setAttribute('role','status');group.insertBefore(bar,list);
 const clear=button('dwReset','查看全部',()=>{filter.value='';saved=false;one('[data-kind=""]',get('collectionTabs'))?.click();apply()});
 box.append(empty,clear);list.after(box);
 function decorate(card){
  const title=one('h3',card)?.textContent;
  if(!title||one('.dwStar',card))return;
  const save=button('','',()=>{
    if(stars.has(title))stars.delete(title);else stars.add(title);
    try{localStorage.setItem(store,JSON.stringify([...stars]))}catch{}
    apply()
  });
  save.classList.add('dwStar');
  const icon=glyph('close');one('path',icon).setAttribute('d','M5.5 4A1.5 1.5 0 0 1 7 2.5h10A1.5 1.5 0 0 1 18.5 4v17L12 16.5 5.5 21Z');
  save.append(icon);card.append(save)
 }
 function apply(){
  const words=filter.value.trim().toLowerCase().split(/\s+/);
  let count=0;
  const showCards=!group.hidden;
  for(const card of all('#deckGrid article,#caseCollection article')){
    const title=one('h3',card)?.textContent;
    const liked=stars.has(title);decorate(card);
    const im=one('.sampleHero img',card);
    if(im&&!im.dataset.reader){im.dataset.reader='true';im.decoding='async';im.addEventListener('load',()=>card.classList.add('dwReady'));if(im.complete&&im.naturalWidth)card.classList.add('dwReady')}
    const b=one('.dwStar',card);if(!b)continue;
    b.setAttribute('aria-pressed',String(liked));b.title=(liked?'取消收藏':'收藏')+'《'+title+'》';b.setAttribute('aria-label',b.title);
    if(card.parentNode!==list)continue;
    const deck=titles.find(t=>t.title===title),txt=[title,deck?.scene,deck?.lead,...(deck?.pages.map(p=>p.copy+' '+p.label)||[])].join(' ').toLowerCase();
    card.hidden=(saved&&!liked)||!words.every(k=>txt.includes(k));if(!card.hidden)count++
  }
  if(showCards){const first=one('article:not([hidden]) .sampleHero img',list);if(first){first.fetchPriority='high';first.loading='eager'}}
  const total=stars.size;only.setAttribute('aria-pressed',String(saved));only.textContent='已收藏'+(total?' '+total:'');
  report.textContent=showCards?count+' 套':'';
  box.hidden=!showCards||count>0;
  empty.textContent=saved&&!total?'点封面右上角的书签，就能把作品留在这里。':'没找到符合条件的作品。';
  const label=one('span',see);
  if(label)label.textContent=showCards?'收起案例':'全部案例';
 }
 watch(list,apply);watch(get('deckGrid'),apply);watch(group,apply,{attributeFilter:['hidden']});filter.oninput=apply;filter.onsearch=apply;apply();
 see.addEventListener('click',()=>requestAnimationFrame(()=>{
   if(!group.hidden)group.scrollIntoView({block:'start',behavior:quiet.matches?'instant':'smooth'})
 }));
 const fromNav=one('#mainNav a[href="#featured"]');
 fromNav?.addEventListener('click',e=>{
  e.preventDefault();if(group.hidden)see.click();
  if(location.hash!=='#collection')location.hash='collection';
  group.scrollIntoView({block:'start',behavior:'instant'})
 });
 const browse=document.createElement('a');browse.href='#collection';browse.textContent='';browse.id='dwOpenCases';browse.setAttribute('aria-label','按内容搜索案例集');browse.prepend(glyph('search'));
 browse.onclick=e=>{e.preventDefault();fromNav?.click();if(!group.hidden)filter.focus({preventScroll:true})};
 const menu=get('menuToggle');
 const pref=button('dwMobilePrefs','模型设置',()=>get('preferences')?.click());
 get('mainNav')?.append(pref);
 if(menu)menu.before(browse)
}
installSearch();
function prepareHome(){
 const top=get('top'),wall=get('wall');if(!top||!wall)return;
 const films=all('video',wall);
 let stopped=false;
 const pause=button('dwPlayback','',()=>{
   stopped=!stopped;
   const film=one('video.active',wall);
   if(film&&stopped)film.pause();else if(film&&!quiet.matches)film.play().catch(()=>{});
   playback()
 });
 const playback=()=>{pause.replaceChildren(glyph(stopped?'play':'pause'));pause.setAttribute('aria-label',stopped?'继续轮播':'暂停轮播');pause.title=pause.getAttribute('aria-label')};
 playback();one('.filmNav',top)?.prepend(pause);
 for(const film of films){
  film.addEventListener('play',()=>{if(stopped||get('dwMobile')?.open)film.pause()});
  film.addEventListener('error',()=>{pause.hidden=!!one('video.active',wall)?.error});
  film.addEventListener('loadeddata',()=>{pause.hidden=false});
 }
 document.addEventListener('dawang:phone-parts',()=>one('video.active',wall)?.pause());
 setTimeout(()=>{
  const phone=get('dwMobile');
  if(phone?.open)one('video.active',wall)?.pause();
  phone?.addEventListener('close',()=>{if(!stopped&&!quiet.matches&&!document.body.dataset.page&&top.getBoundingClientRect().bottom>0)one('video.active',wall)?.play().catch(()=>{})})
 },0);
 watch(get('reel'),()=>{const f=one('video.active',wall);pause.hidden=!!f?.error;if(stopped)f?.pause()},{subtree:true,attributeFilter:['aria-pressed']});
 const observer=new MutationObserver(()=>decoratePicks());observer.observe(get('picks'),{childList:true});
 function decoratePicks(){for(const [i,b]of all('#picks button').entries()){
   const im=one('img',b);if(im){im.fetchPriority=i===0?'high':'auto';im.decoding='async'}
   if(!one('.dwPickInfo',b)){
    const k=[3,2,5][i];let cat='';
    try{cat=exhibits[k][1]+' · '+(exhibits[k][4].length+1)+' 页'}catch{}
    b.append(make('span','dwPickInfo',cat));
   }
 }}
 decoratePicks();
 // Keep the current slide readable while the next group decodes.
 if(typeof showDeck==='function'&&!showDeck.dwBusy){
   const open=showDeck,loading=make('div','dwBusy','正在载入作品…');loading.setAttribute('role','status');loading.hidden=true;document.body.append(loading);let seq=0;
   showDeck=async function(...a){
     const n=++seq,t=setTimeout(()=>{if(n===seq)loading.hidden=false},320);
     try{return await open(...a)}finally{clearTimeout(t);if(n===seq)loading.hidden=true}
   };showDeck.dwBusy=true
 }
}
prepareHome();
const localLink=one('#mainNav a[href*="/parts/index.html"]');
if(localLink){
 localLink.classList.add('dwStock');
 const phone=localLink.cloneNode(true);phone.id='dwMobileStock';phone.textContent='美化素材库';phone.prepend(glyph('shapes'));get('menuToggle').before(phone);
 if(localLink.href.startsWith('http://127.0.0.1:')&&!['127.0.0.1','localhost'].includes(location.hostname)){
   for(const link of [phone,localLink])link.addEventListener('click',e=>{
    if(!small.matches&&!/Android|iPhone|iPad|iPod/i.test(navigator.userAgent))return;
    e.preventDefault();
    document.dispatchEvent(new CustomEvent('dawang:phone-parts',{detail:localLink.href}))
   })
 }
}
}
if(!document.getElementById('designViewer')&&document.readyState!=='complete')document.addEventListener('DOMContentLoaded',startReader,{once:true});
else startReader();
})();

/* 新绘的无字矢量件。这里不读取工作台、不发送图片，也不需要安装。 */
(()=>{
'use strict';
const itemSets=[
 ['宽蒙层','单边留白|两侧入夜|半幅柔光|居中透景','把蒙层压在照片上，文字放在颜色较实的一边。'],
 ['图文过渡','纸页翻角|内湾留白|墨带分界|半透明折面','右侧留图，左侧放小标题和两到三行说明。'],
 ['斜切','一道切口|双带交叠|三联斜窗|交叉开口','斜边沿画面里的建筑、道路或设备轮廓排。'],
 ['局部压暗','左下聚光|圆形避让|上角暗场|中央字带','把较暗的区域对准文字，不要盖住主体。'],
 ['底部过渡','白雾浅坡|靛色海面|双层弧岸|斜向收尾','照片铺满页面，下沿接图名、来源或结论。'],
 ['照片框','描金一角|胶片取景|折页留边|双面夹片','框的中间透明，照片放在下一层。'],
 ['异形边框','拱窗|邮票齿边|两角圆弧|六面取景','将照片裁成与内沿接近的形状，再叠上边框。'],
 ['证书框','衬纸细金|四角铜扣|双页对展|绶带封签','把证书原件放在框内，保留署名和落款。'],
 ['多图陈列','中心与四景|一横三竖|左右对读|错页相册','用大图交代整体，其余位置放过程和细节。'],
 ['放大导航','浮签|下垂页角|圆章定位|侧翼分段','放大当前章节，投影时也能看清讲到哪一部分。'],
 ['导航栏','细线标记|书签分栏|接力箭头|悬空标签','点选当前章节，同款可以改栏目数。'],
 ['标题衬底','短划引题|透色斜尾|双线页眉|对折题头','标题放在主色带上，页眉的边缘与正文对齐。'],
 ['图上题签','左端折角|悬挂短签|右侧长签|注释引线','叠在照片的空处，为人物、对象或步骤留出题名。'],
 ['图下题签','中央落签|脚注双线|左右分区|斜切编号','让题签与照片等宽，留一行写图名或时间。'],
 ['底部总结条','中间提亮|引号开头|两段收束|顺势上扬','最下方留给一句结论，数字可放在独立色块上。'],
 ['核心技术','中心与四端|三环相扣|分层剖面|一图双注','主体放中间，外围标技术环节或实测参数。'],
 ['表格','首列分组|两列对比|重点列|分段表头','把数据贴在底板上方，按行对齐。'],
 ['时间轴','渐高折线|河湾节点|中轴交替|里程站台','填入实际日期，再把每段经历的照片放在对应节点旁。'],
 ['发展规划','三阶段上行|并行任务|双线汇合|阶梯目标','每一段写清时间、任务和交付物。']
];
const names=itemSets.map(x=>x[0]);
const entry=itemSets.flatMap(([cat,tips,help],kind)=>tips.split('|').map((name,j)=>({name,cat,kind,j,help,id:'M'+String(kind*4+j+1).padStart(2,'0')})));
const tones=['#2D5DAD','#1F766B','#C09851','#922F44','#284966','#705594','#b9dce5','#e4d3a7','#bacfc6','#dabac6','#C2C5E0','#F9F5E8'];
const photos=['key-reading-wide.jpg','key-vase-wide.jpg','key-field-wide.jpg','key-lamp.jpg','key-ocean-wide.jpg','key-paper-wide.jpg'];
const cover=[0,1,2,3,4],frames=[5,6,7,8],headers=[9,10],trim=[11,12,13,14];
const $=q=>document.querySelector(q),el=(tag,cl,txt)=>{const n=document.createElement(tag);n.className=cl||'';if(txt)n.textContent=txt;return n};
const escape=s=>String(s).replace(/[&<>"']/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&apos;'}[m]));
const mix=(rgb,to='ffffff',f=.5)=>'#'+[0,2,4].map(i=>Math.round(parseInt(rgb.slice(i+1,i+3),16)*(1-f)+parseInt(to.slice(i,i+2),16)*f).toString(16).padStart(2,'0')).join('');
const seq=(n,f)=>Array.from({length:n},(_,i)=>f(i)).join('');
const thumbs={"key-field-wide.jpg":"data:image/webp;base64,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","key-lamp.jpg":"data:image/webp;base64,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","key-ocean-wide.jpg":"data:image/webp;base64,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","key-paper-wide.jpg":"data:image/webp;base64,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","key-reading-wide.jpg":"data:image/webp;base64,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","key-vase-wide.jpg":"data:image/webp;base64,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"};
let uid=0,own='',times=Array(5).fill('');
function render(d,{tone=tones[(d.kind*3+d.j)%6],count=5,focus=1,show=false,strength=1,dates=[],mini=true}={}){
 const k=d.kind,v=d.j,A=tone,B=mix(A,'ffffff',.79),D=mix(A,'10223a',.47),L=mix(A,'ffffff',.44),G='#d4ad65',W='#ffffff';
 const h=headers.includes(k)?190:trim.includes(k)?176:k===7?790:k===15||k===16?650:k>=17?510:frames.includes(k)?636:675;
 const key=show?'v'+(++uid)+'-':'m-';
 const mark=s=>'url(#'+key+s+')',attr=(c,a=1,w=0)=>' '+(w?'fill="none" stroke="'+c+'" stroke-width="'+w+'" stroke-linejoin="round" stroke-linecap="round"':'fill="'+c+'"')+(a===1?'':' opacity="'+a+'"');
 const rect=(x,y,w,h,c,r=0,a=1,b=0)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'"'+attr(c,a,b)+'/>';
 const path=(d,c,w=0,a=1)=>'<path d="'+d+'"'+attr(c,a,w)+'/>';
 const line=(x,y,r,s,c=A,w=4,a=1)=>path('M'+x+' '+y+'L'+r+' '+s,c,w,a);
 const circle=(x,y,r,c=A,w=0,a=1)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'"'+attr(c,a,w)+'/>';
 const grad=(id,stops,xy='x1="0" y1="0" x2="1" y2="0"',type='linearGradient')=>{
    defs+='<'+type+' id="'+key+id+'" '+xy+'>'+stops.map(([p,c,a=1])=>'<stop offset="'+p+'" stop-color="'+c+'" stop-opacity="'+a+'"/>').join('')+'</'+type+'>';
    return mark(id)
 };
 const full=(c,a=1)=>rect(0,0,1200,h,c,0,a);
 const image=(shape,x,y,w,z,i=0)=>{
   if(!show)return '';
   const id=key+'crop'+(++uid);defs+='<clipPath id="'+id+'">'+shape+'</clipPath>';
   return '<g clip-path="url(#'+id+')"><rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+z+'" fill="#b5c8cc"/><image href="'+escape(own||(mini&&thumbs[photos[(d.j+d.kind+i)%photos.length]])||photos[(d.j+d.kind+i)%photos.length])+'" x="'+x+'" y="'+y+'" width="'+w+'" height="'+z+'" preserveAspectRatio="xMidYMid slice"/></g>'
 };
 let body='',base='',defs='';
 const sky=grad('s',[[0,D],[.57,A],[1,mix(A,'ffffff',.18)]]),fade=grad('f',[[0,A,.96],[.4,A,.82],[1,A,0]]),gold=grad('g',[[0,'#b58c47'],[.5,'#f6e5b2'],[1,'#b38b4b']]),vert='x1="0" y1="1" x2="0" y2="0"';
 const pad=(x,y,w,z,i=0,r=0,c=W,b=6)=>{
   const shape=rect(x,y,w,z,W,r);base+=image(shape,x,y,w,z,i);return rect(x,y,w,z,c,r,1,b)
 };
 const node=(x,y,r=16,c=G)=>circle(x,y,r+6,W)+circle(x,y,r,c)+circle(x,y,r/2,W);
 if(cover.includes(k))base+=image(full(W),0,0,1200,h);
 if(k===0){
   if(v===0)body=full(grad('west',[[0,D,.97],[.28,A,.89],[.8,A,0]]));
   if(v===1)body=full(grad('both',[[0,D,.97],[.32,A,.04],[.58,A,0],[1,D,.97]]));
   if(v===2)body=full(grad('light',[[0,W,.98],[.3,W,.93],[.7,B,0]],'x1="0" y1=".3" x2="1" y2=".61"'));
   if(v===3)body=full(grad('shade',[[0,A,0],[.45,A,.08],[1,D,.95]],'cx=".65" cy=".43" r=".76"','radialGradient'));
 }
 if(k===1){
  if(!v)body=path('M0 0H580L437 570L520 675H0Z',W)+path('M437 570L520 675L552 547Z',L)+path('M437 570L580 0H640L552 547Z',A,0,.26);
  if(v===1)body=path('M0 0H740Q290 342 670 675H0Z',mix(A,'ffffff',.97))+path('M765 -2Q300 341 693 677',B,13)+path('M787 0Q319 342 723 675',gold,4);
  if(v===2)body=path('M0 0H692L586 137L632 248L558 374L604 528L540 675H0Z',fade)+path('M0 0H569Q505 175 519 273T407 675H0Z',A,0,.85)+path('M601 0Q524 176 543 276T428 675',G,5);
  if(v===3)body=path('M0 0H556L721 675H0Z',B,0,.93)+path('M555 0L715 675H807L605 0Z',A,0,.43)+path('M0 0H475L661 675H0Z',W,0,.9);
 }
 if(k===2){
  if(v===0)body=path('M0 0H720L475 675H0Z',sky)+path('M741 0 496 675',G,6);
  if(v===1)body=path('M0 0H415L661 675H0Z',A,0,.92)+path('M520 0H603L850 675H766Z',L,0,.62)+path('M428 0 674 675',W,12);
  if(v===2)body=path('M538 -8 292 687M913 -8 667 687',W,17)+path('M548 12 477 213M819 462 745 666',A,6);
  if(v===3)body=path('M365 0H834L673 333L831 675H381L537 333Z',W,0,.97)+path('M349 0 519 333 364 675M852 0 692 333 851 675',gold,5);
 }
 if(k===3){
  const radial=['cx=".06" cy=".9" r=".71"','cx=".63" cy=".49" r=".61"','cx=".93" cy=".01" r=".65"'][v];
  body=v===3?full(grad('strip',[[0,D,0],[.25,D,.1],[.43,D,.78],[.6,D,.82],[.91,D,0]],vert)):
  full(grad('rad',v===1?[[0,D,0],[.42,D,0],[1,D,.88]]:[[0,D,.98],[.35,D,.81],[1,D,0]],radial,'radialGradient'));
 }
 if(k===4){
  if(v===0)body=full(grad('f2',[[0,mix(A,'ffffff',.85)],[.21,W,.9],[.62,W,0]],'x1=".5" y1="1" x2=".41" y2="0"'));
  if(v===1)body=full(grad('sea',[[0,D],[.14,D,.96],[.38,A,.52],[.82,A,0]],vert));
  if(v===2)body=path('M0 468Q605 682 1200 452V675H0Z',A,0,.66)+path('M0 524Q700 640 1200 469V675H0Z',W)+path('M0 506Q645 651 1200 456',gold,5);
  if(v===3)body=path('M0 441 1200 606V675H0Z',B,0,.92)+path('M0 525 1200 406V675H0Z',sky)+path('M0 506 1200 388',G,7);
 }


 if(k===5){
   if(v===0)body=pad(32,32,1136,572,0,0,A,5)+path('M14 192V14H364M837 622H1186V436',gold,14)+path('M40 54H98M1104 579H1162',G,5);
   if(v===1)body=pad(10,40,1180,556,0,5,D,12)+rect(4,4,1192,55,D)+rect(4,577,1192,55,D)+seq(30,i=>rect(14+i*39.5,18,24,24,B,3)+rect(14+i*39.5,593,24,24,B,3));
   if(v===2)body=pad(12,12,1176,555,0,4,W,16)+rect(5,557,1190,72,B)+path('M1041 557H1195V629H1090Z',sky)+path('M1041 557V629H1090Z',D);
   if(v===3)body=pad(28,30,1144,576,0,35,A,6)+rect(60,13,176,34,sky,17)+rect(968,590,176,34,sky,17)+path('M1085 32H1155Q1171 32 1172 54V115M28 513V578Q28 603 55 603H106',gold,8);
 }
 if(k===6){
   let outline;
   if(v===0)outline='M80 616V319C80 115 312 16 600 16S1120 115 1120 319V616Z';
   if(v===1)outline='M24 26'+seq(24,()=>'h16q8 23 16 0h16')+seq(12,()=>'v16q-23 8 0 16v16')+seq(24,()=>'h-16q-8 -23 -16 0h-16')+seq(12,()=>'v-16q23 -8 0 -16v-16')+'Z';
   if(v===2)outline='M24 18H880Q1176 18 1176 305V618H321Q24 618 24 316Z';
   if(v===3)outline='M16 318 180 16H1020L1184 318 1020 620H180Z';
   base+=image(path(outline,W),12,12,1176,612);
   body=path(outline,sky,18)+path(outline,B,4);
   if(v===3)body+=path('M64 318 189 84M1011 552 1136 318',gold,6);
 }
 if(k===7){
  const frame=(x,y,w,r,i=0)=>pad(x,y,w,r,i,0,D,18)+rect(x+15,y+15,w-30,r-30,gold,0,1,5);
  if(v===0)body=frame(16,16,1168,758)+rect(56,56,1088,678,B,0,1,10)+rect(204,767,792,14,gold);
  if(v===1)body=pad(15,15,1170,760,0,0,B,12)+path('M10 123V10H166M1034 10H1190V123M10 667V780H166M1034 780H1190V667',gold,17)+path('M30 95V30H120M1080 30H1170V95M30 695V760H120M1080 760H1170V695',A,5);
  if(v===2)body=frame(20,23,540,744)+frame(640,23,540,744,1)+seq(6,i=>rect(544,109+i*112,112,15,gold,7));
  if(v===3)body=frame(30,16,1140,756)+path('M947 8H1091V222L1019 182L947 222Z',A)+circle(1019,92,51,gold)+circle(1019,92,41,D,2);
 }
 if(k===8){
  const cell=(x,y,w,z,i,r=6)=>pad(x,y,w,z,i,r,A,5);
  if(v===0)body=cell(7,8,262,302,0)+cell(7,326,262,302,1)+cell(285,8,630,620,2)+cell(931,8,262,302,3)+cell(931,326,262,302,4);
  if(v===1)body=cell(8,10,1184,325,0)+seq(3,i=>cell(8+i*400,351,384,275,i+1))+path('M40 332h192M968 332h192',G,8);
  if(v===2)body=cell(7,18,479,600,0,24)+cell(714,18,479,600,1,24)+line(600,95,600,542,A,3)+circle(600,318,27,sky)+circle(600,318,13,W);
  if(v===3)body=cell(17,147,411,439,0)+cell(453,16,332,454,1)+cell(810,176,371,434,2)+rect(453,491,332,42,sky,5)+rect(17,84,411,42,B,5);
 }
 if(headers.includes(k)){
   const f=Math.min(count-1,focus),big=k===9,slot=1120/(count+(big?.57:0));let x=40;
   if(!v)body=line(20,137,1180,137,L,3)+circle(16,137,7,A)+circle(1184,137,7,A);
   if(v===1)body=rect(18,32,1164,104,B,6);
   if(v===2&&big)body=line(15,105,1185,105,A,4);
   for(let i=0;i<count;i++){
     let selected=f===i,w=slot*(1+(big&&selected?.57:0)),cx=x+w/2;
     if(!v)body+=selected?(big?rect(x+5,14,w-10,129,sky,13)+rect(cx-27,154,54,6,gold,3):rect(x,127,w,16,A,8)):rect(x+6,52,w-12,67,B,5);
     if(v===1)body+=selected?path('M'+(x+4)+' 17H'+(x+w-4)+'V'+(big?167:137)+'L'+cx+' '+(big?137:151)+'L'+(x+4)+' '+(big?167:137)+'Z',sky):i===0||i-1===f?'':line(x,51,x,112,L,3);
     if(v===2)body+=big?(selected?circle(cx,94,83,sky)+circle(cx,94,74,gold,3):rect(x+6,65,w-12,80,B,40)):path('M'+x+' 40h'+(w-25)+'l25 47-25 47h-'+(w-25)+'l24 -47Z',selected?sky:B);
     if(v===3)body+=big?path('M'+(x+12)+' '+(selected?14:45)+'h'+(w-6)+'l-22 '+(selected?144:94)+'h-'+(w-6)+'Z',selected?sky:B):rect(x+4,42,w-8,96,selected?sky:B,48);
     x+=w
   }
 }
 if(k===11){
   if(!v)body=rect(17,36,24,104,sky,3)+rect(51,36,7,104,G)+rect(73,36,1109,104,fade,0,.22);
   if(v===1)body=path('M0 30H1024L929 146H0Z',fade)+path('M0 30H123L32 146H0Z',A)+path('M155 30 64 146',gold,9);
   if(v===2)body=line(15,141,1187,141,A,5)+line(18,157,780,157,G,3)+rect(13,24,117,95,sky,4);
   if(v===3)body=path('M4 9H944L1010 123H76Z',sky)+path('M76 123H1010L974 166H34Z',B)+path('M4 9V120L34 166L76 123Z',D);
 }
 if(k===12){
   if(v===0)body=path('M14 18H920L865 133H14Z',sky)+path('M14 133H91V172Z',D)+path('M936 18 881 133',gold,7);
   if(v===1)body=rect(212,35,776,134,A,9)+seq(2,i=>rect(281+618*i,0,22,58,gold,6));
   if(v===2)body=rect(210,22,990,132,fade,2,.8)+path('M412 22H1200V154H343Z',A,0,.92)+rect(1154,22,13,132,G);
   if(v===3)body=node(20,142,11,A)+path('M34 142H152L245 43H398',A,5)+rect(393,12,791,121,sky,19);
 }
 if(k===13){
   if(v===0)body=path('M20 32H1180L1118 144H82Z',sky)+path('M123 161H1077',gold,5);
   if(v===1)body=path('M14 22H1186M14 149H518',A,5)+circle(537,149,8,G);
   if(v===2)body=rect(0,29,1200,109,B)+rect(0,29,247,109,sky)+path('M993 29V138',A,3);
   if(v===3)body=path('M6 16H231L157 161H6Z',sky)+path('M250 16H1195V161H176Z',B)+path('M220 139 274 32',G,6);
 }
 if(k===14){
   if(v===0)body=rect(0,17,1200,142,grad('centre',[[0,D,0],[.21,D],[.5,A],[.79,D],[1,D,0]]))+path('M264 18H936',gold,5);
   if(v===1)body=rect(5,20,1180,136,B,8)+path('M48 111Q48 43 102 39V59Q73 65 74 86H105V130H48ZM122 111Q122 43 176 39V59Q147 65 148 86H179V130H122Z',A);
   if(v===2)body=path('M0 16H760L689 160H0Z',sky)+path('M785 16H1200V160H714Z',B);
   if(v===3)body=path('M0 28H836Q1100 28 1200 0V176H0Z',sky)+path('M800 176Q1080 137 1200 35V176Z',L,0,.47)+path('M946 176Q1119 113 1200 51',gold,5);
 }


 if(k===15){
  if(v===0)body=path('M161 127H1039M161 523H1039M323 125L877 525M323 525 877 125',L,6)+seq(4,i=>rect(i%2?858:6,i>1?441:41,336,166,B,21)+rect(i%2?890:40,i>1?437:37,168,11,A,5))+circle(600,325,201,W)+circle(600,325,176,sky)+circle(600,325,158,gold,4);
  if(v===1)body=seq(3,i=>circle(247+i*353,327,211,[A,G,D][i],24)+circle(247+i*353,327,173,[B,'#eee7d8',B][i]))+seq(3,i=>line(242+i*353,18,242+i*353,133,i===1?G:A,5)+node(242+i*353,23,13,A));
  if(v===2)body=seq(3,i=>path('M49 '+(146+i*163)+'l340 -126 340 126-340 126Z',[sky,L,B][i])+line(590,145+i*163,1146,145+i*163,D,3)+node(663,145+i*163,12)+rect(786,65+i*163,367,57,B,8));
  if(v===3)body=rect(12,63,669,524,B,25)+rect(29,80,635,490,A,22,1,4)+path('M472 210H682L789 105H1184M260 425H687L789 537H1184',A,5)+node(472,210)+node(260,425)+rect(800,126,381,100,B,10)+rect(800,407,381,100,B,10);
 }
 if(k===16){
   const ys=[15,132,231,330,429,528,633],xs=v===1?[12,236,712,1188]:[12,276,504,732,960,1188];
   body=rect(12,15,1176,618,B,6,.28)+seq(5,i=>i%2===0?rect(12,ys[i+1],1176,99,B,0,.6):'');
   if(v===0)body+=rect(12,132,264,501,A,0,.17);
   if(v===2)body+=rect(511,35,214,604,A,9,.13);
   body+=rect(12,15,1176,117,sky,4);
   if(v===1)body+=rect(712,15,476,117,L);
   if(v===3)body+=rect(276,71,912,61,L)+line(276,71,1188,71,W,4);
   body+=seq(xs.length-2,i=>line(xs[i+1],v===3&&(i===1||i===3)?71:15,xs[i+1],132,W,4)+line(xs[i+1],132,xs[i+1],633,L,2,.61));
   body+=seq(5,i=>line(!v&&i%2===1?276:12,ys[i+1],1188,ys[i+1],L,2))+line(12,633,1188,633,A,5);
   if(v===2)body+=rect(504,5,228,640,G,10,1,6);
 }
 if(k===17){
  const poses=[[[69,385],[318,316],[574,327],[862,178],[1132,145]],[[67,286],[313,151],[601,254],[899,364],[1133,209]],[[93,251],[342,251],[600,251],[855,251],[1106,251]],[[71,279],[319,279],[562,279],[825,279],[1123,279]]][v];
  const road=['M16 408 69 385 318 316 574 327 862 178 1132 145 1192 118','M0 356Q31 321 67 286C142 203 220 151 313 151S476 173 601 254S789 364 899 364S1052 288 1133 209Q1175 162 1200 126','M10 251H1190','M10 279H1190'][v];
  body=path(road,v===1?B:A,v===1?64:7)+path(road,v===1?A:G,3);
  if(v===3)body+=line(10,302,1190,302,A,3);
  for(const [i,[x,y]]of poses.entries()){
    const b=v===2?(i%2?140:-140):v===3?-110:v===1?(i<3?-73:73):i%2?61:-64;
    const left=Math.max(8,Math.min(1014,x-89)),top=y+b+(b>0?0:-59);
    body+=line(x,y,x,y+b,A,4)+node(x,y,19,i===4?G:A)+rect(left,top,178,59,i===4?sky:B,v===3?3:15);
    if(dates[i])body+='<text x="'+(left+89)+'" y="'+(top+40)+'" font-family="Arial, sans-serif" font-size="'+(dates[i].length>7?23:29)+'" font-weight="600" text-anchor="middle" fill="'+(i===4?W:D)+'">'+escape(dates[i])+'</text>'
  }
 }
 if(k===18){
   if(v===0)body=seq(3,i=>path('M'+(i*387+6)+' '+(231-i*104)+'h293l93 118-93 119h-293l92 -119Z',[B,L,sky][i])+circle(179+387*i,287-i*104,23,W,4));
   if(v===1)body=rect(25,36,1150,420,L,0,.12)+seq(6,i=>line(25+i*230,36,25+i*230,456,L,3))+seq(4,i=>rect(40+[0,180,374,695][i],64+i*99,[320,573,473,419][i],69,[A,L,D,sky][i],34)+node([325,758,850,1113][i],98+i*99,13,G));
   if(v===2)body=path('M19 91H320Q410 91 512 254T726 418H1182M19 418H298Q396 418 512 254T731 91H1182',L,12)+circle(512,254,120,sky)+circle(512,254,111,gold,5)+seq(4,i=>rect(i%2?806:20,i<2?27:354,360,128,B,18)+circle(i%2?821:357,i<2?91:418,18,A));
   if(v===3)body=seq(4,i=>rect(14+i*295,335-95*i,282,147+95*i,[B,L,A,D][i],8)+rect(14+i*295,308-95*i,282,18,gold,7)+line(76+295*i,266-79*i,76+i*295,318-95*i,A,5)+node(76+i*295,266-79*i,13,A));
 }
 const id='xmlns="http://www.w3.org/2000/svg" width="1200" height="'+h+'" viewBox="0 0 1200 '+h+'"';
 return '<svg '+id+' role="img" aria-label="'+d.name+'"><defs>'+defs+'</defs>'+base+'<g opacity="'+strength+'">'+body+'</g></svg>'
}

const mobile=el('dialog','dwMobile');mobile.id='dwMobile';mobile.setAttribute('aria-label','美化素材库');
mobile.innerHTML='<div class="mpHead"><button id="mpBack" type="button" aria-label="返回"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9"><path d="M15 4 7 12l8 8"/></svg></button><strong>美化素材库</strong><button type="button" id="mpTool">本机完整版</button></div>'+
'<div id="mpLocal" hidden><p>在存有素材的电脑上，打开 PPT 大王操作台，点“美化素材库”即可查看全部素材。</p><button type="button">复制官网地址</button></div>'+
'<div id="mpHome"><div class="mpHeads"><label><svg viewBox="0 0 24 24" aria-hidden="true" class="dwGlyph"><circle cx="10.6" cy="10.6" r="7.6"/><path d="m16 16 5 5"/></svg><input id="mpQ" type="search" maxlength="50" aria-label="查找素材" placeholder="搜蒙层、导航、三联或编号"></label><button type="button" id="mpFilter" aria-expanded="false" aria-controls="mpCats">全部分类</button></div><div id="mpCats" role="group" aria-label="按用途筛选"></div><div class="mpRow"><h2 id="mpTitle">全部素材</h2><span id="mpTotal" role="status"></span><button type="button" id="mpTry" aria-pressed="true">看原件</button></div><section id="mpGrid"></section><p id="mpNo" hidden>没有找到相关素材。<button type="button">显示全部</button></p></div>'+
'<div id="mpEdit" hidden><div id="mpView"></div><div class="mpRow mpName"><h2></h2><span></span></div><p id="mpHelp"></p><div class="mpRow mpSwitch"><button type="button" id="mpPreview"></button><button type="button" id="mpPhoto">用我的照片试</button><button type="button" id="mpClear" hidden>移除照片</button><input type="file" id="mpFile" accept="image/png,image/jpeg,image/webp" hidden><button type="button" id="mpRestore">恢复原样</button></div>'+
'<div id="mpDates" hidden><label>填写实际年份或月份，留空可下载无字版</label><div></div></div><div id="mpNav"><div class="mpRow"><span>栏目数</span><button type="button" id="mpLess" aria-label="减少栏目">−</button><output id="mpN"></output><button type="button" id="mpMore" aria-label="增加栏目">+</button></div><div class="mpRow"><span>当前章</span><div id="mpFocus"></div></div></div>'+
'<div class="mpRow mpTone"><strong>换色</strong><button id="mpInk" type="button"><i></i><span></span></button><input id="mpColor" type="color" aria-label="自选颜色"></div><div id="mpColors"></div>'+
'<label class="mpRow" id="mpOpacity"><span>不透明度</span><input type="range" min="10" max="100" value="100" step="1" aria-label="不透明度"><output></output></label>'+
'<h3>同类款式</h3><div id="mpMoreLike"></div><p id="mpNotice" role="status"></p></div>'+
'<div class="mpFoot" hidden><button type="button" id="mpSvg">下载 SVG</button><button type="button" id="mpPng">下载透明 PNG</button></div>';
document.body.append(mobile);
const m=k=>mobile.querySelector('#mp'+k),f=mobile.querySelector('.mpFoot'),level=m('Opacity').querySelector('input');
let filter=-1,chosen=null,show=true,over=true,color='',alpha=1,count=5,focus=1,scroll=0,lastPick;
const nav=n=>{const b=el('button','',n);b.type='button';return b};
const photoUsed=()=>chosen&&(cover.includes(chosen.kind)||frames.includes(chosen.kind));
const setPressed=(b,s)=>b.setAttribute('aria-pressed',String(s));
const change=h=>{try{history.pushState({mobilePart:h},'',h)}catch{}};
const homeHash='#elements';
const notice=()=>photoUsed()?'下载的是透明素材，预览照片不会一起保存。':'下载的是无字素材，可在 PPT 里加文字。';
function choose(n){
 filter=n;const a=m('Cats').children[n+1];[...m('Cats').children].forEach(b=>setPressed(b,b===a));
 m('Filter').setAttribute('aria-expanded','false');m('Cats').classList.remove('open');m('Filter').textContent='全部分类';
 m('Cats').scrollLeft=Math.max(0,a.offsetLeft-m('Cats').offsetLeft-12);
 m('Title').textContent=n<0?'全部素材':names[n];m('Q').value='';list()
}
for(const [i,t]of ['全部',...names].entries()){
 const b=nav(t);b.onclick=()=>choose(i-1);m('Cats').append(b)
}
m('Filter').onclick=()=>{
 const on=m('Cats').classList.toggle('open');m('Filter').setAttribute('aria-expanded',on);m('Filter').textContent=on?'收起分类':'全部分类'
};
m('Try').onclick=()=>{show=!show;setPressed(m('Try'),show);m('Try').textContent=show?'看原件':'看效果';list()};
function card(a,side=false){
 const box=nav(''),pic=el('div','mpPic'),c=el('div','mpCaption');
 pic.classList.toggle('mpBare',!(show&&cover.includes(a.kind)));pic.innerHTML=render(a,{show:side?over:show,tone:side?color:undefined});
 c.append(el('strong','',a.name),el('span','',a.cat));
 box.append(pic,c);box.dataset.kind=String(a.kind);box.dataset.id=a.id;box.title=a.id+' · '+a.name;setPressed(box,chosen===a);
 box.onclick=()=>{
   if(!side){scroll=m('Home').scrollTop;lastPick=box;change(homeHash+'-'+a.id)}
   else if(history.state?.mobilePart)history.replaceState({mobilePart:homeHash+'-'+a.id},'',homeHash+'-'+a.id);
   edit(a,side)
 };
 return box
}
function list(){
 let q=m('Q').value.toLowerCase().trim().split(/\s+/);
 const a=entry.filter(a=>(filter<0||filter===a.kind)&&q.every(t=>(a.id+a.cat+a.name+a.help).toLowerCase().includes(t)));
 if(filter<0&&q[0]==='')a.sort((a,b)=>((a.j-b.j)||([0,2,1,4,9,10,8,5,6,7,11,12,13,14,3,15,16,17,18].indexOf(a.kind)-[0,2,1,4,9,10,8,5,6,7,11,12,13,14,3,15,16,17,18].indexOf(b.kind))));
 m('Grid').replaceChildren(...a.map(t=>card(t)));
 m('Total').textContent=a.length+' 款';m('No').hidden=!!a.length;m('Home').scrollTop=0
}
m('Q').oninput=list;m('No').querySelector('button').onclick=()=>choose(-1);
function opt(){return{tone:color,count,focus,show:over,strength:alpha,dates:times,mini:false}}
for(let i=0;i<5;i++){
 const input=el('input');input.type='text';input.placeholder=String(i+1);input.maxLength=10;input.setAttribute('aria-label','节点 '+(i+1)+' 的日期');
 input.oninput=()=>{times[i]=input.value.trim().replace(/[^0-9年月日.一至—-]/g,'');m('View').innerHTML=render(chosen,opt());m('Notice').textContent=times.some(Boolean)?'下载文件会保留你填入的日期。':notice()};
 input.onblur=()=>{input.value=times[i]};m('Dates').querySelector('div').append(input)
}
function related(){
 const others=entry.filter(t=>t.kind===chosen.kind);
 m('MoreLike').replaceChildren(...others.map(t=>card(t,true)))
}
function paint(){
 const view=m('View');view.classList.toggle('mpBare',!photoUsed()||!over);view.classList.toggle('mpFull',cover.includes(chosen.kind)||frames.includes(chosen.kind));
 view.innerHTML=render(chosen,opt());
 m('Ink').querySelector('i').style.backgroundColor=color;m('Color').value=color;m('Ink').querySelector('span').textContent=color.toUpperCase();
 [...m('Colors').children].forEach(b=>setPressed(b,b.title.toLowerCase()===color.toLowerCase()));
 m('Preview').textContent=over?'看原件':'看效果';m('Preview').hidden=m('Photo').hidden=!photoUsed();m('Clear').hidden=!own||!photoUsed();
 m('Opacity').querySelector('output').textContent=Math.round(100*alpha)+'%';level.value=Math.round(100*alpha);
 m('Dates').hidden=chosen.kind!==17;
 if(!m('Dates').hidden)m('Notice').textContent=times.some(Boolean)?'下载文件会保留你填入的日期。':notice();
 m('Nav').hidden=!headers.includes(chosen.kind);
 if(!m('Nav').hidden){
   m('N').textContent=count;m('More').disabled=count>=8;m('Less').disabled=count<=3;
   m('Focus').replaceChildren(...Array.from({length:count},(_,i)=>{const b=nav(String(i+1));setPressed(b,i===focus);b.onclick=()=>{focus=i;paint()};return b}))
 }
}
function defaultOpt(){over=show;color=tones[(chosen.kind*3+chosen.j)%6];alpha=1;count=5;focus=1}
function edit(a,keep=false){
 chosen=a;m('Home').hidden=true;m('Edit').hidden=f.hidden=false;
 m('Edit').querySelector('h2').textContent=a.name;m('Edit').querySelector('.mpName span').textContent=a.cat+' · '+a.id;
 m('Help').textContent=a.help;m('Local').hidden=true;m('Notice').textContent=notice();
 if(!keep)defaultOpt();paint();related();m('Edit').scrollTop=0;
 m('Back').focus({preventScroll:true})
}
m('More').onclick=()=>{count=Math.min(count+1,8);paint()};
m('Less').onclick=()=>{count=Math.max(count-1,3);focus=Math.min(focus,count-1);paint()};
m('Preview').onclick=()=>{over=!over;paint();related()};
m('Photo').onclick=()=>m('File').click();
function forget(){if(own)URL.revokeObjectURL(own);own='';m('File').value=''}
m('Clear').onclick=()=>{forget();paint();related()};
m('File').onchange=async e=>{
 const f=e.target.files[0];if(!f)return;
 if(!/^image\/(png|jpeg|webp)$/.test(f.type)||f.size>32*1024*1024){m('Notice').textContent='请选择 32 MB 以内的 PNG、JPG 或 WebP 图片。';return}
 const temp=URL.createObjectURL(f),img=new Image();img.src=temp;
 try{await img.decode();if(!mobile.open||!chosen){URL.revokeObjectURL(temp);return}
   forget();own=temp;over=true;paint();related();m('Notice').textContent=notice()
 }catch{URL.revokeObjectURL(temp);m('Notice').textContent='这张照片无法显示，请换一张。'}
};
m('Restore').onclick=()=>{defaultOpt();if(chosen.kind===17){times.fill('');m('Dates').querySelectorAll('input').forEach(i=>i.value='')}paint();related()};
m('Ink').onclick=()=>m('Color').click();
m('Color').oninput=e=>{color=e.target.value;paint()};m('Color').onchange=related;
for(const t of tones){const b=nav('');b.title=t;b.setAttribute('aria-label','选用 '+t);b.style.setProperty('--ink',t);b.onclick=()=>{color=t;paint();related()};m('Colors').append(b)}
level.oninput=e=>{alpha=e.target.value/100;paint()};
let from=null;
m('View').addEventListener('touchstart',e=>{from=e.touches.length===1?e.touches[0]:null},{passive:true});
m('View').addEventListener('touchend',e=>{
 if(!from)return;let dx=e.changedTouches[0].clientX-from.clientX,dy=e.changedTouches[0].clientY-from.clientY;from=null;
 if(Math.abs(dx)>43&&Math.abs(dx)>1.5*Math.abs(dy))m('MoreLike').children[(chosen.j+(dx<0?1:3))%4]?.click()
},{passive:true});


async function save(kind){
 if(!chosen)return;
 const t=chosen,svg=render(t,{...opt(),show:false}),blob=new Blob([svg],{type:'image/svg+xml;charset=utf-8'});
 const download=b=>{
   const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=t.name+'-'+t.id+'.'+kind;mobile.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),45000)
 };
 if(kind==='svg'){download(blob);return}
 const src=URL.createObjectURL(blob),img=new Image();img.src=src;m('Png').disabled=true;
 try{
   await img.decode();const c=document.createElement('canvas');c.width=2400;c.height=Math.round(2400*img.naturalHeight/img.naturalWidth);
   c.getContext('2d').drawImage(img,0,0,c.width,c.height);
   const b=await new Promise(done=>c.toBlob(done,'image/png'));if(!b)throw Error();download(b);c.width=0
 }catch{m('Notice').textContent='PNG 没有导出成功，请下载 SVG。'}
 finally{m('Png').disabled=false;URL.revokeObjectURL(src)}
}
m('Svg').onclick=()=>save('svg');m('Png').onclick=()=>save('png');
m('Tool').onclick=()=>{m('Local').hidden=!m('Local').hidden};
m('Local').querySelector('button').onclick=async e=>{
 const u=location.origin+location.pathname;
 try{await navigator.clipboard.writeText(u);e.target.textContent='已复制'}catch{e.target.textContent=u}
};
function home(){
 chosen=null;f.hidden=m('Edit').hidden=true;m('Home').hidden=false;m('Local').hidden=true;
 m('Home').scrollTop=scroll;
 m('View').replaceChildren();m('MoreLike').replaceChildren();
 if(lastPick?.isConnected)lastPick.focus({preventScroll:true})
}
function route(){
 const a=location.hash.match(/^#elements(?:-(M\d\d))?$/);if(!a){if(mobile.open)mobile.close();return}
 const record=entry.find(d=>d.id===a[1]);
 if(!mobile.open){mobile.showModal();if(!m('Grid').childElementCount)choose(-1)}
 if(record){if(chosen!==record)edit(record)}else home()
}
function back(){
 if(!m('Local').hidden){m('Local').hidden=true;return}
 if(history.state?.mobilePart&&history.state.mobilePart===location.hash){history.back();return}
 if(chosen){history.replaceState(null,'',homeHash);home()}
 else{history.replaceState(null,'',location.pathname+location.search);mobile.close()}
}
m('Back').onclick=back;
mobile.addEventListener('cancel',e=>{e.preventDefault();back()});
mobile.addEventListener('close',()=>{if(own){forget();m('Grid').replaceChildren()}m('Edit').hidden=f.hidden=true;m('View').replaceChildren();m('MoreLike').replaceChildren();times.fill('');m('Dates').querySelectorAll('input').forEach(i=>i.value='');chosen=null});
mobile.onkeydown=e=>{if(e.key==='Escape')e.stopPropagation()};
document.addEventListener('dawang:phone-parts',()=>{if(!mobile.open){change(homeHash);route()}});
addEventListener('hashchange',route);addEventListener('popstate',route);
if(location.hash.startsWith(homeHash))route();
})();
