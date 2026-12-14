'use strict';
const categories=[
 ['宣传画册','画册 品牌手册 宣传册 产品手册 形象册 品牌形象 产品目录 包装',['品牌推介','产品发布','招商展示'],'品牌定位|系列亮点|使用场景|合作方式'],
 ['活动策划书','活动策划 策划书 活动流程 活动主题 执行方案 物料 应急预案',['活动提案','执行汇报','资源协调'],'目标人群|活动设计|执行安排|预算与保障'],
 ['商业计划书','创业 计划书 路演 融资 商业模式 市场规模 商业计划 营收 挑战杯 竞品 客户 产品 订单',['创业路演','产品推介','投资沟通'],'需求与痛点|产品方案|市场验证|商业模式'],
 ['申报书','申报书 申报 项目申请 立项依据 申请书 任务书 经费 立项',['立项答辩','可行性论证','任务汇报'],'立项依据|主要任务|实施基础|预期成果'],
 ['科研材料','科研 研究方法 研究 论文 文献 课题 实验 假设 开题 摘要 基金 试验 科学问题 技术路线',['科研答辩','学术交流','项目评审'],'研究问题|技术路线|研究发现|价值与局限'],
 ['调研报告','调查问卷 问卷 访谈 调查 样本 调研 抽样 受访者 市调',['调研答辩','洞察汇报','决策建议'],'调查问题|样本与方法|关键发现|行动建议'],
 ['教学材料','教学 课程 学生 学情 教案 课堂 授课 教学目标 说课',['教学创新','说课展示','课堂讲授'],'学情分析|教学设计|课堂实践|学习评价'],
 ['职规与简历','职业规划 职业生涯 生涯 求职 就业 岗位 成长赛道 职规赛 简历 实习',['成长赛道','就业赛道','求职面试'],'职业目标|能力要求|实践成果|成长计划'],
 ['技能赛材料','技能大赛 技能赛 工序 质量控制 操作规范 实操 世界职业院校',['技能展示','工艺说明','质量复盘'],'岗位任务|操作步骤|关键难点|验收标准'],
 ['证明材料','获奖证书 荣誉 证明材料 证明人 资格证书',['成果举证','个人述职','项目验收'],'申报事项|本人职责|成果证明|核验依据'],
 ['演讲稿','尊敬的 评委 大家好 汇报稿 演讲稿 讲稿 谢谢大家',['现场演讲','项目答辩','主题分享'],'演讲主题|核心主张|事实依据|行动倡议'],
 ['项目材料','工作 总结 进度 计划 汇报 复盘 年度 项目',['项目汇报','阶段复盘','方案提案'],'目标与背景|关键行动|阶段成果|下一步计划']
];
const patterns=[/问题|目标|需求|现状|背景|痛点|面向|定位|困难|缺少|缘起|对象/,/通过|采用|设计|开发|步骤|方法|组织|流程|建设|提供|任务|研究/,/发现|验证|已有|完成|覆盖|结果|成果|实现|试用|反馈|增长|实践|数据/,/计划|预期|下一步|预计|推广|预算|建议|后续|未来|成本|风险|合作/];
let example=null,sourceTopic='',pics=[],demoMode=false;let decks=[],selected=0,pos=0,batch=0,stamp='',lastNames='',busy=false;
categories.push(
 ['农技服务记录','巡田 田间 农技员 稻田 叶色 地块 巡诊 农户 水稻 航拍',['田间服务方案','技术路线答辩','试点工作汇报'],'田间难题|巡田流程|现场记录|后续复查'],
 ['工艺设计提案','竹编 竹篾 灯罩 编织 试挂 灯具 胎具 收边',['产品设计提案','工艺说明','使用体验评审'],'材料与光线|制作工序|场景试挂|方案比较'],
 ['工程技术方案','水下 滑翔机 海试 传感器 水温 断面 观测 浮力',['观测方案','工作原理答辩','试验复核报告'],'观测目标|工作原理|数据核查|海试复核']);
