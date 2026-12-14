#!/usr/bin/env python3
"""Read actual embedded image pixels and their PPTX display geometry, read-only.

Python 3.11+ with the project's Pillow requirements. No rendering, OCR,
image generation or network access.
Exit codes: 0 sampling metrics passed; 2 report written, review required;
1 input, execution or report-writing failure. A pass never certifies visual quality.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import io
import json
import math
from pathlib import Path
import posixpath
import re
import sys
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import unquote
import warnings
from xml.etree import ElementTree as ET
import zipfile

try:
    from PIL import Image
except ImportError as exc:
    raise ImportError('图片检测需要 Pillow；请运行 python -m pip install Pillow。') from exc

NS = {
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
    'rel': 'http://schemas.openxmlformats.org/package/2006/relationships',
    'ct': 'http://schemas.openxmlformats.org/package/2006/content-types',
}
EMU_PER_INCH = 914400
MAX_MEMBERS = 100000
MAX_XML_BYTES = 20000000
MAX_XML_TOTAL = 200000000
MAX_IMAGE_BYTES = 256000000
MAX_IMAGE_PIXELS = 100000000
MAX_PACKAGE_UNCOMPRESSED = 4000000000
ROLES = {'photo', 'text', 'logo', 'certificate', 'artwork', 'protected', 'unknown'}
VECTOR_EXTENSIONS = {'.svg', '.emf', '.wmf', '.eps'}
RASTER_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.jpe', '.gif', '.bmp', '.tif', '.tiff', '.webp', '.avif', '.heic', '.heif', '.ico', '.dib', '.wdp', '.jxr'}
IDENTITY = (1.0, 0.0, 0.0, 1.0)


class ImageAuditError(ValueError):
    """Input cannot be inspected reliably."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def _xml(zf: zipfile.ZipFile, part: str) -> ET.Element:
    info = zf.getinfo(part)
    if info.file_size > MAX_XML_BYTES:
        raise ImageAuditError(f'XML 超过读取上限：{part}')
    data = zf.read(part)
    # Also reject UTF-16/32 declarations, rather than just ASCII DTDs.
    normalized = data.replace(b'\0', b'').upper()
    if b'<!DOCTYPE' in normalized or b'<!ENTITY' in normalized:
        raise ImageAuditError(f'不接受 DTD 或实体声明：{part}')
    try:
        return ET.fromstring(data)
    except ET.ParseError as exc:
        raise ImageAuditError(f'XML 无法解析：{part}: {exc}') from exc


def _rels_name(part: str) -> str:
    return posixpath.join(posixpath.dirname(part), '_rels', posixpath.basename(part) + '.rels')


def _source_name(rels: str) -> str:
    if rels == '_rels/.rels':
        return ''
    directory, filename = posixpath.split(rels)
    if posixpath.basename(directory) != '_rels':
        raise ImageAuditError(f'关系文件路径不规范：{rels}')
    return posixpath.join(posixpath.dirname(directory), filename[:-5])


def _target(source: str, target: str) -> str:
    decoded = unquote(target.split('#', 1)[0])
    if '\\' in decoded or '\0' in decoded:
        raise ImageAuditError(f'关系目标路径不规范：{source}')
    resolved = posixpath.normpath(decoded.lstrip('/') if decoded.startswith('/')
                                 else posixpath.join(posixpath.dirname(source), decoded))
    if resolved == '..' or resolved.startswith('../'):
        raise ImageAuditError(f'关系目标超出文件包：{source}')
    return resolved


def load_policy(policy: Optional[Any]) -> Dict[str, Any]:
    """Validate the small, explicit role manifest; unknown roles never fall through."""
    if policy is None:
        return {'schema_version': 1, 'media': {}, 'shapes': {}}
    if isinstance(policy, (str, Path)):
        with Path(policy).open('r', encoding='utf-8-sig') as stream:
            policy = json.load(stream)
    if not isinstance(policy, dict):
        raise ImageAuditError('保护策略必须是 JSON 对象。')
    allowed = {'schema_version', 'media', 'shapes', 'input_sha256', 'description', 'notes'}
    unknown = set(policy) - allowed
    if unknown:
        raise ImageAuditError(f'保护策略存在未知字段：{sorted(unknown)}')
    if policy.get('schema_version', 1) != 1:
        raise ImageAuditError('不支持该保护策略版本。')
    result = dict(policy)
    result.setdefault('schema_version', 1)
    for field in ('media', 'shapes'):
        mapping = policy.get(field, {})
        if not isinstance(mapping, dict):
            raise ImageAuditError(f'策略 {field} 必须是对象。')
        for key, role in mapping.items():
            if not isinstance(key, str) or not key or not isinstance(role, str) or role not in ROLES:
                raise ImageAuditError(f'无效策略：{field}.{key}={role!r}')
        result[field] = dict(mapping)
    if result.get('input_sha256') and not re.fullmatch('[0-9a-fA-F]{64}', str(result['input_sha256'])):
        raise ImageAuditError('input_sha256 必须是完整的 64 位 SHA-256。')
    return result


def _mul(a: Tuple[float, ...], b: Tuple[float, ...]) -> Tuple[float, ...]:
    return (a[0]*b[0] + a[1]*b[2], a[0]*b[1] + a[1]*b[3],
            a[2]*b[0] + a[3]*b[2], a[2]*b[1] + a[3]*b[3])


def _rot_flip(xfrm: ET.Element) -> Tuple[float, ...]:
    angle = float(xfrm.get('rot', '0')) / 60000.0 * math.pi / 180.0
    if not math.isfinite(angle):
        raise ValueError('nonfinite rotation')
    co, si = math.cos(angle), math.sin(angle)
    fx = -1.0 if xfrm.get('flipH', '').lower() in ('1', 'true') else 1.0
    fy = -1.0 if xfrm.get('flipV', '').lower() in ('1', 'true') else 1.0
    return (co*fx, -si*fy, si*fx, co*fy)


def _max_singular(a: Tuple[float, ...]) -> float:
    # Largest singular value of a 2x2 pixel-to-inch/viewport transform.
    scale = max(abs(value) for value in a)
    if scale == 0:
        return 0.0
    if not math.isfinite(scale):
        return math.inf
    normalized = tuple(value/scale for value in a)
    x = normalized[0]**2 + normalized[2]**2
    y = normalized[1]**2 + normalized[3]**2
    cross = normalized[0]*normalized[1] + normalized[2]*normalized[3]
    return scale*math.sqrt(max(0.0, (x+y + math.hypot(x-y, 2*cross))/2))


