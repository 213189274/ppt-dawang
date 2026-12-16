"""Refresh the gallery font after changing the catalog or the featured works.

Build only: install fonttools[woff] and supply the original variable Noto Serif SC
TTF. Example: python scripts/build_title_font.py /path/to/serifsc.ttf
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

DOCS = Path(__file__).resolve().parents[1] / 'docs'


def repertoire():
    read = lambda name: (DOCS / name).read_text(encoding='utf8')
    catalog, _ = json.JSONDecoder().raw_decode(
        read('collection.js').split('const publicExamples=', 1)[1].lstrip()
    )
    titles = [entry['title'] for entry in catalog]
    titles.extend(re.findall(r'<h2>([^<]+)</h2>', read('index.html')))
    # Include the story's custom page titles and punctuation.
    text = ''.join(titles) + read('gallery.js')
    return {ord(c) for c in text if c.isprintable()}


def build(source):
    chars = repertoire()
    font = TTFont(source, recalcTimestamp=False)
    if 'Noto Serif SC' not in font['name'].getDebugName(1):
        raise ValueError('Expected Noto Serif SC')
    missing = chars.difference(font.getBestCmap())
    if missing:
        raise ValueError('Unsupported characters: ' + ''.join(map(chr, sorted(missing))))
    tool = subset.Subsetter()
    tool.populate(unicodes=chars)
    tool.subset(font)
    font.flavor = 'woff2'
    target = DOCS / 'vendor/title.woff2'
    temp = target.with_suffix('.tmp')
    font.save(temp)
    with TTFont(temp) as result:
        weights = next(a for a in result['fvar'].axes if a.axisTag == 'wght')
        if chars.difference(result.getBestCmap()) or weights.minValue > 600 or weights.maxValue < 800:
            raise ValueError('Incomplete font or missing title weights')
    temp.replace(target)
    token = hashlib.sha256(target.read_bytes()).hexdigest()[:12]
    for name in ('show.css', 'index.html'):
        path = DOCS / name
        text = re.sub(r'vendor/title\.woff2(?:\?v=[\w.-]+)?',
                      'vendor/title.woff2?v=' + token, path.read_text(encoding='utf8'))
        if name == 'index.html':
            version = hashlib.sha256((DOCS / 'show.css').read_bytes()).hexdigest()[:12]
            text = re.sub(r'show\.css\?v=[\w.-]+', 'show.css?v=' + version, text)
        path.write_bytes(text.encode('utf8'))
    print(len(chars), 'characters,', target.stat().st_size, 'bytes,', token)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('font', type=Path)
    build(parser.parse_args().font)
