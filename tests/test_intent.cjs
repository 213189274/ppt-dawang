'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const path=require('node:path');
const ctx={window:{}};
vm.runInNewContext(fs.readFileSync(process.argv[2]||path.join(__dirname,'../docs/intent.js'),'utf8'),ctx);
const route=ctx.window.pptTaskIntent;
const deck={hasDeck:true}, tech={...deck,activeMode:'tech'};
const tests=[
  ['先看看第3页为什么不好，不要出图','chat',tech],
  ['只分析一下整套PPT','chat',tech],
  ['帮我看看核心技术页怎么改？','chat',deck],
  ['讲稿怎么样，只给建议','chat',tech],
  ['先别动，只分析这套PPT','chat',deck],
  ['只改文案，保留母版','chat',tech],
  ['只改第3页的标题','chat',tech],
  ['把文字压缩一下','chat',deck],
  ['先讨论一下产业价值','chat',{hasApproved:true}],
  ['能不能帮我美化一下这份PPT？','refine',tech],
  ['能不能给我做一套科研 PPT？','full',tech],
  ['帮我改第 3 页核心技术','part',tech],
  ['照刚才的建议改第3页','part',tech],
  ['给第 3 页写一份讲稿','script',tech],
  ['用这份讲稿做一套PPT','full',tech],
  ['输出手卡','script',tech],
  ['给我做一份策划书','papers',tech],
  ['分层还原成可编辑 PPT','rebuild',tech],
  ['把这版转为可编辑版','rebuild',{hasDraft:true}],
  ['帮我做一份可编辑PPT介绍新产品','image',{hasDraft:true}],
  ['新做一套可编辑PPT','full',{hasApproved:true}],
  ['按选中稿做可编辑版','rebuild',{hasApproved:true}],
  ['帮我提取素材','assets',tech],
  ['把 PPT 压到 20 MB','quality',deck],
  ['不要AI图片，全部换成实拍','refine',tech],
  ['按刚才的建议做','refine',tech],
  ['按刚才的方案改','iterate',{hasApproved:true}],
  ['我再想想','chat',deck],
  ['帮我换模板','restyle',tech],
  ['接续精修','refine'],
  ['核心技术攻关历程','tech'],
  ['赛道重排','contest'],
  ['帮我重做效果图','iterate',deck],
  ['换一版','image',{hasDraft:true}],
  ['继续','tech',tech],
  ['继续',''],
  ['帮我看看这份PPT','chat',tech],
  ['你能看到附件吗','chat'],
  ['这份PPT讲了什么','chat',deck],
  ['把这一批效果图都作废，重新做','refine',deck],
  ['你觉得这段内容合适吗','chat'],
  ['再解释','chat'],
  ['给我提几条修改建议','chat',deck],
  ['看看原稿然后美化第3页','part',deck],
  ['','']
];
const errors=[];
for(const [text,expected,opts] of tests){const actual=route(text,opts);if(actual!==expected)errors.push({text,actual,expected})}
assert.deepEqual(errors,[]);
console.log('Passed '+tests.length+' natural-language routes');


const discard=ctx.window.pptRejectSet;
for(const req of ['这批效果图全部作废，按原稿重做','所有旧效果图作废','不要再用上轮生成的图'])assert.equal(discard(req),true,req);
for(const req of ['先别全部作废','只把第3页作废','之前的图要全部作废吗？','第三页下一步怎么改','不准把整组丢掉'])assert.equal(discard(req),false,req);
