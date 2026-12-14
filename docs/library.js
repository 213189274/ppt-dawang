'use strict';
let library=[],chosen=null,folder=null,viewURL='',pool=[],limit=12,active=null;
const clean=x=>String(x||'').replace(/https?:\S+|公众号|微信|网站|原帖|网页|[a-z0-9._-]+\.(com|cn|net|org)\b/gi,'').slice(0,56);
function table(txt){
 let [names,...rows]=txt.replace(/^\uFEFF/,'').trimEnd().split(/\r?\n/),keys=names.split('\t');
 return rows.map(line=>Object.fromEntries(line.split('\t').map((x,i)=>[keys[i],x])))
}
function parseIndex(text,path=''){
 if(/^[\s\ufeff]*[\[{]/.test(text)){let a=JSON.parse(text.replace(/^\ufeff/,''));return (a.cases||a).map(x=>({kind:x.material,scene:x.scene,tag:x.tag||'内容页',layout:x.layout,search:[x.title,x.body,x.content].join(' ')}))}
 return table(text).map(r=>({kind:r.材料类型||r.材料类型预分类||'PPT',scene:r.使用场景||r.场景预分类,tag:r.页型||'内容页',layout:r.布局与证据||'',search:[r.标题,r.图内主题,r.案例,r.页面内容,r.检索正文].join(' '),pic:r.页图?path+r.页图:'',checked:!!r.覆盖状态&&/page-(type-)?index/.test(path+' '+(text.slice(0,160).includes('图内主题')?'page-index':''))}))
}
function styleFor(s){
 return /左|两侧|并排|双栏|对照/.test(s)?1:/下方|上下|通栏|横向|上半/.test(s)?2:0
}
function nameOf(r){return '本地案例 '+String(r.id).padStart(5,'0')}
function mount(items){
 let seen=new Set();library=[];chosen=null;
 for(let x of items){if(!x||typeof x!=='object')continue;
 let {kind,scene,tag,layout,search,pic,checked}=x;let form=x.form||(/流程|工序|链条|路径/.test(layout)?'process':/对照|并列|三栏|证书/.test(layout)?'matrix':'hero');kind=clean(kind)||'综合';scene=clean(scene)||'通用';tag=clean(tag)||'内容页';
 if(pic&&seen.has(pic)&&!checked)continue;if(pic)seen.add(pic);
 if(/广告|引流|装饰|图标|二维码|页眉|头像/.test(tag))continue;
 library.push({id:library.length+1,kind,scene,tag,form,mode:styleFor(layout),hue:String(layout||'').match(/#[0-9a-f]{6}/i)?.[0],checked,pic,search:[kind,scene,tag,search,layout].join(' ').toLowerCase()})
 }
 for(let [k,f,t] of [['category','kind','全部材料'],['scene','scene','全部场景']]){
 let options=[...new Set(library.flatMap(r=>r[f].split(' / ')))].sort();$(k).replaceChildren(new Option(t,''),...options.map(v=>new Option(v,v)))}
 $('browser').hidden=!library.length;$('forget').hidden=!library.length;$('state').textContent=library.length?'已连接本机 · '+library.length.toLocaleString()+' 条检索记录。新方案将优先匹配本地参考。':'当前没有连接案例库，可使用内置方法。';
 $('query').value='';filterRows();if(typeof refresh==='function')refresh()
}
function filterRows(){let q=$('query').value.trim().toLowerCase().split(/\s+/);pool=library.filter(r=>r.kind.includes($('category').value)&&r.scene.includes($('scene').value)&&q.every(k=>r.search.includes(k)));limit=12;showRows()}
function showRows(){
 $('count').textContent='找到 '+pool.length+' 条记录';$('rows').replaceChildren();$('more').hidden=pool.length<=limit;
 for(let r of pool.slice(0,limit)){let b=el('button');b.append(el('strong',nameOf(r)+' · '+r.tag),el('span',r.scene+' · '+(r.checked?'已审阅':'索引参考')));b.onclick=()=>inspect(r);$('rows').append(b)}
}
for(let k of ['query','category','scene'])$(k).oninput=filterRows;
$('more').onclick=()=>{limit+=12;showRows()};
async function fileAt(root,path){
 let parts=path.replace(/\\/g,'/').split('/');if(parts.some(k=>!k||k==='.'||k==='..'||k.includes(':')))throw Error();
 let tail=parts.pop();for(let k of parts)root=await root.getDirectoryHandle(k);return (await root.getFileHandle(tail)).getFile()
}
const forms=['先看现场，再解释细节','左右对照，标题与论据分区','上方标题，下方展开证据'];
async function inspect(r){
 if(!r)return;active=r;$('refname').textContent=nameOf(r)+' · '+r.tag;$('detail').textContent=r.kind+' · '+r.scene+' · '+forms[r.mode];$('picture').replaceChildren();$('ref').showModal();
 try{
 if(!r.pic||(!window.localBridge&&!/\.(png|webp|jpe?g|gif)$/i.test(r.pic)))throw Error();
 let img=el('img');img.alt='本地参考页';
 if(window.localBridge&&/^[a-f0-9]{24}$/.test(r.pic))img.src='/photo/'+r.pic;else if(folder){let f=await fileAt(folder,r.pic);if(active!==r)return;img.src=viewURL=URL.createObjectURL(f)}
 else if(location.protocol==='file:'&&window.ownLibrary&&/^(local-material-library|2026-12-13-wechat-ppt)\//.test(r.pic)&&!r.pic.includes('..'))img.src='../'+r.pic.split('/').map(encodeURIComponent).join('/');
 else throw Error();
 img.onerror=()=>{$('picture').textContent='本页只显示结构参考。'};$('picture').append(img)
 }catch{$('picture').textContent='已读取结构索引。连接含图片的文件夹可查看对应原图。'}
}
$('close').onclick=()=>$('ref').close();$('ref').onclose=()=>{active=null;if(viewURL)URL.revokeObjectURL(viewURL);viewURL='';$('picture').replaceChildren()};
$('apply').onclick=()=>{chosen=active;$('ref').close();$('state').textContent='已选 '+nameOf(chosen)+' · '+forms[chosen.mode];if($('raw').value.trim())generate();else location.hash='studio'};
async function remember(v){
 let req=indexedDB.open('ppt-dawang-handles',1);req.onupgradeneeded=()=>req.result.createObjectStore('local');
 return new Promise((resolve,reject)=>{req.onerror=reject;req.onsuccess=()=>{let d=req.result,t=d.transaction('local','readwrite'),s=t.objectStore('local'),q=v===undefined?s.get('folder'):v?s.put(v,'folder'):s.delete('folder');t.oncomplete=()=>{resolve(q.result);d.close()};t.onabort=reject}})
}
async function connect(h){
 let rows=[];$('state').textContent='正在读取本地索引…';
 for(let prefix of ['','local-material-library/','2026-12-13-wechat-ppt/']){
 for(let file of ['page-type-index.tsv','同作者网站案例/page-index.tsv','page-index.tsv','candidates.tsv','articles.tsv','同作者网站案例/all-image-index.tsv']){
 try{let f=await fileAt(h,prefix+file);rows.push(...parseIndex(await f.text(),prefix))}catch(e){if(e.name!=='NotFoundError')throw e}
 }}
 if(!rows.length)throw Error('请选择包含索引的案例库文件夹，普通资料夹请先按下方指南建库。');
 folder=h;mount(rows);$('resume').hidden=true;await remember(h).catch(()=>{})
}
function report(e){if(e.name!=='AbortError')$('state').textContent='未能读取。请在桌面版 Edge 或 Chrome 打开，或使用「选择索引文件」导入 JSON、TSV。'}
$('link').onclick=async()=>{if(window.localBridge&&!library.length){mount(await(await fetch('/index.json')).json());if(library.length)return}if(!window.showDirectoryPicker){$('index').click();return}try{await connect(await showDirectoryPicker({mode:'read'}))}catch(e){report(e)}};
$('import').onclick=()=>$('index').click();
$('index').onchange=async e=>{try{let a=[];for(let f of e.target.files)a.push(...parseIndex(await f.text()));folder=null;await remember(null).catch(()=>{});mount(a)}catch(e){report(e)}e.target.value=''};
$('forget').onclick=async()=>{folder=null;mount([]);$('resume').hidden=true;await remember(null).catch(()=>{})};
if(window.localBridge){$('state').textContent='正在接入本机案例库…';fetch('/index.json').then(r=>r.json()).then(a=>mount(a)).catch(report)}else if(location.protocol==='file:'&&window.ownLibrary)mount(window.ownLibrary);
else remember().then(async h=>{if(!h)return;if(await h.queryPermission({mode:'read'})==='granted')return connect(h);$('resume').hidden=false;$('resume').onclick=async()=>{try{if(await h.requestPermission({mode:'read'})==='granted')await connect(h)}catch(e){report(e)}}}).catch(()=>{});
