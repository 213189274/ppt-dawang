'use strict';
// The stage always opens the original deck, never its cropped editorial poster.
(()=>{
 const reduce=matchMedia('(prefers-reduced-motion: reduce)');
 const hero=$('top'),films=[...$('wall').children];
 let currentFilm,skip;
 function visible(){
   const rect=hero.getBoundingClientRect();
   return !document.hidden&&!document.body.dataset.page&&rect.bottom>0&&rect.top<innerHeight
 }
 function prepare(v){
   if(!v.poster)v.poster=v.dataset.cover;
   if(!reduce.matches&&!v.src){v.preload='auto';v.src=v.dataset.movie}
 }
 function next(){poster((slideNo+1)%films.length)}
 // Only use a timed still if this browser cannot play the film.
 function fallback(v){
   if(v!==currentFilm||!visible()||reduce.matches)return;
   clearTimeout(skip);skip=setTimeout(next,7000)
 }
 function sync(){
   const v=films[slideNo];
   if(currentFilm!==v){
     currentFilm?.pause();currentFilm=v;
     $('position').textContent=pad(slideNo+1)+' / '+pad(films.length);
     if(v.readyState)v.currentTime=0;
   }
   clearTimeout(skip);
   if(!v.poster)v.poster=v.dataset.cover;
   if(reduce.matches||!visible()){v.pause();return}
   prepare(v);
   if(v.error)return fallback(v);
   if(v.ended)return next();
   if(v.paused)v.play().catch(e=>{if(e.name!=='AbortError')fallback(v)})
 }
 for(const v of films){
   v.addEventListener('ended',()=>{if(currentFilm===v&&visible()&&!reduce.matches)next()});
   v.addEventListener('error',()=>fallback(v));
   v.addEventListener('playing',()=>{
     if(currentFilm!==v){v.pause();return}
     clearTimeout(skip);
     if(!navigator.connection?.saveData)prepare(films[(slideNo+1)%films.length])
   })
 }
 new MutationObserver(sync).observe($('reel'),{subtree:true,attributeFilter:['aria-pressed']});
 new MutationObserver(sync).observe(document.body,{attributeFilter:['data-page']});
 new IntersectionObserver(sync).observe(hero);
 document.addEventListener('visibilitychange',sync);
 reduce.addEventListener('change',sync);sync();
 for(const [i,key] of [[1,'rice'],[2,'ocean'],[5,'vase']]){
   const title=exhibits[i][2],b=el('button'),im=new Image();
   im.alt='';im.src='key-'+key+'.jpg';im.decoding='async';
   const jacket=el('span',null,'jacket');
   jacket.append(im);
   let clip;
   function preview(){
     if(reduce.matches||navigator.connection?.saveData)return;
     if(!clip){
       clip=el('video');clip.muted=clip.defaultMuted=clip.playsInline=true;
       clip.setAttribute('aria-hidden','true');clip.src=films[i].dataset.movie;
       clip.onplaying=()=>{if(!clip.paused)clip.classList.add('show')};
       clip.onended=reset;
       jacket.append(clip)
     }
     clip.play().catch(reset)
   }
   function reset(){
     if(!clip)return;
     clip.classList.remove('show');clip.pause();
     if(clip.readyState)clip.currentTime=0
   }
   b.onpointerenter=e=>{if(e.pointerType==='mouse')preview()};
   b.onfocus=()=>{if(b.matches(':focus-visible'))preview()};
   b.onblur=b.onpointerleave=reset;
   b.append(jacket,el('strong',title));b.setAttribute('aria-label','逐页查看《'+title+'》');
   b.onclick=()=>{reset();showDeck(i,0)};$('picks').append(b)
 }
 const tour=$('story'),stage=$('spread');
 let active=false,frame=0,last=-1,manualAt=null;
 function move(){
   frame=0;
   if(!active||reduce.matches||document.body.dataset.page)return;
   const dist=tour.offsetHeight-stage.offsetHeight;
   if(dist<40)return;
   const offset=stage.getBoundingClientRect().top-tour.getBoundingClientRect().top;
   const progress=Math.min(1,Math.max(0,offset/dist));
   const count=exhibits[storyCase][4].length+1;
   const n=Math.min(count-1,Math.floor(progress*count));
   if(manualAt!==null&&Math.abs(manualAt-offset)<90)return;
   manualAt=null;
   if(last!==n){last=n;if(n!==storyIndex)showStory(storyCase,n)}
 }
 function schedule(){if(active&&!frame)frame=requestAnimationFrame(move)}
 new IntersectionObserver(([entry])=>{active=entry.isIntersecting;schedule()}).observe(tour);
 addEventListener('scroll',schedule,{passive:true});addEventListener('resize',schedule);
 $('pageList').addEventListener('click',()=>{manualAt=stage.getBoundingClientRect().top-tour.getBoundingClientRect().top});
 $('trio').addEventListener('click',()=>{manualAt=stage.getBoundingClientRect().top-tour.getBoundingClientRect().top;last=-1});
 $('viewAll').onclick=()=>{
   if($('showCases').getAttribute('aria-expanded')!=='true')$('showCases').click();
   $('collection').scrollIntoView()
 };
 $('useDeck').onclick=async()=>{
   const i=exhibits.findIndex(s=>s[2]===shown?.label);
   if(i<0)return;
   $('useDeck').disabled=true;
   try{stopProjection();await window.useExample(i)}
   catch{$('useDeck').textContent='读取失败，请重试'}
   finally{$('useDeck').disabled=false}
 };
 const panels=document.querySelectorAll('#tools article,#tools .toolGroup,#caseCollection article');
 const reveal=new IntersectionObserver(entries=>{
   for(const e of entries)if(e.isIntersecting){e.target.classList.add('visible');reveal.unobserve(e.target)}
 },{rootMargin:'0px 0px -3% 0px'});
 for(const p of panels){p.classList.add('reveal');reveal.observe(p)}
})();