$('manualType').replaceChildren(new Option('自动识别',''),...categories.map(c=>new Option(c[0],c[0])));
function detect(t){let scores=categories.map((v,i)=>{let hits=v[1].split(' ').filter(k=>t.includes(k));let score=hits.reduce((n,k)=>n+k.length+(t.slice(0,65).includes(k)?3:0)+(/策划书|计划书|画册|申报书|简历|调研报告|职业规划/.test(k)?12:0),0);return {v,hits,score}}).sort((a,b)=>b.score-a.score);let forced=scores.find(o=>o.v[0]===$('manualType').value);if(forced)return forced;return scores[0].score?scores[0]:scores.find(o=>o.v[0]==='项目材料')}
function pickCases(v,hits,topic){
 let words=[...new Set([...hits,...v[2],v[0].slice(0,2),...topic.match(/[\u4e00-\u9fff]{2}|[A-Za-z]{3,}/g)||[]])];
 let ranked=[];
 for(let r of library){let score=0;for(let k of words){if(r.scene.includes(k)||r.kind.includes(k))score+=7;else if(r.search.includes(k.toLowerCase()))score+=2}
 if(score>0)ranked.push([score+(r.checked?5:0)+(!/封面|配图/.test(r.tag)?2:0),r])}
 return ranked.sort((a,b)=>b[0]-a[0]).map(x=>x[1])
}
function shortText(t,n){let a=Array.from(t);return a.length>n?a.slice(0,n-1).join('')+'…':t}
function sections(t,topic){
 let parts=t.split(/\n+/).map(s=>s.replace(/^[#*\s]+/,'').trim()).filter(s=>s&&s!==topic),units=[];
 for(let s of parts){while(s.length>116){let k=s.lastIndexOf('，',115);k=k>38?k+1:112;units.push(s.slice(0,k));s=s.slice(k)}if(s)units.push(s)}
 if(units.length<4)units=units.flatMap(x=>x.split(/(?<=[。！？；])/)).filter(Boolean);
 return units
}
function generate(next=false){
 let src=$('raw').value.trim(),topic=$('topic').value.trim()||shortText(src.split(/[\n。！？]/)[0].replace(/^#+\s*/,''),32);
 if(!src||!topic){$('notice').textContent='请先导入材料或粘贴正文。';$('raw').focus();return}
 sourceTopic=$('topic').value.trim();let pieces=demoMode?example.pages.slice(1).map(p=>p.heading.replace(/[？。]$/,'')+'：'+p.body):sections(src,topic);if(!pieces.length)pieces=[src];
 batch=next?batch+1:0;selected=0;pos=0;stamp=src;
 let {v,hits}=detect(topic+'\n'+lastNames+'\n'+src),refs=pickCases(v,hits,topic),names=v[3].split('|');
 let orders=[[0,1,2,3],[2,0,1,3],[1,2,3,0],[3,0,1,2],[0,2,3,1],[2,1,0,3]];
 let applied=new Set();
 decks=v[2].map((label,i)=>{
 let ref=i===0&&chosen?chosen:refs.slice(batch*3).find(x=>!applied.has(x))||refs[i%refs.length];if(ref)applied.add(ref);
 let mode=(i+batch+(ref?.mode||0))%3,ti=(categories.findIndex(c=>c===v)+i+batch*3)%themes.length,T=themes[ti].slice();
 if(ref?.hue){let rgb=ref.hue.slice(1).match(/../g).map(s=>parseInt(s,16));if(Math.max(...rgb)-Math.min(...rgb)>35){T[2]=rgb.map(v=>Math.round(v*.64).toString(16).padStart(2,'0')).join('');T[1]=rgb.map(v=>Math.round(v*.22).toString(16).padStart(2,'0')).join('')}}
 if(demoMode){mode=(i+batch)%3;T=themes[[1,5,0][example.id]].slice()}
 let order=orders[(i+batch)%6];if(demoMode&&batch===0)order=[[[0,1,2,3],[1,0,2,3],[2,0,1,3]],[[0,1,2,3],[1,0,2,3],[2,3,0,1]],[[0,1,2,3],[1,0,2,3],[3,2,1,0]]][example.id][i];let used=new Set(),mapped=[];
 for(let j of order){let best=-1,score=-1;
 pieces.forEach((p,k)=>{if(used.has(k))return;let s=(demoMode&&j===k?500:0)+(patterns[j].test(p)?7:0)+(p.includes(names[j].slice(0,2))?9:0)+(k===j?2:0)+(p.length>9?2:0)+(i===1&&/\d/.test(p)?1:0)+1/(1+Math.abs(k-j-batch));if(s>score){best=k;score=s}});
 if(best>=0){used.add(best);mapped[j]={piece:pieces[best],hit:patterns[j].test(pieces[best])||pieces[best].includes(names[j].slice(0,2)),idx:best}}}
 let pages=[{heading:topic,body:demoMode?example.pages[0].body:label+'  ·  '+v[0]}];
 for(let j of order){
 let item=mapped[j],text=item?.piece||'',title=names[j],m=text.match(/^([^：:]{2,18})[：:](.+)$/);
 if(m){title=m[1];text=m[2]}else if(item&&!item.hit)title=shortText(text.split(/[，。]/)[0],17);
 if(demoMode){let row=example.pages[j+1];title=row.heading;text=row.body}if(!item)text='待补充'+title+'相关材料';
 pages.push({heading:title,body:text})}
 return {label,ref,full:demoMode,pages:pages.map((p,n)=>({...p,art:demoMode?example.pages[n?order[n-1]+1:0].art:null,topic,n,label,mode,theme:T,photos:pics,form:demoMode?'':ref?.form,demo:demoMode,nav:order.map((k,l)=>mapped[k]?.hit||demoMode?names[k]:shortText(pages[l+1].heading,6)),section:order[n-1],count:pages.length}))}
 });
 $('results').hidden=false;
 
 $('kind').textContent=hits.length||$('manualType').value?'识别结果 · '+v[0]:'待确认 · 请选择材料类型';
 $('rank').textContent=topic;
 $('useScene').textContent='推荐用途  '+v[2].join('  ·  ');
 $('reason').textContent=($('manualType').value?'按你选择的类型整理。':hits.length?'材料提到了'+hits.slice(0,4).join('、')+'。':'还看不出明确用途，可手动选类型。')+
 (demoMode?['先把疑点落到田块上，再说明谁去检查、怎样回访。','先让人看清编织细节，再用餐桌上的光线检验设计。','先提出观测问题，再解释设备怎样工作、数据如何核对。'][example.id]+'下面三种讲法共用这套 Image 图，按讲述顺序排列。':(pieces.length<4?'原文较少，已标出需要补充的页面。':'按原文重点比较三种讲法。')+'快速排版只作初稿，确认文案后可用 Image 逐页设计。');
 $('notice').textContent=demoMode?'已载入完整案例。点击下方任一方向查看内页。':'请核对摘录，长材料可按原文展开。';pos=demoMode?1:0;draw();$('results').scrollIntoView()
}
function refresh(){if(decks.length&&$('raw').value.trim()===stamp)draw()}
function preview(p){let c=el('canvas');c.width=1600;c.height=900;render(p,c);let thumb=el('canvas');thumb.width=480;thumb.height=270;thumb.getContext('2d').drawImage(c,0,0,480,270);return thumb}
function draw(){
 let d=decks[selected];pos=Math.min(pos,d.pages.length-1);let p=d.pages[pos];$('total').textContent='当前方案 '+d.pages.length+' 页';$('expand').disabled=!!d.full;$('expand').textContent=d.full?'已展开全文':'按原文展开整套';$('pickPhoto').replaceChildren(new Option('自动选择',''),new Option('不用配图','-1'),...pics.map((o,i)=>new Option('配图 '+(i+1),i)));$('pickPhoto').value=p.photo??'';$('choices').replaceChildren();$('strip').replaceChildren();
 decks.forEach((deck,i)=>{let b=el('button',null,i===selected?'on':'');let first=deck.pages[1]||deck.pages[0];b.append(preview(first),el('span',deck.label),el('em',shortText(first.heading,23)));b.onclick=()=>{selected=i;pos=deck.pages.length>1?1:0;draw()};$('choices').append(b)});
 d.pages.forEach((pg,j)=>{let b=el('button',null,j===pos?'on':'');b.setAttribute('aria-label','查看第'+(j+1)+'页');b.append(preview(pg));b.onclick=()=>{pos=j;draw()};$('strip').append(b)});
 render(p,$('large'));$('current').textContent='PAGE '+pad(pos+1)+' / '+pad(d.pages.length);$('plan').textContent=d.label;
 $('match').replaceChildren();let matchRef=pageRef(p,d);if(matchRef){let b=el('button',nameOf(matchRef)+' · '+matchRef.tag);b.onclick=()=>inspect(matchRef);$('match').append(b)}else $('match').textContent='内置结构 · '+(!pos?'封面与开场':p.section===1?'技术及执行流程':p.section===2?'成果与记录':'场景与判断');
 $('layoutMode').hidden=!p.art;for(let id of ['title','body','pickPhoto'])$(id).disabled=!!p.art;
 if(p.art)$('match').textContent='Image 整页效果 · 可下载图片版，修改需切换排版稿或重新出图。';
 $('download').textContent=d.pages.some(x=>x.art)?'下载图片版 PPTX':'下载本套 PPTX';
 $('title').value=p.heading;$('body').value=p.body;$('body').maxLength=pos?180:94;$('saveMsg').textContent=''
}
function edit(){let d=decks[selected],p=d.pages[pos],clone={...p,heading:$('title').value,body:$('body').value};try{render(clone,$('large'));Object.assign(p,clone);$('strip').children[pos].firstChild.replaceWith(preview(p));if(pos===1||d.pages.length===1){let b=$('choices').children[selected];b.firstChild.replaceWith(preview(p));b.lastChild.textContent=shortText(p.heading,23)}$('saveMsg').textContent=''}catch{render(p,$('large'));$('saveMsg').textContent='当前文字放不下，尚未应用。请删减或减少换行。'}}
$('title').oninput=$('body').oninput=edit;
$('make').onclick=()=>generate();$('again').onclick=()=>generate(true);
$('clear').onclick=()=>{decks=[];$('manualType').value='';demoMode=false;pics=[];$('photoState').textContent='';chosen=null;lastNames='';$('raw').value=$('topic').value='';$('results').hidden=true;$('choices').replaceChildren();$('strip').replaceChildren();$('notice').textContent='材料已清空。'};
async function loadExample(k){
 let d=await exhibit(k);if(d.pages.length!==5)return;
 example={...d,id:[1,0,2][k]};demoMode=true;pics=[];lastNames='';chosen=null;
 $('manualType').value='';$('topic').value=d.label;$('raw').value=d.pages.slice(1).map(p=>p.heading.replace(/[？。]$/,'')+'：'+p.body).join('\n');$('photoState').textContent='Image 示例 · '+d.label+' · 5 页';generate()
}
$('demo').onclick=()=>loadExample(0);
$('layoutMode').onclick=()=>{for(let p of decks[selected].pages){p.art=null;p.demo=false;p.nav=[]}draw();$('saveMsg').textContent='已切换为文字排版稿，原效果图保留在案例展示中。'};
$('manualType').onchange=()=>{demoMode=false;if($('raw').value.trim())generate()};
$('topic').addEventListener('input',()=>{demoMode=false;if(decks.length)$('results').hidden=true});
function save(blob,name){let a=el('a');a.href=URL.createObjectURL(blob);a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),30000)}
async function doc(d){
 let ppt=new PptxGenJS();ppt.layout='LAYOUT_WIDE';ppt.title=d.pages[0].heading;ppt.author='PPT大王';
 for(let p of d.pages){
 let s=ppt.addSlide();if(p.art){s.addImage({data:"data:image/jpeg;base64,"+await toData(await(await fetch(p.art.src)).blob()),x:0,y:0,w:13.333333,h:7.5});s.addNotes([p.heading+'\n'+p.body]);continue}let c=el('canvas');c.width=1600;c.height=900;let lines=render(p,c,true);
 s.addImage({data:c.toDataURL('image/png'),x:0,y:0,w:13.333333,h:7.5});
 for(let t of lines)s.addText(t.text,{x:t.x/120,y:t.y/120,w:(t.w+22)/120,h:t.size*1.28/120,margin:0,fontFace:'Microsoft YaHei',fontSize:t.size*.59,bold:t.bold,color:t.color,align:'left',valign:'top',wrap:false,paraSpaceAfter:0,paraSpaceBefore:0,objectName:t.text.slice(0,24)})
 }return ppt.write({outputType:'blob'})
}
async function download(all){
 if(busy)return;busy=true;let data=decks;$('saveMsg').textContent='正在制作…';
 try{if(all){let zip=new JSZip();for(let d of data)zip.file(d.label+'.pptx',await doc(d));save(await zip.generateAsync({type:'blob'}),'三套演示方案.zip')}
 else{let d=data[selected];save(await doc(d),d.label+'.pptx')}$('saveMsg').textContent='已生成，请查看浏览器下载。'}catch(e){$('saveMsg').textContent='未能导出，请检查文字长度或使用桌面浏览器。';console.error(e.name)}finally{busy=false}
}
$('download').onclick=()=>download(false);$('all').onclick=()=>download(true);$('png').onclick=()=>$('large').toBlob(b=>save(b,'演示页'+pad(pos+1)+'.png'));


async function extract(f){
 if(f.size>80*1024*1024)throw Error('单个文件上限 80 MB');
 let ext=f.name.split('.').pop().toLowerCase(),lines=[];
 if(ext==='pdf'){
 let pdf=await import('./vendor/pdf.min.mjs');pdf.GlobalWorkerOptions.workerSrc=new URL('vendor/pdf.worker.min.mjs',document.baseURI).href;
 let src=await pdf.getDocument({data:await f.arrayBuffer(),isEvalSupported:false,useSystemFonts:true}).promise;
 try{for(let i=1;i<=src.numPages;i++){let p=await src.getPage(i);lines.push((await p.getTextContent()).items.map(t=>(t.str||'')+(t.hasEOL?'\n':'')).join(''));p.cleanup()}}finally{await src.destroy()}
 }else if(['pptx','docx','xlsx'].includes(ext)){
 let zip=await JSZip.loadAsync(await f.arrayBuffer()),names=Object.keys(zip.files),total=0;
 let xml=async path=>{let item=zip.file(path);if(!item||(total+=item._data.uncompressedSize)>64*1024*1024)throw Error();let d=new DOMParser().parseFromString(await item.async('string'),'application/xml');if(d.querySelector('parsererror'))throw Error();return d};
 let tags=(node,t)=>[...node.getElementsByTagNameNS('*',t)];
 if(ext==='xlsx'){let arr=zip.file('xl/sharedStrings.xml')?tags(await xml('xl/sharedStrings.xml'),'si').map(s=>s.textContent):[];
 for(let name of names.filter(k=>/^xl\/worksheets\/sheet\d+\.xml$/.test(k))){for(let row of tags(await xml(name),'row'))lines.push(tags(row,'c').map(c=>c.getAttribute('t')==='s'?arr[+c.textContent]:c.textContent).join(' '))}
 }else{let paths=['word/document.xml'];
 if(ext==='pptx'){
 let rel=new Map(tags(await xml('ppt/_rels/presentation.xml.rels'),'Relationship').map(r=>[r.getAttribute('Id'),r.getAttribute('Target')]));
 paths=tags(await xml('ppt/presentation.xml'),'sldId').map(n=>rel.get(n.getAttribute('r:id'))).filter(Boolean).map(k=>k.startsWith('/')?k.slice(1):'ppt/'+k)}
 for(let path of paths){for(let p of tags(await xml(path),'p'))lines.push(tags(p,'t').map(t=>t.textContent).join(''))}}
 }else if(['txt','md','csv','htm','html'].includes(ext)){
 let s=await f.text();if(ext.startsWith('htm')){let t=document.createElement('template');t.innerHTML=s;t.content.querySelectorAll('script,style,noscript,iframe').forEach(n=>n.remove());t.content.querySelectorAll('p,li,br,div,h1,h2,h3').forEach(n=>n.after('\n'));s=t.content.textContent}lines=[s]
 }else throw Error();
 return lines.join('\n').replace(/[\u0000-\u0008\u000b-\u001f\u00a0\u3000]/g,' ').replace(/\n\s*\n/g,'\n').trim()
}
async function take(files){
 let texts=[],names=[],failed=0;if(!files.length)return;
 $('upload').disabled=true;$('make').disabled=true;
 for(let f of files){$('notice').textContent='正在本机读取第 '+(texts.length+failed+1)+' 份材料…';try{let t=await extract(f);if(!t)throw Error();texts.push(t);names.push(f.name)}catch{failed++}}
 $('upload').disabled=$('make').disabled=false;$('files').value='';
 if(texts.length){$('manualType').value='';if(demoMode){pics=[];$('photoState').textContent=''}demoMode=false;lastNames=names.join(' ');$('topic').value='';$('raw').value=texts.join('\n');generate()}
 if(failed)$('notice').textContent=failed+' 份文件未提取到正文。请使用有文字层的文件，或粘贴正文。'+(texts.length?'其余材料已生成。':'')
}
$('upload').onclick=()=>$('files').click();$('files').onchange=e=>take([...e.target.files]);
$('drop').ondragover=e=>{e.preventDefault();$('drop').classList.add('hover')};$('drop').ondragleave=()=>$('drop').classList.remove('hover');
$('drop').ondrop=e=>{e.preventDefault();$('drop').classList.remove('hover');take([...e.dataTransfer.files])};


$('pickPhoto').onchange=()=>{decks[selected].pages[pos].photo=$('pickPhoto').value;draw()};
$('photoBtn').onclick=()=>$('photos').click();
$('photos').onchange=async e=>{let arr=[];try{for(let f of e.target.files){let img=new Image();img.src=URL.createObjectURL(f);await img.decode();arr.push({img})}
pics=arr;demoMode=false;$('photoState').textContent=arr.length+' 张本机配图。请逐页核对用途。';for(let d of decks)for(let p of d.pages){p.photos=pics;p.demo=false;p.art=null;delete p.photo}if(decks.length)draw()
}catch{$('photoState').textContent='图片无法读取，请改用 PNG 或 JPG。'}e.target.value=''};
$('raw').addEventListener('input',()=>{$('results').hidden=true;if(demoMode){demoMode=false;pics=[];$('photoState').textContent=''}lastNames=''});
$('expand').onclick=()=>{
 let d=decks[selected],first=d.pages[0],parts=stamp.split(/\n+/).map(x=>x.trim()).filter((x,i)=>x&&(i!==0||x!==first.topic)),all=[];
 if(stamp!==$('raw').value.trim()){$('total').textContent='原文已改变，请先重新匹配。';return}
 for(let t of parts){while(t.length>122){let k=Math.max(...['。','；','！','？','，',' '].map(v=>t.lastIndexOf(v,120)));if(k<40)k=109;all.push(t.slice(0,k+1));t=t.slice(k+1)}if(t)all.push(t)}
 if(!all.length){$('total').textContent='请提供正文段落。';return}
 let group=all.map((text,k)=>{let match=text.match(/^([^：:]{2,26})[：:](.+)$/),sec=patterns.findIndex(r=>r.test(text));if(sec<0)sec=Math.min(3,Math.floor(k*4/all.length));
 return {...first,body:match?match[2]:text,heading:match?match[1]:shortText(text.split(/[，。？！]/)[0],24),section:sec,photo:'',nav:[],n:k+1,count:all.length+1}});
 if(selected===1)group.sort((a,b)=>[2,0,1,3].indexOf(a.section)-[2,0,1,3].indexOf(b.section));
 if(selected===2)group.sort((a,b)=>[1,2,3,0].indexOf(a.section)-[1,2,3,0].indexOf(b.section));
 group.forEach((p,j)=>p.n=j+1);d.pages=[{...first,count:group.length+1},...group];d.full=true;pos=0;draw();$('total').textContent='已按原文重新排入 '+group.length+' 段，含封面共 '+d.pages.length+' 页。'
};

