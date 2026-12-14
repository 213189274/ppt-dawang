"""Collect previews from the exact Codex thread that started this task."""
import io,json,re,shutil,hashlib
from pathlib import Path
from PIL import Image

UUID = r'[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}'

def digest(p):
    with p.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()

def safe_image(p):
    try:
        if not p.is_file() or p.is_symlink() or p.stat().st_size>40*1024**2:return False
        with Image.open(p) as im:
            if im.format!='PNG' or im.width*im.height>40000000:return False
            im.verify()
        return True
    except (OSError,ValueError,SyntaxError,Image.DecompressionBombError):
        return False

def from_events(out, events, started, root=None):
    # Use structured CLI metadata only. Never follow a path in a model's reply.
    for line in io.BytesIO(events or b''):
        try:evt=json.loads(line)
        except ValueError:continue
        if not isinstance(evt,dict) or evt.get('type')!='thread.started':continue
        sid=evt.get('thread_id')
        if not isinstance(sid,str) or not re.fullmatch(UUID,sid):return 0
        return recover(out,sid,started,root)
    return 0

def recover(out,sid,started,root=None):
    if not re.fullmatch(UUID,sid) or out.resolve()!=out.absolute():return 0
    base=(root or Path.home()/'.codex'/'generated_images').resolve()
    source=base/sid
    if not source.is_dir() or source.resolve()!=source:return 0
    if any(p.suffix.lower() in ('.jpg','.jpeg','.webp','.png') for p in out.iterdir()):return 0
    pages=[]
    for p in source.glob('exec-*.png'):
        if re.fullmatch('exec-'+UUID+r'\.png',p.name) and p.resolve().parent==source and p.stat().st_mtime>=started-2 and safe_image(p):
            pages.append(p)
    seen=set()
    for p in sorted(pages,key=lambda p:(p.stat().st_mtime_ns,p.name))[:50]:
        h=digest(p)
        if h in seen:continue
        dest=out/f'page-{len(seen)+1:02}.png'
        if dest.exists() or dest.is_symlink():continue
        with p.open('rb') as src,dest.open('xb') as dst:shutil.copyfileobj(src,dst)
        seen.add(h)
    return len(seen)

def mark(out):
    if out.resolve()!=out.absolute():return
    pages={p.name:digest(p) for p in out.glob('*.png') if re.fullmatch(r'page-\d{1,4}\.png',p.name) and safe_image(p)}
    marker=out.parent/'preview-index.json'
    if pages and not marker.exists() and not marker.is_symlink():
        with marker.open('x',encoding='utf8') as f:json.dump(pages,f)

def reopen(home,uid):
    if not re.fullmatch('[a-f0-9]{32}',uid):return None
    folder=home.resolve()/'jobs'/uid
    marker=folder/'preview-index.json'
    out=folder/'output'
    try:
        if out.resolve()!=out or marker.resolve()!=marker or marker.stat().st_size>16384:return None
        manifest=json.loads(marker.read_text('utf8'))
        if not isinstance(manifest,dict):return None
        valid={n:h for n,h in manifest.items() if re.fullmatch(r'page-\d{1,4}\.png',n) and safe_image(out/n) and digest(out/n)==h}
        if valid:return dict(running=False,preview=True,output=str(out),reopened=valid,status='已恢复本次效果图')
    except (ValueError,OSError):pass
    return None

