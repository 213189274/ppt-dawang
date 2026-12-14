'use strict';
const exhibits=[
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
   ]
  ]
 ],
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
  "ocean",
  "工程技术",
  "深蓝滑翔",
  "水下滑翔机观测方案",
  [
   [
    "ocean2",
    "滑翔机怎样一边下潜，一边前进？",
    "下潜 · 减小排水体积，浮力小于重力\n滑翔 · 调整俯仰角，机翼在水流中产生升力\n上浮 · 增大排水体积，浮力大于重力"
   ]
  ]
 ]
];
const getImg=key=>{let img=new Image();img.src=key+'.jpg';return img};
const fronts=exhibits.map(v=>getImg(v[0]));
let slideNo=0,play=motion,shown=null,chosenSlide=0;
function poster(k){slideNo=k;let a=exhibits[k];$('cover').src=fronts[k].src;$('cover').alt=a[2];$('viewWork').textContent=a[4].length?'查看 '+(a[4].length+1)+' 页效果稿':'查看封面';$('project').textContent=a[2]+'  ·  '+a[3];$('scenery').style.backgroundImage='url('+a[0]+'.jpg)';[...$('reel').children].forEach((b,i)=>{b.classList.toggle('on',k===i);b.setAttribute('aria-pressed',k===i)})}
function setPlay(b){play=b;$('play').textContent=b?'Ⅱ':'▷';$('play').setAttribute('aria-label',b?'暂停播放':'继续播放')}
exhibits.forEach((s,i)=>{let b=el('button',s[1]);b.onclick=()=>{poster(i);setPlay(false)};$('reel').append(b)});$('play').onclick=()=>setPlay(!play);setPlay(play);poster(0);
setInterval(()=>{if(play&&!document.hidden&&scrollY<innerHeight)poster((slideNo+1)%3)},9600);
async function exhibit(k){
 const [key,scene,topic,label,rows]=exhibits[k];
 const pages=[[key,topic,label],...rows].map(([name,heading,body],n)=>({heading,body,topic,n,theme:themes[0],art:n?getImg(name):fronts[k]}));
 await Promise.all(pages.map(p=>p.art.decode()));
 return {label:topic,pages}
}
function present(j){chosenSlide=j;render(shown.pages[j],$('board'));$('showName').textContent=shown.label+'   /   '+pad(j+1)+' · '+pad(shown.pages.length);[...$('slides').children].forEach((b,i)=>b.classList.toggle('on',i===j))}
$('work').onclick=$('viewWork').onclick=async()=>{setPlay(false);try{shown=await exhibit(slideNo)}catch{$('viewWork').textContent='图片未载入，请点此重试';return}$('slides').replaceChildren();shown.pages.forEach((p,i)=>{let b=el('button');b.append(preview(p));b.setAttribute('aria-label','案例第'+(i+1)+'页');b.onclick=()=>present(i);$('slides').append(b)});present(0);$('showcase').showModal()};
$('showcase').onkeydown=e=>{if(e.key==='ArrowRight'||e.key==='ArrowLeft')present((chosenSlide+(e.key==='ArrowRight'?1:shown.pages.length-1))%shown.pages.length)};
$('exitWork').onclick=()=>$('showcase').close();
$('saveWork').onclick=async()=>{let d=shown;$('saveWork').disabled=true;try{save(await doc(d),d.label+'.pptx')}finally{$('saveWork').disabled=false}};

