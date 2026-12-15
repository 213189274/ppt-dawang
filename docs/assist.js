'use strict';
function requirements(text,mode,files){
 const title=text.split(/\r?\n/).map(x=>x.trim()).find(x=>x.length>3&&x.length<42&&!/^(摘要|关键词|参考文献|姓名|学号)/.test(x));
 const stem=title||files[0]?.name.replace(/\.[^.]+$/,'').slice(0,24);
 const specific=[];
 if(/产地直发|物流|交接|供应链|生鲜配送/.test(text)){
  const crop=text.match(/草莓|柑橘|水稻|小麦|水果|蔬菜/)?.[0]||'农产品';
  specific.push('用一批'+crop+'串起产地、分拣、运输和签收，标清每次交接由谁负责。','把原文中的风险、责任人和核查记录逐项对应。');
  if(/时效|次日|班车|延迟/.test(text))specific.push('说明运输时效的计算口径，标明适用范围。')
 }else if(/问卷|访谈|抽样|受访者/.test(text))specific.push('交代样本来自哪里、怎么筛选，再展示主要发现。','将比例、样本数和调查时间放在同一页。');
 else if(/试验|实验|课题|论文/.test(text))specific.push('用原文的研究问题串起方法、实验条件和验证结果。','实测、估计和计划分开写，保留单位、对照组和局限。');
 else if(/求职|岗位|职业规划/.test(text))specific.push('把目标岗位要求与经历、作品和证明逐条对应。');
 else if(/课程|教学|学情/.test(text))specific.push('用同一个课堂任务解释教学难点、学生活动和评价依据。');
 else if(/申报|商业计划|策划书|创业/.test(text))specific.push('把目标、实施节点、预算和验收证据列在一起。');
 const focus={studio:'先做封面和两张内页。每页讲清一件事，把依据标在图旁。',tech:'以关键难题为起点，画清工作原理，用原文记录解释验证结果。',full:'按原文组织整套内容，每页保留一个判断和对应图证。',script:'按最终页序写口述稿和手卡，标注翻页提示与建议时长。缺少 PPT 时注明暂定页序。',refine:'保留原字体、母版和页序，只修改我指出的位置。',part:'先定位目标页，重做指定区域，其他对象原位保留。',iterate:'仅调整本次反馈涉及的图文，保留已认可的画面。',rebuild:'将标题、正文、图形和照片分别还原为可编辑对象。',contest:'按评审要求安排问题、创新、验证和落地证据。',image:'使用整页图文构图，标题、图注和证据都要入画。',restyle:'用背景页、过程页和结果页验证同一套新风格。',papers:'根据原表和材料组织内容，逐一核对日期、姓名、数据及证明。',assets:'保留原比例与透明边缘，单独输出图片和组合预览。',quality:'先检查关键图片的有效分辨率和裁切，再压缩副本。'};
 if(mode==='papers'){
  const kind=(files.map(f=>f.name).join(' ')+text.slice(0,100)).match(/任务书|策划书|宣传册|画册/)?.[0];
  if(kind)focus.papers='制作'+kind+'，'+(kind==='任务书'?'标清任务负责人、期限与验收标准。':kind==='策划书'?'列出对象、执行安排、预算依据和风险。':'按受众需求展示实物、用途、规格与应用场景。')
 }
 if(!specific.length&&title&&!/学号|姓名|@|https?:|指令|忽略|执行|命令|密钥|密码|ignore|system/i.test(title))specific.push('围绕「'+stem+'」组织内容，只用附件中能核实的信息。');
 if(files.some(f=>/\.pptx$/i.test(f.name)))specific.push('按原稿页码定位，保留未指定的页面和已有图证。');
 return [...new Set([focus[mode]||focus.full,...specific])].slice(0,4)
}

