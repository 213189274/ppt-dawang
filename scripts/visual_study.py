"""Offline page measurements. They guide review, never render pages or imply acceptance."""
import json,time,sqlite3,hashlib,os,threading,datetime
from pathlib import Path
from PIL import Image,ImageStat
def fingerprint(pic):
    with Image.open(pic) as im:
        if im.width*im.height>36000000 or min(im.size)<200:return None
        im.draft('RGB',(180,108))
        rgb=im.convert('RGB').resize((120,72))
    grey=rgb.convert('L')
    cells=[ImageStat.Stat(grey.crop((x,y,x+30,y+24))) for y in range(0,72,24) for x in range(0,120,30)]
    return json.dumps(dict(color=[round(x) for x in ImageStat.Stat(rgb).mean],
        contrast=[round(c.stddev[0]) for c in cells],light=[round(c.mean[0]) for c in cells]))
def update(root,home):
    import preview_files
    db=home/'library-directions.sqlite3'
    if not db.exists():return
    from contextlib import closing
    with closing(sqlite3.connect(db,timeout=30)) as c,c:
        c.execute('CREATE TABLE IF NOT EXISTS observations(id TEXT PRIMARY KEY, stamp TEXT, source TEXT, measures TEXT)')
        c.execute("DELETE FROM observations WHERE source='library' AND id NOT IN (SELECT id FROM materials)")
        old=dict(c.execute('SELECT id,stamp FROM observations'))
        pages=[(k,root/file,'library') for k,file in c.execute("select id,path from materials where path<>''") if not Path(file).is_absolute()]
        for m in (home/'jobs').glob('*/preview-index.json'):
            if m.is_symlink() or m.resolve()!=m:continue
            job=preview_files.reopen(home,m.parent.name)
            if not job:continue
            for name,key in job['reopened'].items():
                pages.append((key,m.parent/'output'/name,'preview'))
        seen=set()
        c.commit()
        for i,(k,p,source) in enumerate(pages):
            try:
                if not p.resolve().is_relative_to((root if source=='library' else home/'jobs').resolve()) or p.is_symlink():continue
                st=p.stat();stamp=f'{st.st_size}-{st.st_mtime_ns}'
                seen.add(k)
                if old.get(k)==stamp:continue
                value=fingerprint(p)
                c.execute('insert or replace into observations values (?,?,?,?)',(k,stamp,source,value))
                if i%40==0:c.commit();time.sleep(.05)
            except (OSError,ValueError,Image.DecompressionBombError):continue
        c.executemany("delete from observations where id=? and source='preview'",[(k,) for k in old.keys()-seen])
    # Private image previews only contribute measurements, never positive training labels.
    record=home/'page-patterns.json'
    if record.exists() and (not (home/'layout-weights.npz').exists() or record.stat().st_mtime>(home/'layout-weights.npz').stat().st_mtime):
        import layout_advisor
        layout_advisor.train(home)
def start(root,home):
    def watch():
        while True:
            try:
                update(root,home)
                import practice
                practice.prepare()
                message='完成本地统计'
            except Exception as e:message=type(e).__name__
            try:(home/'study-status.txt').write_text(datetime.datetime.now().isoformat()+' '+message,'utf8')
            except OSError:pass
            time.sleep(86400)
    threading.Thread(target=watch,daemon=True,name='page-study').start()