def _percent(value: Optional[str]) -> float:
    if value is None:
        return 0.0
    number = float(value[:-1])/100 if value.endswith('%') else float(value)/100000
    if not math.isfinite(number):
        raise ValueError('nonfinite percentage')
    return number


def _rect(node: Optional[ET.Element]) -> Dict[str, float]:
    return {key: _percent(node.get(key) if node is not None else None) for key in ('l', 't', 'r', 'b')}


def _valid_rect(rect: Dict[str, float]) -> bool:
    return (all(0 <= v < 1 for v in rect.values()) and
            rect['l'] + rect['r'] < 1 and rect['t'] + rect['b'] < 1)


def _own_label(shape: ET.Element) -> Tuple[str, str, str]:
    for child in shape:
        for label in child:
            if label.tag == f'{{{NS["p"]}}}cNvPr':
                return label.get('id', ''), label.get('name', ''), ' '.join((label.get('title', ''), label.get('descr', '')))
    return '', '', ''


def _placeholder(shape: ET.Element) -> Optional[ET.Element]:
    for child in shape:
        if child.tag.endswith(('nvSpPr', 'nvPicPr', 'nvGraphicFramePr')):
            return child.find('p:nvPr/p:ph', NS)
    return None


def _find_xfrm(shape: ET.Element) -> Optional[ET.Element]:
    xfrm = shape.find('p:spPr/a:xfrm', NS)
    return shape.find('p:xfrm', NS) if xfrm is None else xfrm


def _role_from_words(words: str) -> Optional[str]:
    lower = words.lower()
    checks = (
        ('certificate', ('证书', '奖状', '证明', 'certificate', 'diploma', 'award')),
        ('logo', ('校徽', '徽章', '标志', 'logo', 'emblem', 'seal')),
        ('artwork', ('艺术字', '书法', 'wordart', 'calligraphy', 'artwork')),
        ('text', ('文字', '文本', '标题', '正文', '截图', '扫描件', '报表', '图表', 'text', 'screenshot', 'screen shot', 'chart', 'diagram', 'table', 'document')),
    )
    for role, needles in checks:
        if any(needle in lower for needle in needles):
            return role
    if any(needle in lower for needle in ('照片', '合影', '摄影', '实景', 'photo', 'photograph')):
        return 'photo'
    return None


def _media_metadata(zf: zipfile.ZipFile, part: str, content_type: str) -> Dict[str, Any]:
    item: Dict[str, Any] = {'part': part, 'width_px': None, 'height_px': None,
                            'format': None, 'sha256': None, 'bytes': None,
                            'has_alpha': False, 'status': 'unsupported',
                            'content_type': content_type, 'issues': [], 'mode': None,
                            'n_frames': None, 'exif_orientation': None}
    try:
        info = zf.getinfo(part)
    except KeyError:
        item.update(status='error', issues=['missing_media'])
        return item
    item['bytes'] = info.file_size
    if info.file_size > MAX_IMAGE_BYTES:
        item['issues'].append('image_byte_limit')
        return item
    try:
        data = zf.read(part)
        item['sha256'] = hashlib.sha256(data).hexdigest()
        suffix = Path(part).suffix.lower()
        if suffix in VECTOR_EXTENSIONS or content_type in ('image/svg+xml', 'image/x-emf', 'image/x-wmf'):
            item['format'] = suffix[1:].upper() or content_type
            if suffix == '.svg' or content_type == 'image/svg+xml':
                raw = data.replace(b'\0', b'').upper()
                if b'<!DOCTYPE' in raw or b'<!ENTITY' in raw:
                    raise ValueError('vector XML declares DTD/entities')
                root = ET.fromstring(data)
                if root.tag.rsplit('}', 1)[-1] != 'svg':
                    raise ValueError('SVG root missing')
            item['status'] = 'vector'
            item['issues'].append('vector_pixels_not_applicable')
            return item
        with warnings.catch_warnings():
            warnings.simplefilter('error', Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(data)) as im:
                width, height = im.size
                item.update(width_px=width, height_px=height, format=im.format,
                            mode=im.mode, n_frames=getattr(im, 'n_frames', 1),
                            has_alpha=('A' in im.getbands() or 'transparency' in im.info))
                if width <= 0 or height <= 0 or width*height > MAX_IMAGE_PIXELS:
                    item['issues'].append('image_pixel_limit')
                    return item
                item['exif_orientation'] = im.getexif().get(274, 1)
                item['has_icc_profile'] = bool(im.info.get('icc_profile'))
            with Image.open(io.BytesIO(data)) as checked:
                checked.verify()
            # verify() alone is insufficient for every codec; force actual decode.
            with Image.open(io.BytesIO(data)) as im:
                im.load()
        item['status'] = 'raster'
        if item['n_frames'] and item['n_frames'] > 1:
            item['issues'].append('multiple_frames_not_fully_inspected')
        if item['exif_orientation'] not in (None, 1):
            item['issues'].append('exif_orientation_requires_visual_review')
    except (OSError, ValueError, SyntaxError, ET.ParseError, Image.DecompressionBombError,
            Image.DecompressionBombWarning, EOFError) as exc:
        item['status'] = 'error'
        item['issues'].append('image_decode_error')
        item['error'] = str(exc)[:400]
    return item


