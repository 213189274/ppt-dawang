"""Shared scope for new slide designs in the desktop and API workbenches."""
import hashlib
import re

DESIGN_TASKS = frozenset(('studio', 'full', 'image', 'iterate', 'tech', 'refine',
                          'restyle', 'part', 'contest'))
# Match explicit scope limits, not arbitrary mentions of text or slide numbers.
_LOCKED_EDIT = re.compile(
    r'(?<![不非])(?:只|仅)(?:需要|要|需|是)?(?:修改|改动|更正|纠正|替换|改|换)'
    r'(?:一下|这[一张个处]|第\s*\d+\s*页的?)?'
    r'(?:错别字|错字|文字|字|数字|数据|文案|标题|日期|照片|图片|图中[的]?字)'
    r'|(?<![不非])(?:只|仅)(?:做)?分层还原'
    r'|(?<![不非])(?:只|仅)(?:看|要|出|做|生成)(?:一个|一版|一份)草稿'
    r'|(?<![不非])(?:只|仅)(?:生成|出图|设计|做|允许出图)(?:一|1)(?:次|轮)'
)


def needs_redesign(task, request):
    """Respect a literal edit or a user limit of one draft."""
    if not isinstance(task, str) or task not in DESIGN_TASKS:
        return False
    text = re.sub(r'\s+', '', str(request or ''))
    return not _LOCKED_EDIT.search(text)


def pixel_id(im):
    # Ignore PNG metadata, compression level and lossless color mode changes.
    with im.convert('RGBA') as rgba:
        return im.size, hashlib.sha256(rgba.tobytes()).digest()


def page_count(request):
    """Accept an explicit output total. A reference to slide 8 is not eight slides."""
    counts = re.findall(
        r'(?:做|设计|生成|制作|重画|改成|调整为|压缩为|扩为)\s*(?:一套|一份)?\s*'
        r'([1-9]\d{0,2})\s*页(?!的原稿|原稿|中的)', str(request or ''))
    return int(counts[0]) if len(counts) == 1 else None
