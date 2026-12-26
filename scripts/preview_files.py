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

def existing_outputs(sid,root=None):
    """Record files already present before the turn, including incomplete writes."""
    if not re.fullmatch(UUID,sid):return frozenset()
    source=(root or Path.home()/'.codex'/'generated_images').resolve()/sid
    if source.resolve()!=source:return frozenset()
    try:
        return frozenset(f.name for f in source.iterdir() if f.name.startswith('exec-') and f.name.endswith('.png'))
    except FileNotFoundError:
        return frozenset()

def recover(out,sid,started,root=None,*,exclude=frozenset()):
    if not re.fullmatch(UUID,sid) or out.resolve()!=out.absolute():return 0
    base=(root or Path.home()/'.codex'/'generated_images').resolve()
    source=base/sid
    if not source.is_dir() or source.resolve()!=source:return 0
    if any(p.suffix.lower() in ('.jpg','.jpeg','.webp','.png') for p in out.iterdir()):return 0
    pages=[]
    for p in source.glob('exec-*.png'):
        if p.name in exclude:continue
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

def mark(out,proof=None):
    if out.resolve()!=out.absolute():return
    pages={p.name:digest(p) for p in out.glob('*.png') if re.fullmatch(r'page-\d{1,4}\.png',p.name) and safe_image(p)}
    if proof is not None:pages={k:v for k,v in pages.items() if proof.get(k)==v}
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


def collect_generated(out,sid,started,root=None,*,exclude=frozenset()):
    """Accept only originals from this generation session, never a rendered substitute."""
    import tempfile
    valid={}
    with tempfile.TemporaryDirectory() as tmp:
        scratch=Path(tmp).resolve()
        recover(scratch,sid,started,root,exclude=exclude)
        generated={digest(p):p for p in sorted(scratch.glob("page-*.png"))}
        for p in sorted(out.glob("page-*.png")):
            if re.fullmatch(r"page-\d{2,4}\.png",p.name) and safe_image(p):
                h=digest(p)
                if h in generated:
                    valid[p.name]=h
                    del generated[h]
        for h,src in generated.items():
            for i in range(1,1001):
                target=out/f"page-{i:02}.png"
                if target.exists() or target.is_symlink():continue
                with target.open("xb") as f:f.write(src.read_bytes())
                valid[target.name]=h
                break
    return valid

def final_selection(proof,sid,reply,root=None):
    # Only inspect a verified file in this session. Never open a path supplied by a reply.
    if not sid or not re.fullmatch(UUID,sid) or not proof:return []
    base=(root or Path.home()/'.codex'/'generated_images').resolve()
    home=base/sid
    if home.resolve()!=home:return []
    selected=[]
    for match in re.finditer(r'exec-'+UUID+r'\.png',reply or ''):
        p=home/match.group()
        if p.resolve()!=p or not safe_image(p):continue
        h=digest(p)
        for name,v in proof.items():
            if v==h and name not in selected:selected.append(name)
    return selected