def inspect_images(path: Path, target_dpi: float = 150.0, protected_dpi: float = 220.0,
                   screen_px: Tuple[int, int] = (1920, 1080),
                   policy: Optional[Any] = None) -> Dict[str, Any]:
    """Inspect each raster placement using cropped pixels and OOXML geometry.

    ``media`` aggregates every use: one protected/unknown occurrence protects
    the entire shared media part. ``shapes`` short policy keys (page:id) apply
    only to slide-owned objects. For inherited objects use media keys or the
    unambiguous long key page:source_part:id.
    """
    path = Path(path).resolve(strict=True)
    if not path.is_file():
        raise ImageAuditError('输入不是普通文件。')
    for number, name in ((target_dpi, 'target_dpi'), (protected_dpi, 'protected_dpi')):
        if not isinstance(number, (float, int)) or not math.isfinite(number) or not 1 <= number <= 1000000:
            raise ImageAuditError(f'{name} 必须是 1 至 1,000,000 范围内的有限数。')
    if len(screen_px) != 2 or any(not isinstance(v, int) or isinstance(v, bool) or not 1 <= v <= 1000000 for v in screen_px):
        raise ImageAuditError('screen_px 必须包含两个 1 至 1,000,000 范围内的整数。')
    policy = load_policy(policy)
    before = sha256_file(path)
    if policy.get('input_sha256') and policy['input_sha256'].lower() != before:
        raise ImageAuditError('保护策略 input_sha256 与当前 PPTX 不匹配。')
    report: Dict[str, Any] = {
        'schema_version': 1, 'checked_at_utc': datetime.now(timezone.utc).isoformat(),
        'input_path': str(path), 'sha256': before, 'size_bytes': path.stat().st_size,
        'target_dpi': float(target_dpi), 'protected_dpi': float(protected_dpi),
        'screen_px': list(screen_px), 'screen_model': 'fit_preserve_aspect_ratio',
        'media': {}, 'occurrences': [], 'slides': [], 'errors': [], 'warnings': [],
        'unresolved_usage_count': 0,
        'visual_status': 'not_checked', 'ocr_status': 'not_performed',
        'limitations': [
            '读取实际像素和 OOXML 放置尺寸，不进行 OCR、图像内容识别或自动锐化。',
            '有效 PPI 是采样指标；失焦、压缩伪影、原图上采样、人脸真实感和小字可读性必须目视确认。',
            'DPI/PPI 阈值为本工具可配置的工作阈值，不是赛事或打印行业的统一合格标准。',
            '屏幕放大按画面等比适配给定像素视口计算，不能模拟实际投影设备和观看距离。',
            '未知用途、透明图、向量图、无法解析的显示几何和未映射用途默认保护。',
            '版式/母版对象按继承候选列出；占位符、遮挡、动画、主题填充及实际可见性仍需渲染确认。',
            '外部链接不会被下载，向量图不套用位图 DPI 结论，SVG 回退位图单列并联合保护。',
        ],
    }
    media = report['media']
    occurrences = report['occurrences']
    used_shape_policies = set()
    seen_references = set()
    processed_blip_nodes = set()
    with zipfile.ZipFile(path) as zf:
        infos = zf.infolist()
        if len(infos) > MAX_MEMBERS:
            raise ImageAuditError('ZIP 项数超过读取上限。')
        names = [info.filename for info in infos]
        if len(set(names)) != len(names):
            raise ImageAuditError('ZIP 有重复项目名称，无法可靠分析。')
        for info in infos:
            name = info.filename
            if name.startswith('/') or '..' in name.split('/') or '\\' in name or '\0' in name:
                raise ImageAuditError(f'ZIP 项路径不规范：{name}')
            if info.flag_bits & 1:
                raise ImageAuditError('不支持加密的 ZIP 项。')
        if sum(i.file_size for i in infos) > MAX_PACKAGE_UNCOMPRESSED:
            raise ImageAuditError('文件包解压大小超过读取上限。')
        if sum(i.file_size for i in infos if i.filename.endswith(('.xml', '.rels'))) > MAX_XML_TOTAL:
            raise ImageAuditError('XML 总量超过读取上限。')
        name_set = set(names)
        for required in ('[Content_Types].xml', 'ppt/presentation.xml', 'ppt/_rels/presentation.xml.rels'):
            if required not in name_set:
                raise ImageAuditError(f'缺少必要项目：{required}')
        xml_cache: Dict[str, ET.Element] = {}

        def xml(part: str) -> ET.Element:
            if part not in xml_cache:
                xml_cache[part] = _xml(zf, part)
            return xml_cache[part]

        defaults, overrides = {}, {}
        for node in xml('[Content_Types].xml'):
            if node.tag.endswith('Default'):
                defaults[node.get('Extension', '').lower()] = node.get('ContentType', '')
            elif node.tag.endswith('Override'):
                overrides[node.get('PartName', '').lstrip('/')] = node.get('ContentType', '')

        def content_type(part: str) -> str:
            return overrides.get(part, defaults.get(Path(part).suffix.lstrip('.').lower(), ''))

        relationships: Dict[str, Dict[str, Dict[str, str]]] = {}
        media_references = defaultdict(list)
        for part in names:
            if not part.endswith('.rels'):
                continue
            source = _source_name(part)
            mapping = {}
            for node in xml(part):
                rid, target = node.get('Id', ''), node.get('Target', '')
                if not rid or not target or rid in mapping:
                    raise ImageAuditError(f'无效或重复关系：{part}')
                relation = {'type': node.get('Type', ''), 'target': target,
                            'mode': node.get('TargetMode', 'Internal')}
                if relation['mode'].lower() != 'external':
                    relation['part'] = _target(source, target)
                    if relation['type'].endswith('/image'):
                        media_references[relation['part']].append({'source_part': source, 'relationship_id': rid})
                mapping[rid] = relation
            relationships[source] = mapping
        candidates = set(media_references)
        candidates.update(name for name in names if content_type(name).startswith('image/'))
        candidates.update(name for name in names if name.startswith('ppt/media/') and
                          Path(name).suffix.lower() in VECTOR_EXTENSIONS | RASTER_EXTENSIONS)
        for part in sorted(candidates):
            media[part] = _media_metadata(zf, part, content_type(part))
            media[part]['referenced_by'] = media_references.get(part, [])
        presentation = xml('ppt/presentation.xml')
        size = presentation.find('p:sldSz', NS)
        if size is None:
            raise ImageAuditError('缺少幻灯片尺寸。')
        try:
            width, height = int(size.get('cx', '0')), int(size.get('cy', '0'))
        except ValueError as exc:
            raise ImageAuditError('幻灯片尺寸无效。') from exc
        if width <= 0 or height <= 0 or max(width, height) > 2**63-1:
            raise ImageAuditError('幻灯片尺寸必须为正。')
        report['slide_size_emu'] = {'width': width, 'height': height}
        report['slide_size_in'] = {'width': width/EMU_PER_INCH, 'height': height/EMU_PER_INCH}
        px_per_emu = min(screen_px[0]/width, screen_px[1]/height)

        def ensure_media(part: str) -> Dict[str, Any]:
            if part not in media:
                media[part] = _media_metadata(zf, part, content_type(part))
                media[part]['referenced_by'] = media_references.get(part, [])
            return media[part]

        def inherited_xfrm(shape: ET.Element, ancestor_parts: List[str]) -> Tuple[Optional[ET.Element], Optional[str]]:
            own = _find_xfrm(shape)
            if own is not None:
                return own, None
            ph = _placeholder(shape)
            if ph is None:
                return None, None
            # Slide -> layout inheritance matches idx, not a guessed type.
            # Layout -> master requires type-specific mapping; unsupported
            # chains remain unknown rather than selecting a plausible box.
            if not ancestor_parts or '/slideLayouts/' not in ancestor_parts[0]:
                return None, None
            ancestor = ancestor_parts[0]
            idx = ph.get('idx', '0')
            tree = xml(ancestor).find('p:cSld/p:spTree', NS)
            if tree is not None:
                matches = []
                for candidate in tree:
                    candidate_ph = _placeholder(candidate)
                    candidate_xfrm = _find_xfrm(candidate)
                    if candidate_ph is not None and candidate_ph.get('idx', '0') == idx and candidate_xfrm is not None:
                        matches.append(candidate_xfrm)
                if len(matches) == 1:
                    return matches[0], ancestor
            return None, None

        def process_fill(fill: ET.Element, shape: Optional[ET.Element], source_part: str,
                         page: int, kind: str, matrix: Optional[Tuple[float, ...]],
                         ancestor_parts: List[str], inherited: bool = False,
                         forced_geometry: Optional[Tuple[float, float]] = None,
                         extra_issues: Optional[List[str]] = None) -> None:
            shape_id, shape_name, alt = _own_label(shape) if shape is not None else ('background', '页面背景', '')
            initial_issues = list(extra_issues or [])
            geometry_source = source_part
            local_matrix = matrix
            display_width = display_height = None
            cx = cy = None
            try:
                crop = _rect(fill.find('a:srcRect', NS))
                fill_rect = _rect(fill.find('a:stretch/a:fillRect', NS))
            except (ValueError, TypeError):
                crop = fill_rect = {'l': 0.0, 't': 0.0, 'r': 0.0, 'b': 0.0}
                initial_issues.append('invalid_percentage')
                local_matrix = None
            if not _valid_rect(crop):
                initial_issues.append('unsupported_crop_outset_or_empty')
                local_matrix = None
            if not _valid_rect(fill_rect):
                initial_issues.append('unsupported_fill_rect')
                local_matrix = None
            if fill.find('a:tile', NS) is not None:
                initial_issues.append('tile_geometry_not_resolved')
                local_matrix = None
            if fill.get('rotWithShape', '').lower() in ('0', 'false'):
                initial_issues.append('rot_with_shape_false_not_resolved')
                local_matrix = None
            if forced_geometry:
                cx, cy = forced_geometry
            elif shape is not None:
                xfrm, inherited_from = inherited_xfrm(shape, ancestor_parts)
                if inherited_from:
                    geometry_source = inherited_from
                    initial_issues.append('placeholder_geometry_inherited')
                if xfrm is None:
                    initial_issues.append('missing_shape_transform')
                    local_matrix = None
                else:
                    extent = xfrm.find('a:ext', NS)
                    try:
                        cx, cy = float(extent.get('cx', '0')), float(extent.get('cy', '0'))
                        if not math.isfinite(cx+cy) or cx <= 0 or cy <= 0:
                            raise ValueError('bad extent')
                        if local_matrix is not None:
                            local_matrix = _mul(local_matrix, _rot_flip(xfrm))
                    except (ValueError, TypeError, AttributeError):
                        initial_issues.append('invalid_shape_transform')
                        local_matrix = None
            if local_matrix is not None and cx and cy:
                cx *= 1 - fill_rect['l'] - fill_rect['r']
                cy *= 1 - fill_rect['t'] - fill_rect['b']
                display_width = math.hypot(local_matrix[0], local_matrix[2])*cx/EMU_PER_INCH
                display_height = math.hypot(local_matrix[1], local_matrix[3])*cy/EMU_PER_INCH
                if min(display_width, display_height) <= 0 or not all(math.isfinite(v) for v in (display_width, display_height)):
                    local_matrix = None
                    display_width = display_height = None
                    initial_issues.append('nonfinite_or_degenerate_transform')
            elif 'missing_shape_transform' not in initial_issues and 'invalid_shape_transform' not in initial_issues:
                initial_issues.append('unknown_group_or_fill_geometry')
            refs = []
            for blip in fill.findall('a:blip', NS):
                processed_blip_nodes.add((source_part, id(blip)))
                svg_nodes = [node for node in blip.iter() if node.tag.rsplit('}', 1)[-1] == 'svgBlip']
                for attr, reference_kind in (('embed', 'embedded'), ('link', 'external')):
                    rid = blip.get(f'{{{NS["r"]}}}{attr}')
                    if rid:
                        refs.append((rid, reference_kind, bool(svg_nodes), False))
                for svg in svg_nodes:
                    rid = svg.get(f'{{{NS["r"]}}}embed')
                    if rid:
                        refs.append((rid, 'embedded', True, True))
            for rid, reference_kind, svg_pair, is_svg in refs:
                relation = relationships.get(source_part, {}).get(rid, {})
                part = relation.get('part')
                external = relation.get('mode', '').lower() == 'external' or reference_kind == 'external'
                meta = ensure_media(part) if part and not external else None
                seen_references.add((source_part, rid))
                issues = list(initial_issues)
                if external:
                    issues.append('external_image')
                elif not meta:
                    issues.append('missing_image_relationship')
                elif meta['status'] in ('error', 'unsupported'):
                    issues.extend(meta['issues'])
                unexpected_relationship = bool(relation and not relation.get('type', '').endswith('/image'))
                if unexpected_relationship:
                    issues.append('non_image_relationship_type')
                if inherited:
                    issues.append('inherited_visibility_candidate')
                if svg_pair:
                    issues.append('svg_and_fallback_linked')
                shape_policy_key = f'{page}:{source_part}:{shape_id}'
                shape_role = policy['shapes'].get(shape_policy_key)
                if shape_role:
                    used_shape_policies.add(shape_policy_key)
                if shape_role is None and kind not in ('layout', 'master', 'layout_background', 'master_background'):
                    shape_policy_key = f'{page}:{shape_id}'
                    shape_role = policy['shapes'].get(shape_policy_key)
                    if shape_role:
                        used_shape_policies.add(shape_policy_key)
                media_role = policy['media'].get(part)
                inferred = _role_from_words(' '.join((shape_name, alt)))
                # Filenames can flag protected evidence, but generic photo.jpg
                # does not constitute a human-reviewed photograph designation.
                filename_role = _role_from_words(part or '')
                if filename_role and filename_role != 'photo':
                    inferred = filename_role
                roles = [r for r in (shape_role, media_role, inferred) if r]
                protective = [r for r in roles if r not in ('photo', 'unknown')]
                role = protective[0] if protective else shape_role or media_role or inferred or 'unknown'
                protected = role != 'photo'
                reasons = []
                if protective:
                    reasons.append('文字、校徽、证书、艺术字或显式保护角色优先')
                if role == 'unknown':
                    reasons.append('用途未确认，默认保护')
                if meta and meta['has_alpha']:
                    protected = True
                    reasons.append('含透明通道或透明色，保护边缘')
                if meta and meta['status'] != 'raster':
                    protected = True
                    reasons.append('向量、损坏或不支持的图像保持原字节')
                if meta and meta.get('n_frames', 1) not in (None, 1):
                    protected = True
                    reasons.append('多帧图像需人工确认')
                    issues.append('multiple_frames_not_fully_inspected')
                known = local_matrix is not None and display_width is not None and display_height is not None
                if unexpected_relationship:
                    known = False
                if meta and meta.get('exif_orientation') not in (None, 1):
                    known = False
                    issues.append('exif_orientation_requires_visual_review')
                if not known or external or not meta:
                    protected = True
                    reasons.append('显示几何或图片来源不确定')
                if svg_pair:
                    protected = True
                    reasons.append('SVG 与回退位图须整体保护')
                if inherited:
                    protected = True
                    reasons.append('版式或母版继承对象须确认实际显示')
                if 'placeholder_geometry_inherited' in issues:
                    protected = True
                    reasons.append('占位符使用版式继承尺寸，保持原图待渲染确认')
                if 'alternate_content_visibility_not_resolved' in issues:
                    protected = True
                    reasons.append('替代内容分支的实际显示状态未确认')
                full_slide = bool(display_width is not None and display_height is not None and
                                  display_width >= width/EMU_PER_INCH*.95 and
                                  display_height >= height/EMU_PER_INCH*.95)
                if full_slide and not (shape_role == 'photo' or media_role == 'photo'):
                    protected = True
                    reasons.append('整页图片可能包含文字，默认保护；明确照片用途后可配置')
                    issues.append('full_slide_image_protected_by_default')
                dpi_target = float(protected_dpi if protected else target_dpi)
                entry: Dict[str, Any] = {
                    'page': page, 'shape_id': shape_id, 'shape_name': shape_name,
                    'alt_text': alt.strip(), 'media_part': part if not external else None,
                    'source_part': source_part, 'kind': kind,
                    'relationship_id': rid, 'svg_representation': is_svg,
                    'svg_fallback_pair': svg_pair, 'geometry_source_part': geometry_source,
                    'display_width_in': display_width, 'display_height_in': display_height,
                    'crop': crop.copy(), 'fill_rect': fill_rect.copy(),
                    'effective_dpi_x': None, 'effective_dpi_y': None,
                    'min_effective_dpi': None, 'screen_scale': None,
                    'target_scale': None, 'geometry_known': known,
                    'role': role, 'protected': protected, 'reasons': reasons,
                    'issues': list(dict.fromkeys(issues)), 'target_dpi': dpi_target,
                    'quality_status': 'unknown', 'risk': 'unknown',
                    'visible_width_px': None, 'visible_height_px': None,
                    'width_px': meta['width_px'] if meta else None,
                    'height_px': meta['height_px'] if meta else None,
                }
                if external:
                    entry['external_target'] = relation.get('target')
                if meta and meta['status'] == 'vector':
                    entry.update(quality_status='vector', risk='vector')
                elif meta and meta['status'] == 'raster' and known:
                    visible_width = meta['width_px']*(1-crop['l']-crop['r'])
                    visible_height = meta['height_px']*(1-crop['t']-crop['b'])
                    scale_matrix = (local_matrix[0]*cx/visible_width,
                                    local_matrix[1]*cy/visible_height,
                                    local_matrix[2]*cx/visible_width,
                                    local_matrix[3]*cy/visible_height)
                    stretch = _max_singular(scale_matrix)
                    if not math.isfinite(stretch) or stretch <= 0 or not math.isfinite(EMU_PER_INCH/stretch):
                        entry['geometry_known'] = False
                        entry['protected'] = True
                        entry['reasons'].append('变换超出数值可处理范围')
                        entry['issues'].append('nonfinite_or_degenerate_transform')
                        occurrences.append(entry)
                        continue
                    dpi_x = visible_width/display_width
                    dpi_y = visible_height/display_height
                    minimum = EMU_PER_INCH/stretch
                    screen_scale = stretch*px_per_emu
                    target_scale = dpi_target/minimum
                    if not all(math.isfinite(value) and value > 0 for value in (dpi_x, dpi_y, minimum, screen_scale, target_scale)):
                        entry['geometry_known'] = False
                        entry['protected'] = True
                        entry['reasons'].append('变换超出数值可处理范围')
                        entry['issues'].append('nonfinite_or_degenerate_transform')
                        occurrences.append(entry)
                        continue
                    entry.update(visible_width_px=visible_width, visible_height_px=visible_height,
                                 effective_dpi_x=dpi_x, effective_dpi_y=dpi_y,
                                 min_effective_dpi=minimum, screen_scale=screen_scale,
                                 target_scale=target_scale,
                                 quality_status='low_resolution' if minimum+1e-6 < dpi_target else 'pass',
                                 risk='high' if screen_scale > 1.5 or target_scale > 1.5 else
                                      'medium' if screen_scale > 1.000001 or target_scale > 1.000001 else 'low')
                    if minimum+1e-6 < dpi_target:
                        entry['issues'].append('below_target_dpi')
                    if screen_scale > 1.000001:
                        entry['issues'].append('screen_upsampling')
                    dot = local_matrix[0]*local_matrix[1] + local_matrix[2]*local_matrix[3]
                    if abs(dot) > 1e-9:
                        entry['issues'].append('nonorthogonal_axes_singular_value_used')
                occurrences.append(entry)

        def walk_tree(tree: Optional[ET.Element], source_part: str, page: int,
                      kind: str, matrix: Optional[Tuple[float, ...]],
                      ancestor_parts: List[str], inherited: bool = False,
                      extra_issues: Optional[List[str]] = None) -> None:
            if tree is None:
                return
            for shape in tree:
                local = shape.tag.rsplit('}', 1)[-1]
                if local == 'grpSp':
                    xfrm = shape.find('p:grpSpPr/a:xfrm', NS)
                    group_matrix = None
                    try:
                        extent = xfrm.find('a:ext', NS)
                        child_extent = xfrm.find('a:chExt', NS)
                        sx = float(extent.get('cx')) / float(child_extent.get('cx'))
                        sy = float(extent.get('cy')) / float(child_extent.get('cy'))
                        if min(sx, sy) <= 0 or not math.isfinite(sx+sy):
                            raise ValueError('invalid group scale')
                        if matrix is not None:
                            group_matrix = _mul(matrix, _mul(_rot_flip(xfrm), (sx, 0.0, 0.0, sy)))
                    except (ValueError, TypeError, AttributeError, ZeroDivisionError):
                        pass
                    walk_tree(shape, source_part, page, kind, group_matrix, ancestor_parts, inherited, extra_issues)
                elif local in ('pic', 'sp', 'graphicFrame', 'cxnSp'):
                    for fill in list(shape.findall('p:blipFill', NS)) + list(shape.findall('p:spPr/a:blipFill', NS)):
                        process_fill(fill, shape, source_part, page, kind, matrix, ancestor_parts, inherited, extra_issues=extra_issues)
                elif local in ('AlternateContent', 'Choice', 'Fallback'):
                    walk_tree(shape, source_part, page, kind, matrix, ancestor_parts, inherited,
                              list(extra_issues or []) + ['alternate_content_visibility_not_resolved'])

        def related_part(source: str, suffix: str) -> Optional[str]:
            matches = [r.get('part') for r in relationships.get(source, {}).values() if r.get('type', '').endswith(suffix)]
            matches = [p for p in matches if p in name_set]
            return matches[0] if len(matches) == 1 else None

        slide_ids = presentation.findall('p:sldIdLst/p:sldId', NS)
        report['slide_count'] = len(slide_ids)
        for page, sid in enumerate(slide_ids, 1):
            rid = sid.get(f'{{{NS["r"]}}}id', '')
            slide_part = relationships.get('ppt/presentation.xml', {}).get(rid, {}).get('part')
            if not slide_part or slide_part not in name_set:
                report['errors'].append(f'第 {page} 页缺少可读取的幻灯片项目。')
                continue
            slide = xml(slide_part)
            layout_part = related_part(slide_part, '/slideLayout')
            master_part = related_part(layout_part, '/slideMaster') if layout_part else None
            ancestors = [p for p in (layout_part, master_part) if p]
            start = len(occurrences)
            walk_tree(slide.find('p:cSld/p:spTree', NS), slide_part, page, 'slide', IDENTITY, ancestors)
            if layout_part:
                walk_tree(xml(layout_part).find('p:cSld/p:spTree', NS), layout_part, page, 'layout',
                          IDENTITY, [master_part] if master_part else [], True)
            show_master = slide.get('showMasterSp', '1').lower() not in ('0', 'false')
            if layout_part and xml(layout_part).get('showMasterSp', '1').lower() in ('0', 'false'):
                show_master = False
            if master_part and show_master:
                walk_tree(xml(master_part).find('p:cSld/p:spTree', NS), master_part, page, 'master', IDENTITY, [], True)
            for bg_part, bg_kind in ((slide_part, 'background'), (layout_part, 'layout_background'), (master_part, 'master_background')):
                if not bg_part:
                    continue
                background = xml(bg_part).find('p:cSld/p:bg', NS)
                if background is None:
                    continue
                for fill in background.findall('p:bgPr/a:blipFill', NS):
                    process_fill(fill, None, bg_part, page, bg_kind, IDENTITY, [],
                                 bg_part != slide_part, (float(width), float(height)))
                if background.find('p:bgRef', NS) is not None:
                    report['warnings'].append(f'第 {page} 页主题背景引用未解析，相关媒体保持保护。')
                    report['unresolved_usage_count'] += 1
                break
            report['slides'].append({'page': page, 'slide_part': slide_part,
                                     'hidden': slide.get('show', '1').lower() in ('0', 'false'),
                                     'occurrence_indices': list(range(start, len(occurrences))),
                                     'image_occurrences': len(occurrences)-start})

        # A relationship can be used by several distinct objects in the same
        # XML part. Account for actual blip nodes, not just (part, rId), so an
        # unparsed use of a known rId cannot accidentally become compressible.
        unmapped_blips = defaultdict(list)
        for source, rels in relationships.items():
            if source not in name_set or not source.endswith('.xml'):
                continue
            relevant = {rid: relation for rid, relation in rels.items()
                        if relation.get('part') in media}
            if not relevant:
                continue
            for blip in xml(source).findall('.//a:blip', NS):
                if (source, id(blip)) in processed_blip_nodes:
                    continue
                blip_refs = [blip]
                blip_refs += [node for node in blip.iter() if node.tag.rsplit('}', 1)[-1] == 'svgBlip']
                for node in blip_refs:
                    rid = node.get(f'{{{NS["r"]}}}embed', '')
                    relation = relevant.get(rid)
                    if relation:
                        unmapped_blips[relation['part']].append({
                            'source_part': source, 'relationship_id': rid,
                            'reason': 'unmapped_blip_node'})
        by_media = defaultdict(list)
        for occurrence in occurrences:
            if occurrence['media_part']:
                by_media[occurrence['media_part']].append(occurrence)
        for part, meta in media.items():
            uses = by_media[part]
            unknown_uses = [r for r in meta['referenced_by'] if (r['source_part'], r['relationship_id']) not in seen_references]
            unknown_uses.extend(unmapped_blips[part])
            protected_reasons = list(dict.fromkeys(reason for use in uses for reason in use['reasons']))
            if unknown_uses:
                protected_reasons.append('含未映射到可靠页内几何的关系用途')
            if not uses:
                protected_reasons.append('未映射到实际图片放置，保持原字节')
            explicit_role = policy['media'].get(part)
            if explicit_role in ROLES - {'photo', 'unknown'}:
                protected_reasons.append('媒体级显式保护')
            protected = (not uses or bool(unknown_uses) or any(use['protected'] for use in uses) or
                         meta['status'] != 'raster' or bool(meta['has_alpha']) or
                         explicit_role in ROLES - {'photo', 'unknown'})
            meta.update(protected=protected, roles=sorted({use['role'] for use in uses}),
                        occurrence_count=len(uses), pages=sorted({use['page'] for use in uses}),
                        protection_reasons=protected_reasons, unmapped_references=unknown_uses,
                        compression_safe=bool(not protected and uses and all(use['geometry_known'] for use in uses)))
            if protected:
                for use in uses:
                    if not use['protected']:
                        use['protected'] = True
                        use['reasons'].append('同一媒体另有保护或未知用途，整体保护')
                        use['target_dpi'] = float(protected_dpi)
                        if use['min_effective_dpi'] is not None:
                            use['target_scale'] = protected_dpi/use['min_effective_dpi']
                            if not math.isfinite(use['target_scale']):
                                use['target_scale'] = None
                                use['min_effective_dpi'] = None
                                use['effective_dpi_x'] = use['effective_dpi_y'] = None
                                use['screen_scale'] = None
                                use['geometry_known'] = False
                                use['quality_status'] = use['risk'] = 'unknown'
                                use['issues'].append('nonfinite_or_degenerate_transform')
                                continue
                            if use['min_effective_dpi']+1e-6 < protected_dpi:
                                use['quality_status'] = 'low_resolution'
                                if 'below_target_dpi' not in use['issues']:
                                    use['issues'].append('below_target_dpi')
                            use['risk'] = ('high' if max(use['screen_scale'], use['target_scale']) > 1.5 else
                                           'medium' if max(use['screen_scale'], use['target_scale']) > 1.000001 else 'low')
            if meta['status'] == 'error':
                report['errors'].append(f'图片无法解码或丢失：{part}')
        missing_policy_media = sorted(set(policy['media']) - set(media))
        missing_policy_shapes = sorted(set(policy['shapes']) - used_shape_policies)
        if missing_policy_media or missing_policy_shapes:
            raise ImageAuditError(f'保护策略未匹配当前文件：media={missing_policy_media}, shapes={missing_policy_shapes}')
    counts = Counter(use['quality_status'] for use in occurrences)
    risk_counts = Counter(use['risk'] for use in occurrences)
    unknown_media = [part for part, meta in media.items() if meta['status'] in ('error', 'unsupported') or meta['unmapped_references']]
    report['summary'] = {
        'media_count': len(media), 'image_occurrences': len(occurrences),
        'raster_media': sum(meta['status'] == 'raster' for meta in media.values()),
        'vector_media': sum(meta['status'] == 'vector' for meta in media.values()),
        'protected_media': sum(meta['protected'] for meta in media.values()),
        'compressible_media': sum(meta['compression_safe'] for meta in media.values()),
        'low_resolution_occurrences': counts['low_resolution'],
        'unknown_occurrences': counts['unknown'], 'vector_occurrences': counts['vector'],
        'metrics_passed_occurrences': counts['pass'], 'high_risk_occurrences': risk_counts['high'],
        'screen_upsampling_occurrences': sum((use['screen_scale'] or 0) > 1.000001 for use in occurrences),
        'unresolved_media_parts': unknown_media,
        'unresolved_usage_count': report['unresolved_usage_count'],
    }
    report['input_unchanged_during_inspection'] = sha256_file(path) == before
    if not report['input_unchanged_during_inspection']:
        report['errors'].append('检查期间输入文件发生变化，请使用稳定副本重试。')
    if counts['low_resolution']:
        report['warnings'].append(f'{counts["low_resolution"]} 个图片用途低于当前采样阈值。')
    screen_risks = report['summary']['screen_upsampling_occurrences']
    if screen_risks:
        report['warnings'].append(f'{screen_risks} 个图片用途在目标屏幕视口下需要插值放大。')
    if counts['unknown'] or unknown_media:
        report['warnings'].append('存在无法确认的图像或用途，不能据此宣布全稿清晰。')
    report['status'] = 'failed' if report['errors'] else 'needs_review' if counts['low_resolution'] or counts['unknown'] or unknown_media or screen_risks or report['unresolved_usage_count'] else 'metrics_passed'
    return report


