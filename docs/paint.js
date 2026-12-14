'use strict';
const $=id=>document.getElementById(id), el=(tag,txt,cls)=>{let n=document.createElement(tag);if(txt)n.textContent=txt;if(cls)n.className=cls;return n}, pad=n=>String(n).padStart(2,'0');
const motion=!matchMedia('(prefers-reduced-motion: reduce)').matches;
const themes=[
 ['深海蓝','061646','125AEE','69F9ED','EEF5FF'],['竹青','052F32','048773','C1FF86','F1F8F2'],['赤陶','3B1023','D43D22','FFE385','FFF6E8'],['极紫','1B0C44','7740EF','FAC7FF','F6F3FF'],['松石','052038','05799F','96FFFF','EBFAFD'],['墨金','181D2C','876020','FFD594','FCF8EE']
];
function wave(c,w,h,shift=0){
 c.save();c.scale(w/1600,h/900);c.globalCompositeOperation='lighter';
 for(let i=0;i<138;i++){
 let z=i/137;c.beginPath();for(let x=-10;x<1615;x+=5){
 let v=x/1600,y=785-175*z+115*Math.sin(6*v+z*4+shift)+75*Math.cos(v*9-z*2)-350*Math.exp(-Math.pow((v-.79+z*.19)/.17,2))*Math.sin(1+2*z)+Math.sin(12*v+3*z)*z*67;
 c.lineTo(x,y)}
 c.lineWidth=i%14?1.05:2.2;c.strokeStyle='rgba(103,210,250,'+(.05+.3*Math.pow(1-z,2)+.12*Math.sin(i*.18)**8)+')';c.stroke()
 }c.restore()
}
function land(c,T,k){
 let [,base,accent,light]=T,g=c.createLinearGradient(300,850,1420,160);g.addColorStop(0,'#'+base);g.addColorStop(1,'#'+accent);c.fillStyle=g;c.fillRect(0,0,1600,900);
 let glow=c.createRadialGradient(1300,400,2,1300,400,680);glow.addColorStop(0,'#'+light+'7d');glow.addColorStop(1,'#'+base+'00');c.fillStyle=glow;c.fillRect(0,0,1600,900);
 c.save();if(!k){wave(c,1600,900);c.translate(1210,227);for(let i=0;i<60;i++){c.strokeStyle='#'+light+(i%10?'29':'7a');c.beginPath();c.arc(0,0,89+i*5,3.6,6.75);c.stroke()}c.fillStyle='white';c.beginPath();c.arc(0,0,54,0,7);c.fill()}
 if(k===1){c.translate(1240,442);for(let i=0;i<116;i++){c.rotate(.033);c.beginPath();c.ellipse(-56,26,165+i*3,341,.68,0,7);c.lineWidth=i%13?1:4;c.strokeStyle='#'+light+(i%13?'82':'bd');c.stroke()}}
 if(k===2){for(let i=0;i<15;i++){c.fillStyle='#'+light+'30';c.beginPath();c.moveTo(260+i*91,920);c.lineTo(1080+i*66,70+i*22);c.lineTo(1124+i*66,215+i*22);c.lineTo(460+i*100,920);c.fill()}}
 c.restore()
}
function header(){document.querySelector('header').classList.toggle('solid',scrollY>50)}window.addEventListener('scroll',header,{passive:true});header();
function wrapLines(c,text,w,size,bold=false){
 c.font=(bold?'bold ':'')+size+'px "Microsoft YaHei",sans-serif';
 let lines=[];for(let par of text.split('\n')){let l='';for(let x of par){if(l&&c.measureText(l+x).width>w&&!/[，。；、！？”）]/.test(x)){lines.push(l);l=''}l+=x}if(l)lines.push(l)}return lines
}
// Preview and PowerPoint share one 1600 × 900 coordinate system. Text stays editable.
function render(page,canvas,bgOnly=false){
 let {theme:T,mode,topic,heading,body,n,label}=page,[,dark,ink,bright,paper]=T,c=canvas.getContext('2d'),runs=[];
 c.textBaseline='top';
 function box(x,y,w,h,color){c.fillStyle='#'+color;c.fillRect(x,y,w,h)}
 function write(str,x,y,w,h,size,color,bold=false){
 let t=String(str||'').trim();if(!t)return;
 let lines=wrapLines(c,t,w,size,bold);while(lines.length*size*1.37>h&&size>19)lines=wrapLines(c,t,w,--size,bold);
 if(lines.length*size*1.37>h)throw Error('文字过长，请分段缩短。');
 c.fillStyle='#'+color;lines.forEach((text,j)=>{let top=y+j*size*1.37;if(!bgOnly)c.fillText(text,x,top);runs.push({text,x,y:top,w,size,color,bold})})}

 const {photos=[],count=5,section,form,demo}=page;
 let use=page.customPhoto?[page.customPhoto]:page.photo==='-1'?[]:photos,custom=Number(page.photo),pic=index=>use[(page.photo!==''&&page.photo!=null&&custom>=0?custom:index)%use.length];
 let role=section??(n-1)%4,variant=(n+mode)%3;
 let band=mode===1,nav=page.nav||[],white='FFFFFF',fg=dark,muted=ink,warm=mode===2;
 if(page.art){c.drawImage(page.art,0,0,1600,900);return runs}
 if(!n){
  if(use.length){
   box(0,0,1600,900,dark);photo(c,pic(mode===1?3:mode),mode===2?760:0,0,mode===2?840:1600,900,!demo);
   let g=c.createLinearGradient(0,0,1450,200);g.addColorStop(0,'#'+dark+'f8');g.addColorStop(.48,'#'+dark+'a5');g.addColorStop(1,'#'+dark+'03');c.fillStyle=g;c.fillRect(0,0,1600,900);
   if(warm)box(0,0,760,900,dark);
  }else land(c,T,mode);
  let w=warm?610:1070;
  box(85,86,54,8,bright);write(label,161,67,700,73,33,white,true);
  write(heading,78,250,w,372,120,white,true);write(body,85,648,w,202,44,bright);
  if(demo)write('设计示例',1370,816,204,50,26,white)
 }else{
  box(0,0,1600,900,paper);box(0,0,1600,99,band?dark:white);box(0,97,1600,4,ink);
  write(label,68,29,545,58,32,band?white:dark,true);
  nav.slice(0,4).forEach((s,j)=>{let x=650+j*216;if(j===n-1)box(x-16,17,207,65,ink);write(s,x,32,187,46,26,j===n-1||band?white:dark,j===n-1)});
  write(heading,65,145,1460,135,62,dark,true);
  let bits=body.split(/[；\n]+/).filter(Boolean);if(bits.length===1)bits=body.split(/(?<=[。！？])/).filter(Boolean);
  if(bits.length===1&&body.length>28)bits=body.split(/(?<=，)/).filter(Boolean);
  if(bits.length>3)bits=[bits[0],bits[1],bits.slice(2).join('；')];
  let primary=demo?[1,3,0,2][role]||0:Math.max(0,n-1);
  let flow=bits.length>=2&&(form==='process'||role===1||/步骤|路径|流程|技术|工序|路线|阶段/.test(heading));
  let cards=bits.length>=2&&(form==='matrix'||form==='proof'||role===2||/记录|对比|验证|成果/.test(heading));
  if(!page.customPhoto&&(page.photo==null||page.photo==="")&&(flow||cards)&&bits.every(t=>t.length<62)){
   let step=1470/bits.length;
   bits.forEach((txt,i)=>{
    let x=66+i*step,w=step-24;box(x,298,w,468,white);
    if(use.length)photo(c,pic(demo?(flow?[3,2,0]:[0,1,2])[i]:primary+i),x,298,w,226,!demo);
    else {box(x,298,w,156,i===0?dark:ink);write(pad(i+1),x+30,328,w-64,103,65,bright,true)}
    let y=use.length?526:460;
    box(x,y,w,6,ink);if(use.length){box(x,y-52,82,56,dark);write(pad(i+1),x+17,y-45,64,51,32,white,true)}
    write(txt,x+29,y+35,w-55,745-y-28,37,dark,true)
    if(flow&&i<bits.length-1){
     c.fillStyle='#'+ink;c.beginPath();c.arc(x+w+12,493,32,0,7);c.fill();c.strokeStyle='white';c.lineWidth=5;c.beginPath();c.moveTo(x+w+5,481);c.lineTo(x+w+18,493);c.lineTo(x+w+5,505);c.stroke()
    }
   })
  }else if(use.length){
   let flip=mode===2||role===3,px=flip?838:66,tx=flip?68:824;
   box(px,291,696,474,dark);photo(c,pic(primary),px,291,696,474,!demo);
   if(bits.length>=2&&bits[0].length<58&&bits.slice(1).join('').length<106){
    box(tx,319,76,8,ink);write(bits[0],tx,360,674,172,47,ink,true);write(bits.slice(1).join('；'),tx,556,666,199,36,dark)
   }else{box(tx,319,76,8,ink);write(body,tx,366,670,377,43,dark)}
  }else{
   let fact=body.match(/(?:约|近|超过|不足|达到)?\d+(?:\.\d+)?(?:%|％|人次|万元|亿元|人|户|份|组|项|年|次|家|台|亩|吨|天|倍|个|所|件)/);
   if(fact){box(68,298,510,461,dark);write(fact[0],114,435,435,211,103,bright,true);write(body,655,322,856,423,47,dark)}
   else if(bits.length>1&&bits[0].length<55){box(65,295,1470,184,dark);write(bits[0],114,328,1360,132,48,white,true);box(85,554,9,164,ink);write(bits.slice(1).join('；'),145,527,1310,231,43,dark)}
   else{box(66,300,1468,450,white);box(68,300,14,450,ink);write(body,141,355,1314,337,55,dark,true)}
  }
  box(0,813,1600,87,dark);write(topic,67,836,1236,55,27,white,true);write(pad(n+1)+'   /   '+pad(count),1348,834,240,59,29,bright,true)
 }
 return runs
}
