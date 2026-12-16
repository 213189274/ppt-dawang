"""Temporary, process-local upload receipts. Nothing is sent to a model on upload."""
import collections, hashlib, io, secrets, threading, time, zipfile
from PIL import Image
from pathlib import Path

cache=collections.OrderedDict()
lock=threading.RLock()
cap=256*1024**2
ttl=1800

def purge():
    with lock:
        now=time.monotonic()
        for k in list(cache):
            if cache[k][0]<=now:del cache[k]
        while sum(len(v[2]) for v in cache.values())>cap:cache.popitem(last=False)

def stage(ext,data):
    token=secrets.token_hex(20)
    summary=ext[1:].upper()
    try:
        if ext=='.pdf':
            import pypdfium2 as pdf,material_reader
            with material_reader._pdf_lock,pdf.PdfDocument(data) as doc:summary+=f' · {len(doc)} 页'
        elif ext in ('.docx','.pptx','.xlsx'):
            import re
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                if ext=='.pptx':summary+=' · %s 页'%sum(bool(re.fullmatch(r'ppt/slides/slide\d+\.xml',n)) for n in z.namelist())
                if ext=='.xlsx':summary+=' · %s 张表'%sum(bool(re.fullmatch(r'xl/worksheets/sheet\d+\.xml',n)) for n in z.namelist())
                if ext=='.docx' and 'word/document.xml' not in z.namelist():raise ValueError()
        elif ext in ('.png','.jpg','.jpeg','.webp'):
            with Image.open(io.BytesIO(data)) as im:
                summary+=f' · {im.width} × {im.height}';im.verify()
    except Exception:summary+=' · 文件结构待检查'
    with lock:
        cache[token]=(time.monotonic()+ttl,ext,data)
        purge()
    return dict(token=token,summary=summary,bytes=len(data),sha256=hashlib.sha256(data).hexdigest())

def read(token,ext):
    with lock:
        purge()
        row=cache.get(token)
        if not row or row[1]!=ext:raise ValueError('expired')
        return row[2]
