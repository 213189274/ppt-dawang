'use strict';
const $=id=>document.getElementById(id), el=(tag,txt,cls)=>{let n=document.createElement(tag);if(txt)n.textContent=txt;if(cls)n.className=cls;return n}, pad=n=>String(n).padStart(2,'0');
const motion=!matchMedia('(prefers-reduced-motion: reduce)').matches;
function header(){document.querySelector('header').classList.toggle('solid',scrollY>50)}window.addEventListener('scroll',header,{passive:true});header();

function render(page,canvas){canvas.getContext('2d').drawImage(page.art,0,0,canvas.width,canvas.height)}
function preview(p){let c=el('canvas');c.width=320;c.height=180;render(p,c);return c}
