'use strict';
const rice=new Image();rice.src='rice.jpg';
const rural={title:'稻田巡诊',subtitle:'从空中巡田到地面复核',lines:[
 '田埂上看到的叶色，能说明什么：从田埂看，远处的稻苗只是颜色略浅。走到田里，农技员才能看清叶片和根系的差别。',
 '无人机先找疑点，农技员再下田：无人机沿田块拍摄全景；农技员带着点位图复查；合作社把处理建议记进田间档案。',
 '一张巡诊单要留下三份记录：航拍图标明异常位置；近景图保留叶片细节；回访图对照同一地块后续长势。',
 '下次巡田，先查上次没解决的地块：下一轮按地块编号回访。若叶色没有恢复，农技员重新取样，核查水肥和根系情况。'
]};
const crops=[0,1,2,3].map(i=>({img:rice,i}));
function photo(c,obj,x,y,w,h,fit=false){
 if(!obj)return;let {img,i}=obj,W=img.width,H=img.height,sx=0,sy=0;
 if(!W||!H)return;
 if(i!=null){W=W/2-4;H=H/2-4;sx=i%2*(W+4)+2;sy=Math.floor(i/2)*(H+4)+2}
 let k=fit?Math.min(w/W,h/H):Math.max(w/W,h/H);
 c.save();c.beginPath();c.rect(x,y,w,h);c.clip();c.drawImage(img,sx,sy,W,H,x+(w-W*k)/2,y+(h-H*k)/2,k*W,k*H);c.restore()
}
if(motion){
 const reveal=new IntersectionObserver(items=>items.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');reveal.unobserve(e.target)}}),{threshold:.08});
 document.querySelectorAll('.heading,.desk,details,#trio button,#spread').forEach(n=>{n.classList.add('rise');reveal.observe(n)})
}

if(motion){
 const animateStage=()=>{let t=Math.max(0,Math.min(1,scrollY/Math.max(innerHeight,1)));$('wall').style.transform='translateY('+Math.round(110*t)+'px)'};
 addEventListener('scroll',animateStage,{passive:true});
}
