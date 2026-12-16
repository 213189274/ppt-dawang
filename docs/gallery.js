'use strict';
const exhibits=[
 [
  "weave",
  "工艺设计",
  "竹里有光",
  "竹编灯具设计提案",
  [
   [
    "weave1",
    "竹篾编得疏密不同，光就不一样",
    "侧面编密些 · 坐下时不容易直视灯泡\n下沿编疏些 · 让光落到桌面上"
   ],
   [
    "weave2",
    "收口时，怎么让灯罩不变形？",
    "选篾 · 按宽窄和韧性分组，剔除裂篾\n定形 · 沿胎具固定经篾，交错穿入纬篾\n收边 · 压住端头，脱模后检查轮廓和接缝"
   ],
   [
    "weave3",
    "试挂餐灯时，坐下看看会不会挡住对面的人",
    "看对面，留意灯罩是否挡住视线\n看桌面，比较中央和边缘的亮度\n看侧墙，观察投影是否干扰用餐"
   ],
   [
    "weave4",
    "同样的灯泡，换三种灯罩试试",
    "保持吊灯高度不变\n密编 · 桌面会不会太暗？\n中等密度 · 桌面够亮吗？坐着晃眼吗？\n疏编 · 能不能直接看到灯泡？"
   ]
  ]
 ],
 [
  "field",
  "农业项目",
  "稻田巡诊",
  "从空中巡田到地面复核",
  [
   [
    "field1",
    "水稻叶色变浅，先查哪儿？",
    "航拍看范围 · 找出颜色偏浅的田块\n下田看叶片 · 对比叶尖和叶脉的变化\n拔苗看根系 · 同时检查土壤水分\n仅凭叶色，还不能判断原因。"
   ],
   [
    "field2",
    "无人机找位置，农技员查原因",
    "航拍定位 · 拍下全景，标出疑点\n入田核查 · 对照叶片、根系和田间水分\n记录建议 · 按地块编号填写巡诊单"
   ],
   [
    "field3",
    "同一块田，三份记录怎么对得上？",
    "定位图 · 标明地块边界和采集日期\n近景图 · 记下取样位置和叶片症状\n回访单 · 写明建议、复核人和复查时间\n三份记录都填同一个地块编号\n图中的姓名、日期、地块编号及处理建议为虚构例子，仅用于演示记录格式。"
   ],
   [
    "field4",
    "再去巡田，先看上次没解决的问题",
    "回到原来的位置，按相同角度复拍\n长势恢复 · 记下日期，保存前后照片\n仍有异常 · 查施肥和灌水记录，重新取样"
   ]
  ]
 ],
 [
  "ocean",
  "工程技术",
  "深蓝滑翔",
  "水下滑翔机观测方案",
  [
   [
    "ocean1",
    "海面温度相近，水下也一样吗？",
    "观测目标 · 比较不同深度的水温\n采样办法 · 沿同一断面往返观测\n位置校正 · 海流会改变航迹，要保留定位记录\n曲线与各深度的温度读数仅作演示，不是海试实测数据。"
   ],
   [
    "ocean2",
    "滑翔机怎样一边下潜，一边前进？",
    "下潜 · 减小排水体积，浮力小于重力\n滑翔 · 调整俯仰角，机翼在水流中产生升力\n上浮 · 增大排水体积，浮力大于重力\n内部构件和航迹为原理示意，未按实物比例绘制。"
   ],
   [
    "ocean3",
    "怎么把每次测温和水深对上？",
    "统一时间 · 温度和压力记录使用同一时钟\n区分方向 · 根据压力变化分开上浮和下潜记录\n复查异常 · 对照往返数据，保留原始读数"
   ],
   [
    "ocean4",
    "海试结束，怎样复查这批数据？",
    "布放前 · 校准时钟，保存仪器标定记录\n观测中 · 每次出水都核对位置和数据是否完整\n回收后 · 对照独立观测，注明偏差和适用范围"
   ]
  ]
 ]
];
// Feature complete collections only. Keep the three original decks in their original order.
const featureSets=publicExamples.slice(0,3).filter(e=>e.pages.length===3);
for(const {pages,title,scene,lead} of featureSets){
 const key=p=>p.name.slice(0,-4);
 exhibits.push([key(pages[0]),scene,title,lead,pages.slice(1).map(p=>[key(p),p.label,p.copy])])
}
const originalArt=key=>key+((typeof window.localBridge==='string'&&/^(field|ocean)[1-4]?$/.test(key)&&window.losslessGallery)?'.png':'.jpg');
const getImg=key=>{let img=new Image();img.src=originalArt(key);return img};
const fronts=exhibits.map(v=>getImg(v[0]));
let slideNo=0,shown=null,chosenSlide=0,storyCase=0,storyIndex=2,storyStamp=0;
function poster(k){
 slideNo=k;let a=exhibits[k];$('project').textContent=['竹里有光','稻田巡诊','深蓝滑翔','乡村文旅','低轨卫星','东方花器'][k]||a[2];
 $('work').setAttribute('aria-label','查看'+a[2]+'完整作品');
 [...$('wall').children].forEach((img,i)=>img.classList.toggle('active',i===k));
 [...$('reel').children].forEach((b,i)=>{b.classList.toggle('on',k===i);b.setAttribute('aria-pressed',k===i)})
}

