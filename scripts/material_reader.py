"""Local, bounded document intake before making a model request. No macros or external links."""
import io, re, tempfile, threading, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image, ImageOps

_pdf_lock=threading.Lock()  # PDFium is not thread safe.
class Unreadable(ValueError):pass

def rank(texts,request):
    # Cover every requested page first, then prioritize relevant evidence over repeated headings.
    wanted=set()
    for x,y in re.findall(r'第\s*(\d{1,4})(?:\s*[-到至–]\s*(\d{1,4}))?\s*页',request):
        wanted.update(range(int(x)-1,min(int(y or x),len(texts))))
    keys=set(re.findall(r'(?=([\u4e00-\u9fff]{2}))|[A-Za-z0-9]{3,}',request[:3000]))-{''}
    keys.update(re.findall(r'[a-z0-9]{3,}',request.lower()[:3000]))
    if re.search('产业|企业|合作',request):keys.update(('企业','合作','示范','应用','推广','效益','增收'))
    labels=set(re.findall(r'(?=([\u4e00-\u9fff]{4}))',request[:1000]))
    def score(i):
        t=texts[i].lower()
        compact=''.join(t.split())
        heading=compact[:80]
        hits=sum(k in compact for k in keys)
        exact=sum(k in compact for k in labels)
        case=bool(re.search('产业|合作|企业',request) and re.search('客户案例|企业需求|产品指标',compact))
        return (i in wanted,any(k in heading for k in labels),exact>0,case,hits,not t.strip(),-i)
    return sorted(range(len(texts)),key=score,reverse=True)

