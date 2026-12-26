'use strict';

// Explicit @ commands and case lookup are handled by the caller.
// Routing never grants approval, changes the selected pages or discards a draft.
window.pptTaskIntent = function(text, {activeMode='',hasDraft=false,hasDeck=false,hasApproved=false}={}) {
  const q=String(text||'').replace(/\s+/g,'').toLowerCase();
  const fallback=activeMode==='studio'?'':activeMode;
  if(!q)return fallback;
  const edit=hasApproved?'iterate':hasDeck?'refine':'image';
  const make=/(?:按|照).{0,8}建议.{0,4}(?:改|做|来)|(?:帮我|给我|请|直接|现在|继续|重新|能不能|可不可以|可以|马上)(?:再|把|帮我|给我|将|直接|重新)*[^，。？！,!?]{0,12}(?:做|画|出图|制作|改|美化|精修|生成|设计|写|换|导出)|^(?:做|画|写|改|生成|制作|美化|重做|重画|换|导出)|(?:改成|替换成|改为|换成|调大|放大|缩小|补上|删掉|去掉)/.test(q);

  // A request to think or edit text must never start an image job.
  if(/(?:别|不要|不用|不许|无需|不必|不)(?:再|急着|直接)?(?:出图|画图|重画|生图|制图|做图|改图|生成(?!ai|假)|动手|动原稿|制作|做ppt)|先别动/.test(q))return 'chat';
  if(/(?:先|只|仅)(?:帮我|给我|说说|做个|给点|给出|给)?(?:分析|讨论|聊|看看|看下|提建议|建议|评估|点评|审稿|检查一下内容|讲讲|回答|解释|出个思路|列提纲)/.test(q))return 'chat';
  if(/(?:文案|文字|正文|措辞)(?:压缩|精简|润色|校对)|(?:只|仅)(?:要|给我|帮我|修改|改|润色|输出|调整|精简|校对|写)?(?:一下)?(?:第[^，。]{1,8}页的?)?(?:正文|文字|文案|措辞|标题|错别字|文本|大纲)|(?:压缩|精简|润色|校对)(?:一下)?(?:这段|这页的?)?(?:文案|文字|正文|措辞)/.test(q))return 'chat';
  if(/怎么(?:样|改|做|讲|设计|优化|调整)|怎么看|哪里(?:不好|要改)|哪些问题|有什么建议|可行吗|是否合适/.test(q) && !/直接(?:改|做|出图)/.test(q))return 'chat';
  if(!make&&/建议|分析一下|为什么|如何|[?？]$|^(?:你好|谢谢|收到|我再想想|暂停|先等等|先停下)[。！!]*$/.test(q))return 'chat';

  if(/(?:帮我|请|麻烦你)?(?:看看|看一看|看下|检查|分析|点评|评价|审阅|梳理)(?:一下)?(?:这|我|第|原稿|附件|整套|上次|ppt)|(?:给|提)(?:我|点|些|一下|几个|几条|一些)*(?:意见|修改建议|建议)|(?:能做什么|有什么功能|看得见|看得到|读得到|能读取|能看到|讲了什么|讲的什么|哪[里些]需要|怎么回事|有什么问题|哪里有问题|好看吗|对不对|合不合适|你觉得)/.test(q)&&
    !/(?:再|然后|顺便|并|直接|帮我|请|给我|把它)(?:帮我|给我|重新|直接)*(?:制作|做|改|美化|生成|出图|精修|设计|导出|调整)|改成|换成/.test(q))return 'chat';
  if(/^(?:继续说|再说一遍|再解释|展开讲讲|说详细点|举个例子|还有呢|再想想|再分析一下|只给建议|只看不改|先不改)[。！!？?]*$/.test(q))return 'chat';

  const s=q.replace(/(?:不要|不用|不做|别做|无需)(?:生成|做|写)?(?:讲稿|手卡|策划书|申报书|可编辑版|效果图)/g,'');
  if(/(?:根据|按|参考|用|照着).{0,14}(?:讲稿|手卡|策划书|申报书|计划书).{0,12}(?:做|改|生成|设计|制作).{0,10}(?:ppt|幻灯片|效果图)/.test(s))return 'full';
  if(/手卡|讲稿|逐字稿|讲解稿|口播稿|演讲稿|发言稿/.test(s))return 'script';
  if(/任务书|宣传册|申报表|策划书|画册|计划书|申报书/.test(s))return 'papers';
  if(/图片体检|(?:压缩|压到|压成|控制在|减小).{0,10}(?:文件|体积|大小|ppt|[0-9]+(?:\.[0-9]+)?(?:mb|兆|m\b))|(?:文件|pptx?|体积).{0,6}压缩|^压缩$/.test(s))return 'quality';
  if(/(?:分层|拆层)(?:还原|重建|复原)|(?:转|还原|拆成|导出)(?:为|成|一份)?可编辑|(?:这套|这版|选中|选定|这几张|效果图|原图).{0,10}(?:做成|变成)可编辑/.test(s))return 'rebuild';
  if(/可编辑/.test(s)&&hasApproved&&!/新做|另做|重新设计|新建/.test(s))return 'rebuild';
  if(/拆件|提取素材|抠图|透明底/.test(s))return 'assets';
  if(/(?:只改|仅改|局部|第[一二三四五六七八九十百\d、,，至到\-~和]+页)/.test(s))return 'part';
  if(/(?:改|调整|优化|重做)(?:一下|这张|上次的)?效果图/.test(s))return 'iterate';
  if(/接续精修|精修原稿/.test(s))return 'refine';
  if(/套模板|换模板|更换模板|换一套风格/.test(s))return 'restyle';
  if(/攻关|公关历程|核心技术|技术路线/.test(s))return 'tech';
  if(/竞赛叙事|赛道重排/.test(s))return 'contest';
  if(/整套|完整ppt|全套演示|(?:新做|做|生成|制作|设计)(?:一套|\d+页).{0,15}(?:ppt|幻灯片)/.test(s))return 'full';
  if(/可编辑|美化|重做|重新设计|出图|效果图|做一版|做一份|直接做|直接改|按.{0,8}(?:建议|方案|刚才).{0,5}(?:来|做|改)|实拍|真实版图片|不要ai|原稿图片|照原稿|重来|重新做|重画/.test(s))return edit;
  if(make&&(hasDeck||hasDraft||hasApproved))return edit;
  return fallback;
};

// Keep partial rejections local to the named page. A question never clears the selection.
window.pptRejectSet = function(text) {
  const s=String(text||'').replace(/\s+/g,'');
  if(/(?:别|不要|不用|不能|不许|不必|无需|不想|不准).{0,10}(?:作废|弃用|撤掉|退掉|丢掉)|[?？]|(?:只|仅)(?:把|将)?第/.test(s))return false;
  return /(?:全部|全都|所有|这一批|这批|整组|上轮|之前的)(?:旧的?|这些|生成的|效果图|旧稿|稿子|图片|图|稿|都|全|统统|给我|不要再用){0,6}(?:作废|弃用|不要了|撤掉|丢掉)|(?:不要|不用|别|不准)(?:再|用|参考|沿用|使用)*(?:旧图|废稿|错稿|上轮生成的图|之前生成的图)/.test(s)
};
