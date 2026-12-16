"""Incrementally preserve user-downloaded materials and classify their actual carriers.

Reads local files only. Never fetches remote image/attachment links or runs article code.
"""
import argparse
import csv
import hashlib
import json
import re
import shutil
import time
from collections import Counter
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

from PIL import Image

SKILL = Path(__file__).resolve().parents[1]
DEFAULT_LIBRARY = SKILL/'cases/local-material-library'
VOID = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(2**20), b''):
            h.update(chunk)
    return h.hexdigest()


def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    pending = path.with_suffix(path.suffix+'.pending')
    pending.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')
    pending.replace(path)


def tsv(path, rows, fields):
    with path.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, dialect='excel-tab', extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)


class Article(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.meta = {}
        self.images = []
        self.text = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'meta':
            self.meta[a.get('property', a.get('name', ''))] = a.get('content','')
        if tag == 'img' and a.get('alt') != '作者头像':
            self.images.append(a.get('data-src') or a.get('src', ''))
        if tag == 'a' and a.get('href'):
            self.links.append(a['href'])
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in self.stack:
            position = len(self.stack)-1-self.stack[::-1].index(tag)
            self.stack = self.stack[:position]

    def handle_data(self, text):
        if not {'script','style','head'}.intersection(self.stack) and text.strip():
            self.text.append(text.strip())


from material_types import classify

def archive(source, library):
    if not source.is_dir(): raise FileNotFoundError(source)
    library.mkdir(parents=True, exist_ok=True)
    excluded=library/'excluded-sha256.json'
    blocked=set(json.loads(excluded.read_text('utf8'))) if excluded.exists() else set()
    state_file = library/'file-manifest.json'
    state = json.loads(state_file.read_text('utf-8')) if state_file.exists() else {}
    snapshot = sorted(p for p in source.rglob('*') if p.is_file() and p.parent != source)
    changed, deferred, copied = [], [], 0
    by_hash = {m['sha256']: library/m['archive'] for m in state.values() if (library/m['archive']).exists()}
    for i,p in enumerate(snapshot,1):
        rel = p.relative_to(source).as_posix()
        try:
            before = p.stat()
            prior = state.get(rel)
            if before.st_size == 0 or time.time()-before.st_mtime < 4:
                deferred.append(rel)
                continue
            if prior and (library/prior['archive']).is_file() and prior['bytes'] == before.st_size and prior['mtime_ns'] == before.st_mtime_ns:
                continue
            digest = sha(p)
            if digest in blocked:continue
            after = p.stat()
            if (before.st_size,before.st_mtime_ns) != (after.st_size,after.st_mtime_ns):
                deferred.append(rel)
                continue
            dest = library/'原始资料'/rel
            if len(str(dest.absolute()))>240 and not dest.exists():
                dest=library/'短路径副本'/(digest[:24]+p.suffix)
            if dest.exists() and sha(dest) != digest:
                dest = library/'历史版本'/digest[:16]/p.name
                if len(str(dest.absolute()))>235:dest=library/'历史版本'/(digest[:24]+p.suffix)
                if dest.exists() and sha(dest)!=digest:raise OSError('版本路径冲突，请核查原件')
            if not dest.exists():
                dest.parent.mkdir(parents=True, exist_ok=True)
                if shutil.disk_usage(library).free < before.st_size + 6*1024**3:
                    deferred.append({'file':rel,'reason':'磁盘余量不足'})
                    continue
                pending = library/('.'+digest[:16]+'.tmp')
                if pending.exists(): pending = library/('.'+str(time.time_ns())+'.tmp')
                duplicate = by_hash.get(digest)
                if duplicate and duplicate.is_file():
                    try:
                        pending.hardlink_to(duplicate)
                    except OSError:
                        shutil.copy2(duplicate, pending)
                else:
                    shutil.copy2(p,pending)
                if sha(pending) != digest:
                    deferred.append(rel)
                    continue
                pending.rename(dest)
                copied += 1
            final = p.stat()
            if (before.st_size,before.st_mtime_ns) != (final.st_size,final.st_mtime_ns):
                deferred.append(rel)
                continue
            if prior and prior['sha256'] != digest:
                changed.append({'source':rel,'previous':prior,'next_sha256':digest})
            state[rel] = {'archive':dest.relative_to(library).as_posix(), 'sha256':digest,
                          'bytes':before.st_size,'mtime_ns':before.st_mtime_ns}
            by_hash[digest] = dest
        except (OSError,PermissionError) as e:
            deferred.append({'file':rel,'reason':str(e)})
        if i % 500 == 0:
            save_json(state_file,state)
            print(json.dumps({'phase':'archive','examined':i,'snapshot_files':len(snapshot),'saved':len(state),'new_copies':copied}),flush=True)
    save_json(state_file,state)
    stamp = datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    save_json(library/'同步记录'/f'{stamp}.json', {'snapshot_files':len(snapshot),'saved':len(state),
              'new_copies':copied,'deferred_active_files':deferred,'versions':changed})
    return state


def catalogue(source, library, state):
    records, counts = [], Counter()
    manifests = library/'条目'
    manifests.mkdir(exist_ok=True)
    article_keys = [key for key in state if key.lower().endswith('.html') and len(Path(key).parts)==2]
    groups_by_folder={}
    for k in state:groups_by_folder.setdefault(k.rsplit('/',1)[0],[]).append(k)
    for key in sorted(article_keys):
        meta = state[key]
        p = library/meta['archive']
        parser = Article()
        try: parser.feed(p.read_text('utf-8-sig',errors='replace'))
        except Exception: pass
        account, filename = Path(key).parts
        stem = Path(filename).stem
        title = parser.meta.get('og:title') or re.sub(r'^\[[^]]+\]','',stem)
        url = parser.meta.get('og:url','')
        # Only publish canonical article identifiers; never expose session query parameters.
        if url:
            from urllib.parse import parse_qsl, urlencode
            v = urlsplit(url)
            pairs = [(k,v) for k,v in parse_qsl(v.query) if k in {'__biz','mid','idx','sn'}]
            url = 'https://mp.weixin.qq.com/s?'+urlencode(pairs) if v.hostname=='mp.weixin.qq.com' and pairs else ''
        identifier = 'local-'+hashlib.sha256((account+'\0'+stem).encode()).hexdigest()[:16]
        picture_prefix = f'{account}/图片/{stem}/'
        picture_keys = groups_by_folder.get(picture_prefix.rstrip('/'),[])
        candidates = {Path(k).stem:k for k in picture_keys}
        ordered, used = [], set()
        for url_image in parser.images:
            variants = [url_image,url_image.split('?')[0],url_image.replace('https://','http://')]
            found = next((candidates[hashlib.md5(v.encode()).hexdigest()] for v in variants if hashlib.md5(v.encode()).hexdigest() in candidates),None)
            if found and found not in used:
                ordered.append((found,'原文HTML图序'))
                used.add(found)
        ordered += [(k,'附加图片，图序待核对') for k in sorted(picture_keys) if k not in used]
        images, landscape = [], 0
        for number,(k,order) in enumerate(ordered,1):
            item = state[k]
            try:
                with Image.open(library/item['archive']) as im:
                    w,h = im.size
                    fmt = im.format
                slide_like = w >= 600 and 1.2 <= w/max(h,1) <= 2.05
                landscape += slide_like
                images.append({'number':number,'file':item['archive'],'source_relative':k,
                               'sha256':item['sha256'],'width':w,'height':h,'format':fmt,
                               'order':order,'slide_candidate':slide_like})
            except (OSError,ValueError): pass
        body = '\n'.join(parser.text)
        families, scenes = classify(title,body,landscape,account)
        exports = {Path(k).suffix.lower():state[k]['archive'] for k in groups_by_folder.get(account,[])
                   if Path(k).stem==stem}
        review_path = manifests/identifier/'review.json'
        review = json.loads(review_path.read_text('utf-8')) if review_path.exists() else None
        status = '已逐页学习' if review and review.get('image_hashes')==[item['sha256'] for item in images] and len(review.get('rows',[]))==len(images) else '已保存，待逐页学习'
        article = {'id':identifier,'account':account,'title':title,'source_url':url,
                   'html_img_tags':len(parser.images),'source_relative':key,'html_sha256':meta['sha256'], 'carriers':exports,
                   'material_types':families,'scenarios':scenes,'classification':'根据标题和正文预分类，逐页学习后复核',
                   'images':images,'image_count':len(images),'slide_candidates':landscape,
                   'review_status':status,'source_folder':str(source/account)}
        folder = manifests/identifier
        save_json(folder/'manifest.json',article)
        (folder/'原文.txt').write_text(body,encoding='utf-8')
        lines = [f'# {title}',f'公众号：{account}',f'材料预分类：{" / ".join(families)}',
                 f'场景预分类：{" / ".join(scenes)}',f'状态：{status}',
                 '载体：本地公众号文章导出及图片；PDF导出不等同于已取得可编辑PPT或策划书附件。',
                 *[f'- [{ext}]({Path("../../",path).as_posix()})' for ext,path in exports.items()],
                 '## 原文图序及附加图片',
                 *[f'- {i["number"]}: [{Path(i["file"]).name}]({Path("../../",i["file"]).as_posix()})，{i["width"]}x{i["height"]}，{i["order"]}' for i in images]]
        if status=='已逐页学习':
            lines+=['## 逐图记录',review.get('notes','')]+[f'- 图{j} {a}。{b}' for j,(a,b) in enumerate(review['rows'],1)]
        (folder/'INDEX.md').write_text('\n\n'.join(lines)+'\n',encoding='utf-8')
        records.append({'案例ID':identifier,'公众号':account,'标题':title,'材料类型预分类':' / '.join(families),
                        '场景预分类':' / '.join(scenes),'实际载体':' / '.join(sorted(exports)),
                        '保存图片':len(images),'横版页候选':landscape,'学习状态':status,
                        '逐套清单':f'条目/{identifier}/INDEX.md','原文链接':url})
        counts[account] += 1
    tsv(library/'catalog.tsv',records,['案例ID','公众号','标题','材料类型预分类','场景预分类','实际载体','保存图片','横版页候选','学习状态','逐套清单','原文链接'])
    # Real native attachments receive a separate list rather than being inferred from an article title.
    attachments = [{'原始路径':k,'本地归档':v['archive'],'SHA256':v['sha256'],'字节':v['bytes'],'类型':Path(k).suffix.lower()}
                   for k,v in state.items() if Path(k).suffix.lower() in {'.pptx','.ppt','.docx','.doc','.xlsx','.xls','.zip','.rar','.7z'}]
    tsv(library/'native-attachments.tsv',attachments,['原始路径','本地归档','SHA256','字节','类型'])
    groups = sorted({label for row in records for label in row['材料类型预分类'].split(' / ')})
    text = '# 持续更新的本地公众号素材库\n\n'
    text += f'同步源：`{source}`。本次登记 {len(records)} 篇文章，归档 {len(state)} 个文件，实际原生附件 {len(attachments)} 个。\n\n'
    text += '[可检索目录](catalog.tsv) / [实际原生附件](native-attachments.tsv) / [文件哈希清单](file-manifest.json)。\n\n'
    text += '先按材料类型检索，再按PPT使用场景选用。预分类只是定位入口，学习状态以实际打开原图后的逐页笔记为准。源文件夹继续更新时重新运行增量同步；旧文件、修订版及既有审阅记录保留。\n\n'
    text += '## 公众号与条目\n\n'+'\n'.join(f'- {a}：{n} 篇。' for a,n in sorted(counts.items()))+'\n\n'
    for group in groups:
        matches = [row for row in records if group in row['材料类型预分类'].split(' / ')]
        text += f'## {group}\n\n'
        text += '\n'.join(f'- [{row["公众号"]} · {row["标题"]}]({row["逐套清单"]})：{row["保存图片"]} 张图；{row["学习状态"]}。' for row in matches)+'\n\n'
    (library/'INDEX.md').write_text(text,encoding='utf-8')
    print(json.dumps({'phase':'catalogue','articles':len(records),'accounts':dict(counts),'files':len(state),
                      'images':sum(row['保存图片'] for row in records),'native_attachments':len(attachments)},ensure_ascii=False),flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,required=True)
    parser.add_argument('--library',type=Path,default=DEFAULT_LIBRARY)
    parser.add_argument('--catalogue-only',action='store_true')
    args = parser.parse_args()
    if args.source.resolve().is_relative_to(args.library.resolve()) or args.library.resolve().is_relative_to(args.source.resolve()):
        parser.error('源目录与案例库必须彼此独立')
    state = json.loads((args.library/'file-manifest.json').read_text('utf-8')) if args.catalogue_only else archive(args.source,args.library)
    catalogue(args.source,args.library,state)