def pdf(src,dest,limit,request):
    import pypdfium2 as lib
    texts=[];pics=[]
    with _pdf_lock,lib.PdfDocument(src) as doc:
        if not 0<len(doc)<=600:raise ValueError('页数超出处理范围')
        for p in doc:
            try:
                with_text=p.get_textpage()
                try:texts.append(with_text.get_text_bounded().strip()[:16000])
                finally:with_text.close()
            finally:p.close()
        order=rank(texts,request)
        if not any(texts) and not re.search(r'第\s*\d+\s*页',request) and len(doc)>limit and limit>1:
            order=[round(i*(len(doc)-1)/(limit-1)) for i in range(limit)]
        selected=sorted(order[:limit])
        # A compact visual index preserves the full slide sequence, including pages with no text.
        overview=[]
        if len(texts)>limit and limit:
            for begin in range(0,min(150,len(texts)),20):
                board=Image.new('RGB',(1680,1320),'white')
                from PIL import ImageDraw
                draw=ImageDraw.Draw(board)
                for i in range(begin,min(begin+20,len(texts))):
                    p=doc[i];x=(i-begin)%4*420;y=(i-begin)//4*264
                    try:
                        bmp=p.render(scale=min(416/p.get_width(),234/p.get_height()))
                        try:board.paste(bmp.to_pil(),(x,y+26))
                        finally:bmp.close()
                    finally:p.close()
                    draw.text((x+3,y+1),f'P{i+1}',fill='black',font_size=19)
                file=dest/f'index-{begin+1}.jpg'
                board.save(file,quality=88);overview.append(file)
                if len(overview)>=max(1,limit//3):break
        for i in selected:
            page=doc[i]
            try:
                scale=1600/max(page.get_size())
                bitmap=page.render(scale=scale)
                try:
                    path=dest/f'p{i+1:03}.jpg'
                    bitmap.to_pil().convert('RGB').save(path,quality=92)
                    pics.append(path)
                finally:bitmap.close()
            finally:page.close()
    if overview:
        selected=sorted(order[:max(0,limit-len(overview))])
        pics=[dest/f'p{i+1:03}.jpg' for i in selected]+overview
    indices=','.join(str(i+1) for i in selected)
    count=sum(len(x) for x in texts)
    data='\n'.join(f'[P{i+1}] '+texts[i] for i in sorted(range(len(texts)),key=lambda i:i not in selected) if texts[i])
    return data,pics,f'PDF 共 {len(texts)} 页，'+(f'提取 {count} 字' if count else '无文字层，按图阅读')+('，附页图 '+indices if selected else '，未附单独页图')+(f'，随后是第 1 至 {min(len(overview)*20,len(texts))} 页总览' if overview else '')

def office(src,dest,limit):
    text=[];pics=[]
    with zipfile.ZipFile(src) as z:
        if len(z.infolist())>12000 or sum(i.file_size for i in z.infolist())>300*1024**2:raise ValueError()
        def xml(name):
            if z.getinfo(name).file_size>24000000:raise ValueError()
            raw=z.read(name)
            if b'<!DOCTYPE' in raw.upper():raise ValueError()
            return ET.fromstring(raw)
        def join(node):return ''.join(e.text or '' for e in node.iterfind('.//{*}t'))
        if src.suffix=='.docx':
            text=[join(p) for p in xml('word/document.xml').iterfind('.//{*}p')]
            prefix='word/media/'
        else:
            strings=[join(s) for s in xml('xl/sharedStrings.xml')] if 'xl/sharedStrings.xml' in z.namelist() else []
            for name in sorted(n for n in z.namelist() if re.fullmatch(r'xl/worksheets/sheet\d+\.xml',n)):
                text.append(name)
                for row in xml(name).iterfind('.//{*}row'):
                    values=[]
                    for c in row.findall('{*}c'):
                        v=c.findtext('{*}v') or join(c)
                        if c.get('t')=='s' and v.isdigit():v=strings[int(v)]
                        values.append(c.get('r','')+'='+v)
                    text.append(' '.join(values))
                    if len(text)>50000:break
                if len(text)>50000:break
            prefix='xl/media/'
        for k in z.namelist():
            if len(pics)>=limit:break
            if not k.startswith(prefix) or not re.search(r'\.(png|jpe?g|webp)$',k,re.I):continue
            try:
                with Image.open(io.BytesIO(z.read(k))) as im:
                    if im.width*im.height>40000000:continue
                    im.thumbnail((1600,1600));path=dest/f'img-{len(pics)}.png'
                    ImageOps.exif_transpose(im).save(path);pics.append(path)
            except OSError:continue
    return '\n'.join(text),pics,src.suffix[1:].upper()+f'，附 {len(pics)} 张内嵌图'

def prepare(folder,files,request='',limit=12):
    import ppt_media
    docs=[p for p in files if p.suffix.lower() in ('.pdf','.pptx','.xlsx','.docx','.txt','.csv','.md')]
    images=[];parts=[];reports=[]
    visual=sum(p.suffix in ('.pdf','.pptx','.xlsx','.docx') for p in docs)
    for src in docs:
        if not src.is_file() or src.resolve().parent!=folder.resolve():raise Unreadable('原件路径不可用')
        dest=Path(tempfile.mkdtemp(prefix='read-',dir=folder))
        n=max(0,(limit-len(images))//max(1,visual))
        try:
            if src.suffix in ('.pdf','.pptx','.xlsx','.docx'):
                visual-=1
                if src.suffix=='.pdf':body,pics,info=pdf(src,dest,n,request)
                elif src.suffix=='.pptx':
                    pages,pics,total,failed=ppt_media.collect(src,dest/'originals',n)
                    info=f'PPTX 共 {len(pages)} 页，{total} 张去重原图，附 {len(pics)} 张图索引'+(f'，{failed} 项未解码' if failed else '')
                    body='\n'.join(f"[SLIDE {p['page']}] "+p['text']+' '+','.join(a['file'] for a in p['pictures']) for p in pages)
                else:body,pics,info=office(src,dest,n)
            else:
                with src.open('rb') as f:raw=f.read(1024*1024)
                try:body=raw.decode('utf-8-sig')
                except UnicodeError:body=raw.decode('gb18030',errors='replace')
                pics=[];info=src.suffix[1:].upper()
            if not body.strip() and not pics:raise ValueError()
        except Exception as exc:
            raise Unreadable(f'{src.name} 未能读取，已停止提交。请检查文件是否加密、损坏、超过解析上限或缺少读取组件。') from exc
        quota=60000//len(docs)
        summary=src.name+' · '+info+('，正文为节选' if len(body)>quota else '')
        reports.append(summary)
        parts.append(summary+'\n'+body[:quota]);images.extend(pics)
    return images,'\n'.join(parts),'；'.join(reports)
