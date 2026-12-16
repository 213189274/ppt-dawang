"""Inspect uploaded decks independently. Failed inputs never expose a partial PPTX."""
from pathlib import Path
import re,zipfile,tempfile
import pptx_compress,pptx_image_quality
def check(inputs,out,limit,progress):
    if not 1<=len(inputs)<=50 or not 0<limit<=10000:raise ValueError('体积或数量超出范围')
    lines=[];done=0;met=0
    for i,(name,src) in enumerate(inputs,1):
        label=re.sub(r'[^ \w().-]','_',Path(name).stem)[:48].strip(' .') or '演示稿'
        prefix=f'{i:02d}-{label}-' if len(inputs)>1 else ''
        progress(f'正在检查 {i}/{len(inputs)} · {label}')
        try:
            with zipfile.ZipFile(src) as z:
                if len(z.infolist())>12000 or sum(e.file_size for e in z.infolist())>512*1024**2:raise ValueError()
                if 'ppt/presentation.xml' not in z.namelist():raise ValueError()
            with tempfile.TemporaryDirectory(dir=out.parent) as temp:
                dst=Path(temp)/'检查副本.pptx'
                audit=pptx_image_quality.inspect_images(src)
                report=pptx_compress.compress_pptx(src,dst,max_mb=limit)
                state='达到体积目标' if report['target_met'] else '未达到体积目标'
                line=f'{i:02d} {label} · {state} · {src.stat().st_size/1e6:.2f} MB → {dst.stat().st_size/1e6:.2f} MB'
                with zipfile.ZipFile(dst) as z:
                    if z.testzip():raise ValueError()
                for filename,data in [('图片检查.md',pptx_image_quality.markdown_report(audit)),('压缩报告.md',pptx_compress.markdown_report(report))]:
                    (out/(prefix+filename)).write_text(data,'utf8')
                dst.replace(out/(prefix+'检查副本.pptx'))
                done+=1;met+=int(bool(report['target_met']))
        except Exception as e:
            issue='无法读取，请检查文件是否受密码保护或已损坏' if isinstance(e,(ValueError,zipfile.BadZipFile,KeyError)) else '副本未通过检查，已保留原文件'
            line=f'{i:02d} {label} · {issue}'
            (out/(prefix+'检查失败.txt')).write_text(line,'utf8')
        lines.append(line)
    if len(inputs)>1:(out/'处理清单.md').write_text('\n\n'.join(lines),'utf8')
    return lines[0] if len(lines)==1 else f'共 {len(inputs)} 份，已检查 {done} 份，达到体积目标 {met} 份，失败 {len(inputs)-done} 份。原文件均保留。'