def _md(value: Any) -> str:
    return str(value if value is not None else '未知').replace('|', '\\|').replace('\n', ' ').replace('\r', ' ')


def _num(value: Optional[float], digits: int = 1) -> str:
    return f'{value:.{digits}f}' if value is not None else '未知'


def markdown_report(report: Dict[str, Any]) -> str:
    """Human-readable Chinese report with evidence and explicit review boundaries."""
    summary = report['summary']
    conclusion = {'metrics_passed': '当前采样指标未发现低分辨率或未知项，仍须视觉检查',
                  'needs_review': '发现低分辨率或未知项，需要复核', 'failed': '存在读取或文件问题，需要处理'}
    lines = ['# PPT 图片清晰度检测报告', '',
             f'**结论：{conclusion.get(report["status"], report["status"])}。**', '',
             f'- 输入：`{_md(Path(report["input_path"]).name)}`',
             f'- SHA-256：`{report["sha256"]}`',
             f'- 文件体积：{report["size_bytes"]:,} 字节（{report["size_bytes"]/1000000:.3f} MB，十进制）',
             f'- 页数：{report["slide_count"]}；独立媒体：{summary["media_count"]}；逐页图片用途：{summary["image_occurrences"]}',
             f'- 照片阈值：{report["target_dpi"]:g} PPI；保护对象阈值：{report["protected_dpi"]:g} PPI',
             f'- 屏幕模型：等比适配 {report["screen_px"][0]}×{report["screen_px"][1]} 像素视口',
             f'- 原稿检查前后哈希一致：{report["input_unchanged_during_inspection"]}',
             '- 视觉检查：未执行；OCR：未执行', '',
             '## 检测汇总', '',
             '| 项目 | 数量 |', '|---|---:|',
             f'| 低于分辨率阈值的用途 | {summary["low_resolution_occurrences"]} |',
             f'| 指标未知的用途 | {summary["unknown_occurrences"]} |',
             f'| 屏幕需要放大的用途 | {summary["screen_upsampling_occurrences"]} |',
             f'| 保护媒体 | {summary["protected_media"]} |',
             f'| 可进入照片压缩流程的媒体 | {summary["compressible_media"]} |', '',
             '## 逐页结果', '',
             'PPI 使用裁剪后有效像素和图片实际放置尺寸计算。屏幕倍数大于 1 表示需要插值放大。对旋转与非均匀组缩放组合，最低 PPI 使用矩阵最大奇异值作保守估计。', '']
    labels = {'pass': 'PPI达标', 'low_resolution': '低于阈值', 'unknown': '未知，需核查', 'vector': '向量，不适用位图PPI'}
    for slide in report['slides']:
        lines += [f'### 第 {slide["page"]} 页' + ('（隐藏页）' if slide['hidden'] else ''), '',
                  '| 对象 / 来源 | 原始像素 | 裁剪后有效像素 | 放置尺寸（英寸） | 最低 PPI / 阈值 | 屏幕倍数 | 判定 / 保护 |',
                  '|---|---:|---:|---:|---:|---:|---|']
        uses = [report['occurrences'][index] for index in slide['occurrence_indices']]
        for use in uses:
            pixels = f'{use["width_px"]}×{use["height_px"]}' if use['width_px'] else '未知 / 向量'
            visible = f'{_num(use["visible_width_px"], 0)}×{_num(use["visible_height_px"], 0)}'
            placed = f'{_num(use["display_width_in"], 2)}×{_num(use["display_height_in"], 2)}'
            title = f'{use["shape_name"] or use["shape_id"]} [{use["kind"]}]'
            lines.append(f'| {_md(title)} | {pixels} | {visible} | {placed} | {_num(use["min_effective_dpi"])} / {use["target_dpi"]:g} | {_num(use["screen_scale"], 2)} | {labels[use["quality_status"]]}；{"保护" if use["protected"] else "照片候选"} |')
        if not uses:
            lines.append('| 本页没有映射到的图片用途 | — | — | — | — | — | 仍需检查主题、图表或外部对象 |')
        lines.append('')
        for use in uses:
            if use['issues'] or use['reasons']:
                lines.append(f'- 对象 `{_md(use["shape_id"])}`，媒体 `{_md(use["media_part"])}`：' + '；'.join(_md(x) for x in use['reasons'] + use['issues']))
        lines.append('')
    lines += ['## 媒体保护清单', '', '| 媒体 | 类型 | 字节数 | 用途页 | 保护原因 |', '|---|---|---:|---|---|']
    for part, meta in report['media'].items():
        lines.append(f'| `{_md(part)}` | {_md(meta["format"])} / {meta["status"]} | {_md(meta["bytes"])} | {", ".join(map(str, meta["pages"])) or "未映射"} | {_md("；".join(meta["protection_reasons"]) or "明确照片用途，可尝试分级压缩")} |')
    if report['errors'] or report['warnings']:
        lines += ['', '## 问题与提示', '']
        lines += ['- ' + _md(text) for text in report['errors'] + report['warnings']]
    lines += ['', '## 视觉检查边界', '']
    lines += ['- ' + text for text in report['limitations']]
    lines += ['', '最终验收需用 PowerPoint 或可用渲染器打开原稿与候选稿，逐页比较标题、校徽透明边缘、证书小字、艺术字、照片和裁剪位置。实际字体替换、遮挡、动画与真实投影效果不能由此报告确认。', '']
    return '\n'.join(lines)


