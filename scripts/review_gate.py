"""Local release gate. Never treat a successful export as a visual review."""
import argparse,hashlib,json,sys
from pathlib import Path
from PIL import Image,ImageStat,ImageFilter
from pptx_preflight import inspect_pptx

def require(value,reason):
    if not value:raise ValueError(reason)
def digest(f):
    with f.open('rb') as stream:
        sha=hashlib.sha256()
        for b in iter(lambda:stream.read(1048576),b''):sha.update(b)
        return sha.hexdigest()

def visual(f):
    """Return content distribution, never crop or overwrite an original."""
    with Image.open(f) as im:
        w,h=im.size
        a=im.convert('L').resize((192,108))
        density=a.filter(ImageFilter.FIND_EDGES)
        zones=[round(ImageStat.Stat(density.crop((i+2,j+2,i+62,j+34))).mean[0],1)
               for j in (0,36,72) for i in (0,64,128)]
        return {'width':w,'height':h,'contrast':round(ImageStat.Stat(a).stddev[0],2),'detail':zones,'sha256':digest(f)}

def save_baselines(files,path):
    rows={}
    for f in files:
        try:
            item=visual(f)
            if item['contrast']<4 or item['width']<180:continue
            rows.setdefault(item['sha256'][:16],item)
        except (OSError,ValueError):continue
    path.write_text(json.dumps(rows,indent=2),'utf8')
    return rows

def safe(root,name):
    require(isinstance(name,str) and Path(name).name==name and ':' not in name,'仅接受当前目录内的独立文件')
    f=root/name
    require(f.is_file() and not f.is_symlink() and f.resolve().parent==root.resolve(),'未找到 '+name)
    return f

def inspect(out,baselines):
    require(baselines,'没有可核对的案例图片，暂存草稿。请匹配同类内页再验收')
    require((out/'review.json').is_file(),'缺少 review.json 逐页对照记录')
    report=json.loads(safe(out,'review.json').read_text('utf-8-sig'))
    files=report.get('files',[])
    require(files and isinstance(files,list),'没有申报成品')
    approved={};comparison=[]
    for spec in files:
        ppt=safe(out,spec['name'])
        require(ppt.suffix.lower()=='.pptx','请逐个核验 PPTX')
        require(spec.get('sha256')==digest(ppt),'文件在审阅后发生变化，须重新验收')
        audit=inspect_pptx(ppt)
        require(not audit['errors'],'PPTX 结构异常')
        pages=spec.get('pages',[])
        require(len(pages)==audit['slide_count']>0,'对照记录与页数不一致')
        used=set();comments=set()
        for n,page in enumerate(pages,1):
            def check(ok,msg):require(ok,f'第 {n} 页，'+msg)
            check(page.get('page')==n,'缺页或页序有误')
            ref=page.get('reference')
            check(ref in baselines,'未关联本次有效案例')
            check(page.get('verdict')=='pass' and page.get('visual_review') is True,'未通过目视复核')
            for k in ['claim','evidence','layout','readability','comparison']:
                value=page.get(k)
                check(isinstance(value,str) and len(value.strip())>=5 and value.strip() not in ('已检查无问题','已通过检查'),'需要具体说明 '+k)
            check(page['comparison'] not in comments,'对照评语与其他页面重复')
            comments.add(page['comparison'])
            img=safe(out,page['render'])
            v=visual(img)
            check(v['sha256']==page.get('render_sha256'),'渲染图与审阅记录不符')
            check(v['sha256'] not in used and v['sha256'][:16] not in baselines,'重复页面或直接复制参考页')
            used.add(v['sha256'])
            check(v['contrast']>=4 and max(v['detail'])>=1,'疑似空白页')
            check(max(v['width'],v['height'])>=1200,'请用足够尺寸渲染后再核对细字')
            comparison.append(dict(file=ppt.name,page=n,reference=ref,reference_detail=baselines[ref]['detail'],actual_detail=v['detail'],comparison=page['comparison']))
        approved[ppt.name]=spec['sha256']
    require(set(approved)=={f.name for f in out.iterdir() if f.suffix.lower()=='.pptx'},'存在尚未检查的演示文件')
    (out/'comparison.json').write_text(json.dumps(comparison,ensure_ascii=False,indent=2),'utf8')
    return approved

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('job',type=Path);args=parser.parse_args()
    try:print(inspect(args.job/'output',json.loads((args.job/'reference-layouts.json').read_text('utf8'))))
    except Exception as e:sys.exit('未通过交付检查 '+str(e))

