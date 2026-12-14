"""Create on-demand contact sheets; retain exact-image prior learning, not inferred reviews."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw
from import_local_materials import DEFAULT_LIBRARY, SKILL, sha, save_json, tsv


def known_pages():
    base = SKILL/'cases/2026-12-13-wechat-ppt'
    result = {}
    for table in [base/'page-type-index.tsv',base/'同作者网站案例/page-index.tsv']:
        if not table.exists(): continue
        with table.open(encoding='utf-8-sig',newline='') as stream:
            for row in csv.DictReader(stream,dialect='excel-tab'):
                if not row.get('页图'): continue
                path = base/row['页图']
                if not path.is_file(): continue
                result[sha(path)] = {'content':row['页面内容'],'layout':row['布局与证据'],
                                      'prior_index':str(table),'prior_image':str(path)}
    return result


def index_learning(library):
    known = known_pages()
    output, inherited, reviewed_articles = [], 0, 0
    for path in sorted((library/'条目').glob('*/manifest.json')):
        m = json.loads(path.read_text('utf-8'))
        review_path = path.parent/'review.json'
        manual = json.loads(review_path.read_text('utf-8')) if review_path.exists() else None
        valid_manual = manual and len(manual.get('rows',[]))==len(m['images']) and manual.get('image_hashes') == [i['sha256'] for i in m['images']]
        complete = True
        for i,item in enumerate(m['images']):
            if valid_manual:
                heading, layout = manual['rows'][i]
                note = {'content':heading,'layout':layout,'prior_index':'','prior_image':''}
                state = '本轮实际逐页学习'
            elif item['sha256'] in known:
                note = known[item['sha256']]
                state = '沿用已逐页看过的同字节原图记录'
                inherited += 1
            else:
                complete = False
                continue
            output.append({'案例ID':m['id'],'公众号':m['account'],'图内主题':manual.get('actual_theme',m['title']) if valid_manual else m['title'],
                           '页序':item['number'],'页型':manual.get('material_type','内容页') if valid_manual else '既有已阅页',
                           '页面内容':note['content'],'布局与证据':note['layout'],'页图':item['file'],
                           '网站来源':m['source_url'],'覆盖状态':state,'继承出处':note['prior_index']})
        if complete and m['images']:
            reviewed_articles += 1
        m['review_status'] = '已逐页学习' if complete and m['images'] else '部分原图已有学习记录' if any(r['案例ID']==m['id'] for r in output) else '正文已建索引，图像待复核'
        save_json(path,m)
    tsv(library/'page-index.tsv',output,['案例ID','公众号','图内主题','页序','页型','页面内容','布局与证据','页图','网站来源','覆盖状态','继承出处'])
    print(json.dumps({'learned_image_rows':len(output),'exact_hash_inherited_rows':inherited,'fully_reviewed_articles':reviewed_articles},ensure_ascii=False))


def sheets(library, identifier, out):
    import re
    if not re.fullmatch(r'local-[a-f0-9]{16}',identifier):raise ValueError('Invalid case ID')
    path = library/'条目'/identifier/'manifest.json'
    m = json.loads(path.read_text('utf-8'))
    folder = out/identifier
    folder.mkdir(parents=True,exist_ok=True)
    for start in range(0,len(m['images']),6):
        batch = m['images'][start:start+6]
        canvas = Image.new('RGB',(1800,3*650),'white')
        draw = ImageDraw.Draw(canvas)
        for j,item in enumerate(batch):
            with Image.open(library/item['file']) as im:
                display = im.convert('RGB')
                display.thumbnail((880,610))
                frames = getattr(im,'n_frames',1)
            x,y = (j%2)*900,(j//2)*650
            draw.text((x+8,y+6),f"Image {item['number']:02d} | {item['width']}x{item['height']} | frames {frames}",fill='black')
            canvas.paste(display,(x+(900-display.width)//2,y+32))
        canvas.save(folder/f'review-{start//6+1:02d}.jpg',quality=90)
    print(json.dumps({'id':identifier,'title':m['title'],'account':m['account'],'images':len(m['images']),'sheets':(len(m['images'])+5)//6,'manifest':str(path)},ensure_ascii=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--library',type=Path,default=DEFAULT_LIBRARY)
    parser.add_argument('--index-learning',action='store_true')
    parser.add_argument('--case')
    parser.add_argument('--out',type=Path,default=Path(__file__).resolve().parent/'local-review-sheets')
    args = parser.parse_args()
    if args.index_learning: index_learning(args.library)
    if args.case: sheets(args.library,args.case,args.out)