def ensure_new_output(path: Path, inputs: Optional[List[Path]] = None) -> Path:
    raw = Path(path)
    if raw.exists() or raw.is_symlink():
        raise ImageAuditError(f'输出已存在，拒绝覆盖：{raw}')
    resolved = raw.resolve()
    for source in inputs or []:
        if resolved == Path(source).resolve():
            raise ImageAuditError('输出不能指向输入文件。')
    return resolved


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pptx', type=Path)
    parser.add_argument('--report', type=Path, required=True)
    parser.add_argument('--markdown', type=Path)
    parser.add_argument('--policy', type=Path)
    parser.add_argument('--target-dpi', type=float, default=150.0)
    parser.add_argument('--protected-dpi', type=float, default=220.0)
    parser.add_argument('--screen-width', type=int, default=1920)
    parser.add_argument('--screen-height', type=int, default=1080)
    args = parser.parse_args(argv)
    try:
        inputs = [args.pptx] + ([args.policy] if args.policy else [])
        dest = ensure_new_output(args.report, inputs)
        markdown = ensure_new_output(args.markdown, inputs) if args.markdown else None
        if dest.suffix.lower() != '.json':
            raise ImageAuditError('--report 必须使用 .json 扩展名。')
        if markdown and (markdown == dest or markdown.suffix.lower() not in ('.md', '.markdown')):
            raise ImageAuditError('--markdown 必须是独立的 .md 或 .markdown 文件。')
        report = inspect_images(args.pptx, args.target_dpi, args.protected_dpi,
                                (args.screen_width, args.screen_height), args.policy)
        # Exclusive creation preserves inputs and existing reports, including aliases.
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open('x', encoding='utf-8') as stream:
            json.dump(report, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write('\n')
        if markdown:
            markdown.parent.mkdir(parents=True, exist_ok=True)
            with markdown.open('x', encoding='utf-8') as stream:
                stream.write(markdown_report(report))
        print(json.dumps({'report': str(dest), 'markdown': str(markdown) if markdown else None,
                          'status': report['status'], 'summary': report['summary'],
                          'visual_status': 'not_checked'}, ensure_ascii=False))
        return 0 if report['status'] == 'metrics_passed' else 2
    except (ImageAuditError, OSError, zipfile.BadZipFile, KeyError, ValueError, RuntimeError) as exc:
        print(f'图片检测失败：{exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