exhibits.forEach((s,i)=>{
 let b=el('button',pad(i+1));b.setAttribute('aria-label',s[2]);b.onclick=()=>{poster(i)};$('reel').append(b);
 const v=el('video',null,'featureFilm');
 v.muted=v.defaultMuted=v.playsInline=true;
 v.preload='none';v.setAttribute('aria-hidden','true');
 const key=['light','field','ocean','village','satellite','vase'][i];
 v.dataset.movie=key+'.webm?v=2.6.1';
 v.dataset.cover=i?'key-'+key+'-wide.jpg':'key-lamp.jpg?v=2.6.1';
 $('wall').append(v);
 let item=el('button',s[2]);item.onclick=()=>showStory(i,0);$('trio').append(item)
});
poster(0);
$('prevHero').onclick=()=>{poster((slideNo+fronts.length-1)%fronts.length)};
$('nextHero').onclick=()=>{poster((slideNo+1)%fronts.length)};
(()=>{
 const hero=$('top');
 let origin;
 hero.addEventListener('keydown',e=>{
  if(!['ArrowLeft','ArrowRight'].includes(e.key))return;
  e.preventDefault();poster((slideNo+fronts.length+(e.key==='ArrowRight'?1:-1))%fronts.length)
 });
 const work=$('work');
 work.addEventListener('touchstart',e=>{
  origin=e.touches.length===1?e.touches[0]:null
 },{passive:true});
 work.addEventListener('touchend',e=>{
  if(!origin)return;
  const x=e.changedTouches[0].clientX-origin.clientX,y=e.changedTouches[0].clientY-origin.clientY;
  origin=null;
  if(Math.abs(x)<45||Math.abs(x)<Math.abs(y)*1.5)return;
  if(e.cancelable)e.preventDefault();
  poster((slideNo+fronts.length+(x<0?1:-1))%fronts.length)
 },{passive:false});

})();

const storyTips=[
 ['先交代农技员为什么要把航拍和入田检查放在一起。','叶色变浅只提示位置。放大看叶片和根系，才知道还要查什么。','跟着田埂上的路线，看无人机、农技员和巡诊单各自负责什么。','把三份记录摊开，对照地块编号，检查位置、症状和复查时间。','再去同一块田，长势恢复和仍有异常，要分别记下什么？'],
 ['从一盏竹编餐灯出发，看材料怎样影响用餐时的光线。','一处编得紧，一处编得松。看光从哪里漏出来，就知道为什么。','从选篾到收边，顺着手上的动作看灯罩怎样定形。','坐在桌边试一试。看得清菜吗？看得见对面的人吗？墙上的光影晃不晃眼？','灯泡相同，高度不变。只换灯罩，比较三种编织密度下的光线。'],
 ['先让人看清设备，再讲它在水下能测什么。','沿着海面往下看，水温随深度变化。右侧曲线只演示读图方式。','顺着航迹看浮力怎么变，再放大机翼解释前进的原因。','温度和压力用同一只时钟记录，才能把每次测温和水深对应起来。','把布放前、观测中和回收后要查的事排在同一条时间线上。']
];
function showStory(k,n){$('exampleTarget')?.remove();
 let [key,scene,topic,label,rows]=exhibits[k],all=[[key,topic,label],...rows];
 n=Math.min(n,all.length-1);storyCase=k;storyIndex=n;
 let [id,title]=all[n];if(k>=3&&n)title=topic+" · "+title;$('inside').src=originalArt(id);$('inside').alt=title;
 $('storyTitle').textContent=title;$('storyText').textContent=k<3?storyTips[[1,0,2][k]][n]:all[n][2];$('folioType').textContent=topic+'   /   '+pad(n+1)+' — '+pad(all.length);
 [...$('trio').children].forEach((b,i)=>{b.classList.toggle('active',i===k);b.setAttribute('aria-pressed',i===k)});
 if(!matchMedia('(prefers-reduced-motion: reduce)').matches){
   for(const id of ['inside','storyTitle','storyText'])$(id).animate([{opacity:.4,transform:'translateY(15px)'},{opacity:1,transform:'none'}],{duration:390,easing:'ease-out'})
 }
 $('pageList').replaceChildren();all.forEach(([name,caption],j)=>{let b=el('button',pad(j+1));b.title=caption;b.setAttribute('aria-label',topic+'第'+(j+1)+'页');b.setAttribute('aria-pressed',j===n);b.onclick=()=>showStory(k,j);$('pageList').append(b)})
}
showStory(0,0);
$('bigPicture').onclick=()=>showDeck(storyCase,storyIndex);
$('showAll').onclick=()=>showDeck(storyCase,storyIndex,true);
$('work').onclick=$('viewWork').onclick=()=>showDeck(slideNo,0);
async function showDeck(k,j,project=false){
 let token=++storyStamp;
 try{let d=await exhibit(k);if(token!==storyStamp)return;shown=d}catch{$('viewWork').textContent='图片未载入，请重试';return}
 $('slides').replaceChildren();shown.pages.forEach((p,i)=>{let b=el('button');b.append(preview(p));b.setAttribute('aria-label','案例第'+(i+1)+'页');b.onclick=()=>present(i);$('slides').append(b)});present(j);$('showcase').showModal();if(project)startProjection()
}

