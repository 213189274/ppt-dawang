'use strict';
$('try').onclick=async()=>{
 const trigger=$('try');if(trigger.disabled)return;
 trigger.disabled=true;
 try{await window.useExample(storyCase)}
 catch{trigger.textContent='读取失败，点击重试'}
 finally{trigger.disabled=false}
};