async function exhibit(k){
 const [key,scene,topic,label,rows]=exhibits[k];
 const pages=[[key,topic,label],...rows].map(([name,heading,body],n)=>({heading,body,topic,n,art:n?getImg(name):fronts[k]}));
 await Promise.all(pages.map(p=>p.art.decode()));
 return {label:topic,pages}
}
function present(j){
 if(chosenSlide!==j&&!matchMedia('(prefers-reduced-motion: reduce)').matches)
 $('board').animate([{opacity:.55,transform:'translateX('+(chosenSlide<j?22:-22)+'px)'},{opacity:1,transform:'none'}],{duration:280});
 chosenSlide=j;$('showcase').style.setProperty('--current-art','url("'+shown.pages[j].art.src+'")');$('screenCount').textContent=pad(j+1)+' / '+pad(shown.pages.length);const board=$('board');board.width=shown.pages[j].art.naturalWidth||1672;board.height=shown.pages[j].art.naturalHeight||941;render(shown.pages[j],board);$('showName').textContent=shown.label+'   /   '+pad(j+1)+' · '+pad(shown.pages.length);[...$('slides').children].forEach((b,i)=>b.classList.toggle('on',i===j))}

$('exitWork').onclick=()=>$('showcase').close();
$('saveWork').onclick=async()=>{let d=shown;$('saveWork').disabled=true;try{save(await doc(d),d.label+'.pptx')}finally{$('saveWork').disabled=false}};


const theatre=$('showcase'),panel=$('screenBar');
let hidePanel,touchStart;
function revealPanel(){
 if(panel.hidden)return;
 panel.classList.remove('dim');clearTimeout(hidePanel);
 hidePanel=setTimeout(()=>{if(!panel.matches(':focus-within,:hover'))panel.classList.add('dim')},3200)
}
function startProjection(){
 theatre.classList.add('projecting');panel.hidden=false;
 theatre.focus({preventScroll:true});revealPanel();
 if(document.fullscreenEnabled&&theatre.requestFullscreen)theatre.requestFullscreen().catch(()=>{})
}
function stopProjection(){
 if(panel.hidden)return;
 clearTimeout(hidePanel);panel.hidden=true;theatre.classList.remove('projecting');
 if(document.fullscreenElement===theatre)document.exitFullscreen().catch(()=>{});
 if(theatre.open)theatre.focus({preventScroll:true})
}
function advance(step){if(shown){present((chosenSlide+step+shown.pages.length)%shown.pages.length);revealPanel()}}
$('launchDeck').onclick=()=>showDeck(slideNo,0,true);
$('projectDeck').onclick=startProjection;
$('stopDeck').onclick=stopProjection;
$('deckPrev').onclick=()=>advance(-1);
$('deckNext').onclick=()=>advance(1);
theatre.addEventListener('close',stopProjection);
document.addEventListener('fullscreenchange',()=>{if(!document.fullscreenElement)stopProjection()});
theatre.addEventListener('pointermove',revealPanel);
theatre.addEventListener('focusin',revealPanel);
theatre.addEventListener('keydown',e=>{
 if(!panel.hidden&&e.key==='Escape'){e.stopPropagation();e.preventDefault();stopProjection();return}
 if(['ArrowRight','ArrowLeft','PageDown','PageUp'].includes(e.key)){
  e.preventDefault();advance(['ArrowRight','PageDown'].includes(e.key)?1:-1)
 }
});
$('board').addEventListener('touchstart',e=>{touchStart=e.touches.length===1?e.touches[0]:null},{passive:true});
$('board').addEventListener('touchend',e=>{
 if(!touchStart)return;
 const dx=e.changedTouches[0].clientX-touchStart.clientX,dy=e.changedTouches[0].clientY-touchStart.clientY;
 if(Math.abs(dx)>Math.max(42,Math.abs(dy)*1.5))advance(dx<0?1:-1);else revealPanel();
 touchStart=null
},{passive:true});
