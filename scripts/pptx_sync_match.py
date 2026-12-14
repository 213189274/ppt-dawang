#!/usr/bin/env python3
"""Read-only OOXML extraction and conservative slide correspondence suggestions.

Python 3.9+; standard library only.  A structural signature is not a rendering,
OCR result, visual certification, or proof that two slides have the same meaning.
No relationship target outside the ZIP package is ever opened.
"""
from __future__ import annotations

import difflib
import hashlib
import json
import posixpath
import re
import unicodedata
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple
from urllib.parse import unquote
from xml.etree import ElementTree as ET


NS = {
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
    'rel': 'http://schemas.openxmlformats.org/package/2006/relationships',
    'ct': 'http://schemas.openxmlformats.org/package/2006/content-types',
}
MAX_MEMBERS = 100_000
MAX_XML_BYTES = 20_000_000
MAX_XML_TOTAL = 200_000_000
MAX_PACKAGE_BYTES = 1_000_000_000
MAX_ASSET_BYTES = 256_000_000
MAX_SLIDES = 5000
SIGNATURE_KIND = 'ooxml-relationship-graph-v1'


class SyncMatchError(ValueError):
    """Invalid/unsupported package, report, or mapping override."""


def _digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                     separators=(',', ':')).encode('utf-8')).hexdigest()


def sha256_file(path: Path) -> str:
    result = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            result.update(block)
    return result.hexdigest()


def _tag(prefix: str, local: str) -> str:
    return '{%s}%s' % (NS[prefix], local)


def _rels_source(name: str) -> str:
    if name == '_rels/.rels':
        return ''
    directory, filename = posixpath.split(name)
    if posixpath.basename(directory) != '_rels' or not filename.endswith('.rels'):
        raise SyncMatchError('Invalid relationship part path: %s' % name)
    return posixpath.join(posixpath.dirname(directory), filename[:-5])


def _internal_target(source: str, target: str) -> str:
    target = unquote(target.split('#', 1)[0])
    if '\\' in target or '\x00' in target or '?' in target or re.match(r'^[A-Za-z][A-Za-z0-9+.-]*:', target):
        raise SyncMatchError('Invalid internal relationship target: %s -> %s' % (source, target))
    if not target:
        if source:
            return source
        raise SyncMatchError('Empty package relationship target.')
    resolved = posixpath.normpath(target.lstrip('/') if target.startswith('/') else
                                 posixpath.join(posixpath.dirname(source), target))
    if resolved in ('', '.', '..') or resolved.startswith('../'):
        raise SyncMatchError('Relationship escapes package root: %s -> %s' % (source, target))
    return resolved


def _slide_number(element: ET.Element) -> bool:
    if element.tag == _tag('a', 'fld'):
        return re.sub(r'[^a-z]', '', element.get('type', '').lower()) in ('slidenum', 'slidenumber')
    if element.tag == _tag('p', 'sp'):
        return any(ph.get('type', '').lower() in ('sldnum', 'slidenum', 'slidenumber')
                   for ph in element.findall('.//p:ph', NS))
    return False


def _paragraph_text(paragraph: ET.Element) -> str:
    pieces: List[str] = []

    def visit(node: ET.Element) -> None:
        if _slide_number(node):
            return
        if node.tag == _tag('a', 't'):
            pieces.append(node.text or '')
            return
        if node.tag == _tag('a', 'br'):
            pieces.append('\n')
            return
        if node.tag == _tag('a', 'tab'):
            pieces.append('\t')
            return
        for child in node:
            visit(child)

    visit(paragraph)
    return ''.join(pieces)


def _text_blocks(root: ET.Element) -> List[str]:
    blocks: List[str] = []

    def visit(node: ET.Element) -> None:
        if _slide_number(node):
            return
        if node.tag == _tag('a', 'p'):
            value = _paragraph_text(node)
            if value:
                blocks.append(value)
            return
        for child in node:
            visit(child)

    visit(root)
    return blocks


def _title(root: ET.Element, blocks: List[str]) -> Tuple[str, str]:
    for shape in root.findall('.//p:sp', NS):
        if any(ph.get('type') in ('title', 'ctrTitle') for ph in shape.findall('.//p:ph', NS)):
            text = '\n'.join(_text_blocks(shape))
            if text.strip():
                return text, 'placeholder'
    return (next((part for part in blocks if part.strip()), ''), 'first_paragraph')


class _Package:
    def __init__(self, archive: zipfile.ZipFile):
        self.archive = archive
        self.xml: Dict[str, ET.Element] = {}
        self.relationships: Dict[str, Dict[str, Dict[str, str]]] = {}
        self.raw_hashes: Dict[str, str] = {}
        self.base_hashes: Dict[str, str] = {}
        self.linked_hashes: Dict[str, str] = {}
        self.warnings: List[str] = []
        infos = archive.infolist()
        if len(infos) > MAX_MEMBERS:
            raise SyncMatchError('Too many ZIP members.')
        names = [info.filename for info in infos]
        if len(names) != len(set(names)):
            raise SyncMatchError('Duplicate ZIP member names are not accepted.')
        self.names = set(names)
        if sum(info.file_size for info in infos) > MAX_PACKAGE_BYTES:
            raise SyncMatchError('Uncompressed package size exceeds safety limit.')
        xml_total = 0
        for info in infos:
            name = info.filename
            checked = unquote(name.rstrip('/'))
            if (not checked or checked.startswith('/') or '\\' in checked or '\x00' in checked or
                    any(piece in ('', '.', '..') for piece in checked.split('/')) or
                    re.match(r'^[A-Za-z]:', checked)):
                raise SyncMatchError('Unsafe/noncanonical ZIP member path: %s' % name)
            if info.flag_bits & 1:
                raise SyncMatchError('Encrypted ZIP members are not supported: %s' % name)
            if not info.is_dir() and info.file_size > MAX_ASSET_BYTES:
                raise SyncMatchError('Package part exceeds safety limit: %s' % name)
            if name.endswith(('.xml', '.rels')):
                xml_total += info.file_size
                if info.file_size > MAX_XML_BYTES or xml_total > MAX_XML_TOTAL:
                    raise SyncMatchError('XML size exceeds safety limit: %s' % name)
        for name in ('[Content_Types].xml', 'ppt/presentation.xml', 'ppt/_rels/presentation.xml.rels'):
            if name not in self.names:
                raise SyncMatchError('Missing required package part: %s' % name)
        # Inspect every XML part, including orphans, rather than allowing a DTD or
        # malformed file to hide outside the graph traversed for one slide.
        for name in sorted(self.names):
            if name.endswith(('.xml', '.rels')):
                self._read_xml(name)
        if self.xml['[Content_Types].xml'].tag != _tag('ct', 'Types'):
            raise SyncMatchError('Unsupported content-types document.')
        for name in sorted(self.names):
            if not name.endswith('.rels'):
                continue
            source = _rels_source(name)
            if source and source not in self.names:
                raise SyncMatchError('Relationship source is missing: %s' % source)
            root = self.xml[name]
            if root.tag != _tag('rel', 'Relationships'):
                raise SyncMatchError('Unsupported relationship namespace: %s' % name)
            relations: Dict[str, Dict[str, str]] = {}
            for element in root:
                if element.tag != _tag('rel', 'Relationship'):
                    raise SyncMatchError('Unexpected relationship element in %s' % name)
                rid, target, kind = (element.get(key, '') for key in ('Id', 'Target', 'Type'))
                if not rid or not target or not kind or rid in relations:
                    raise SyncMatchError('Missing or duplicate relationship attributes: %s' % name)
                if kind.startswith(('http://purl.oclc.org/ooxml/', 'https://purl.oclc.org/ooxml/')):
                    raise SyncMatchError('Strict OOXML is not supported; save a transitional PPTX copy.')
                mode = element.get('TargetMode', 'Internal').lower()
                if mode not in ('internal', 'external'):
                    raise SyncMatchError('Unsupported relationship TargetMode: %s' % name)
                relation = {'type': kind, 'mode': mode, 'target': target}
                if mode == 'external':
                    self.warnings.append('External relationship was not fetched: %s (%s)' % (source, kind.rsplit('/', 1)[-1]))
                else:
                    part = _internal_target(source, target)
                    if part not in self.names or part.endswith('/'):
                        raise SyncMatchError('Missing internal relationship target: %s -> %s' % (source, part))
                    relation['part'] = part
                relations[rid] = relation
            self.relationships[source] = relations

    def _read_xml(self, name: str) -> ET.Element:
        data = self.archive.read(name)
        # Removing NULs also detects declarations in UTF-16/UTF-32 XML.
        probe = data.replace(b'\x00', b'').upper()
        if b'<!DOCTYPE' in probe or b'<!ENTITY' in probe:
            raise SyncMatchError('DTD/entity declarations are not accepted: %s' % name)
        try:
            root = ET.fromstring(data)
        except ET.ParseError as exc:
            raise SyncMatchError('Malformed XML in %s: %s' % (name, exc)) from exc
        for element in root.iter():
            for value in (element.tag, *element.attrib.keys()):
                if isinstance(value, str) and value.startswith(('{http://purl.oclc.org/ooxml/', '{https://purl.oclc.org/ooxml/')):
                    raise SyncMatchError('Strict OOXML is not supported; save a transitional PPTX copy.')
        self.xml[name] = root
        return root

    @staticmethod
    def _ignored(relation: Dict[str, str]) -> bool:
        return relation['type'].rsplit('/', 1)[-1] in ('notesSlide', 'notesMaster')

    def raw_hash(self, part: str) -> str:
        if part not in self.raw_hashes:
            result = hashlib.sha256()
            with self.archive.open(part) as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b''):
                    result.update(block)
            self.raw_hashes[part] = result.hexdigest()
        return self.raw_hashes[part]

    def _relation_key(self, relation: Dict[str, str], linked: bool) -> Any:
        if self._ignored(relation):
            return ['notes-excluded']
        if relation['mode'] == 'external':
            return [relation['type'], 'external', relation['target']]
        return [relation['type'], 'internal', self.base_hash(relation['part']) if linked else 'target']

    def _canonical(self, node: ET.Element, part: str, linked: bool) -> Any:
        if _slide_number(node):
            return None
        attrs: List[Any] = []
        for key, value in sorted(node.attrib.items()):
            if key.startswith('{%s}' % NS['r']):
                relation = self.relationships.get(part, {}).get(value)
                if relation is None:
                    raise SyncMatchError('Undefined XML relationship ID: %s -> %s' % (part, value))
                attrs.append([key, self._relation_key(relation, linked)])
            else:
                attrs.append([key, value])
        text = node.text or ''
        if not text.strip() and node.tag != _tag('a', 't'):
            text = ''
        return [node.tag, attrs, text, [result for child in node
                                      if (result := self._canonical(child, part, linked)) is not None]]

    def base_hash(self, part: str) -> str:
        if part not in self.base_hashes:
            self.base_hashes[part] = (_digest(self._canonical(self.xml[part], part, False))
                                      if part in self.xml else self.raw_hash(part))
        return self.base_hashes[part]

    def linked_hash(self, part: str) -> str:
        if part not in self.linked_hashes:
            content = self._canonical(self.xml[part], part, True) if part in self.xml else self.raw_hash(part)
            relations = [self._relation_key(relation, True)
                         for relation in self.relationships.get(part, {}).values() if not self._ignored(relation)]
            self.linked_hashes[part] = _digest([content, sorted(relations, key=repr)])
        return self.linked_hashes[part]

    def signature(self, slide_part: str, size: Tuple[int, int]) -> Tuple[str, List[str], Set[str]]:
        # Hash a path-independent graph summary: canonical XML, binary content,
        # labelled relationships, and every reachable appearance dependency.
        # Slide hyperlinks record their destination's base signature but do not
        # recursively import the rest of the presentation. Layout/master cycles
        # terminate through the visited set.
        visited: Set[str] = set()
        image_parts: Set[str] = set()
        pending = [slide_part]
        while pending:
            part = pending.pop()
            if part in visited:
                continue
            visited.add(part)
            for relation in self.relationships.get(part, {}).values():
                if self._ignored(relation) or relation['mode'] == 'external':
                    continue
                if relation['type'].endswith('/image'):
                    image_parts.add(relation['part'])
                if not relation['type'].endswith('/slide'):
                    pending.append(relation['part'])
        signature = _digest([SIGNATURE_KIND, list(size), self.linked_hash(slide_part),
                             sorted(self.linked_hash(part) for part in visited)])
        return signature, sorted({self.raw_hash(part) for part in image_parts}), visited


def inspect_deck(path: Path) -> Dict[str, Any]:
    """Read full native slide/notes text and dependency-aware structural hashes."""
    path = Path(path).resolve(strict=True)
    if not path.is_file():
        raise SyncMatchError('Not a file: %s' % path)
    original_hash = sha256_file(path)
    try:
        with zipfile.ZipFile(path) as archive:
            package = _Package(archive)
            presentation = package.xml['ppt/presentation.xml']
            if presentation.tag != _tag('p', 'presentation'):
                raise SyncMatchError('Unsupported presentation XML namespace.')
            size_element = presentation.find('p:sldSz', NS)
            try:
                size = (int(size_element.attrib['cx']), int(size_element.attrib['cy']))  # type: ignore[union-attr]
            except (AttributeError, KeyError, ValueError) as exc:
                raise SyncMatchError('Missing or invalid slide size.') from exc
            if min(size) <= 0:
                raise SyncMatchError('Invalid slide dimensions.')
            slide_ids = presentation.findall('p:sldIdLst/p:sldId', NS)
            if not slide_ids or len(slide_ids) > MAX_SLIDES:
                raise SyncMatchError('Slide count must be between 1 and %d.' % MAX_SLIDES)
            slides: List[Dict[str, Any]] = []
            seen_ids: Set[str] = set()
            seen_parts: Set[str] = set()
            for page, slide_id in enumerate(slide_ids, 1):
                identifier = slide_id.get('id', '')
                if not identifier.isdecimal() or identifier in seen_ids:
                    raise SyncMatchError('Missing, invalid, or duplicate slide ID.')
                seen_ids.add(identifier)
                rid = slide_id.get(_tag('r', 'id'), '')
                relation = package.relationships['ppt/presentation.xml'].get(rid, {})
                part = relation.get('part', '')
                if not relation.get('type', '').endswith('/slide') or part not in package.xml or part in seen_parts:
                    raise SyncMatchError('Invalid or repeated slide relationship for page %d.' % page)
                seen_parts.add(part)
                root = package.xml[part]
                if root.tag != _tag('p', 'sld'):
                    raise SyncMatchError('Unsupported slide XML: %s' % part)
                blocks = _text_blocks(root)
                title, title_source = _title(root, blocks)
                notes_relations = [item for item in package.relationships.get(part, {}).values()
                                   if item['type'].endswith('/notesSlide')]
                if len(notes_relations) > 1:
                    raise SyncMatchError('Multiple notes parts for page %d.' % page)
                notes_part = notes_relations[0].get('part', '') if notes_relations else ''
                notes_text = ''
                if notes_relations:
                    if notes_part not in package.xml or package.xml[notes_part].tag != _tag('p', 'notes'):
                        raise SyncMatchError('Invalid notes part for page %d.' % page)
                    notes_text = '\n'.join(_text_blocks(package.xml[notes_part]))
                content_hash, image_hashes, dependencies = package.signature(part, size)
                slide_warnings: List[str] = []
                if not ''.join(blocks).strip() and image_hashes:
                    slide_warnings.append('Image-only slide: OCR was not performed; changed/recompressed images need manual correspondence.')
                if any(item['mode'] == 'external' for dep in dependencies
                       for item in package.relationships.get(dep, {}).values()):
                    slide_warnings.append('External content was not fetched or visually checked.')
                slides.append({
                    'page': page, 'title': title, 'title_source': title_source,
                    'text': '\n'.join(blocks), 'text_blocks': blocks, 'notes_text': notes_text,
                    'slide_id': identifier, 'part': part, 'slide_part': part,
                    'notes_part': notes_part or None, 'image_hashes': image_hashes,
                    'notes_content_hash': package.base_hash(notes_part) if notes_part else None,
                    'content_hash': content_hash, 'signature_kind': SIGNATURE_KIND,
                    'dependency_count': len(dependencies), 'warnings': slide_warnings,
                })
            warnings = list(dict.fromkeys(package.warnings))
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError, KeyError, RecursionError) as exc:
        raise SyncMatchError('Unreadable PPTX package: %s' % exc) from exc
    if sha256_file(path) != original_hash:
        raise SyncMatchError('Input changed while being inspected; repeat with a stable copy.')
    return {
        'schema_version': 1, 'sha256': original_hash, 'input_path': str(path),
        'slide_count': len(slides), 'slide_size_emu': {'width': size[0], 'height': size[1]},
        'slides': slides, 'warnings': warnings, 'input_unchanged_during_inspection': True,
        'signature_kind': SIGNATURE_KIND, 'visual_status': 'not_checked',
        'limitations': [
            'Structural content signatures are not visual certification.',
            'Native text is complete; slide-number placeholders/fields are excluded.',
            'Notes are extracted separately and do not make visible slide content identical.',
            'No OCR, rendering, external content retrieval, or factual validation was performed.',
        ],
    }


def _normal(text: str) -> str:
    return re.sub(r'\s+', '', unicodedata.normalize('NFKC', text)).casefold()


def _validate_deck(deck: Dict[str, Any], label: str) -> Dict[int, Dict[str, Any]]:
    if not isinstance(deck, dict) or not isinstance(deck.get('slides'), list):
        raise SyncMatchError('%s deck must contain a slides array.' % label)
    slides = deck['slides']
    count = deck.get('slide_count')
    if type(count) is not int or count != len(slides):
        raise SyncMatchError('%s slide_count does not match slides.' % label)
    for expected, slide in enumerate(slides, 1):
        if not isinstance(slide, dict) or type(slide.get('page')) is not int or slide['page'] != expected:
            raise SyncMatchError('%s slides must have consecutive, ordered integer pages.' % label)
        for field in ('text', 'title', 'notes_text', 'content_hash'):
            if not isinstance(slide.get(field, ''), str):
                raise SyncMatchError('%s slide %d has invalid %s.' % (label, expected, field))
        if not isinstance(slide.get('image_hashes', []), list) or any(not isinstance(v, str) for v in slide.get('image_hashes', [])):
            raise SyncMatchError('%s slide %d has invalid image_hashes.' % (label, expected))
    return {slide['page']: slide for slide in slides}


def _page_number(value: Any, count: int, label: str) -> int:
    if type(value) is not int or not 1 <= value <= count:
        raise SyncMatchError('%s must be an integer page from 1 to %d (booleans are invalid).' % (label, count))
    return value


def _overrides(overrides: Optional[Dict[str, Any]], old: Dict[str, Any], new: Dict[str, Any]) -> Tuple[Dict[int, List[int]], Set[int]]:
    if overrides is None:
        return {}, set()
    allowed = {'version', 'mappings', 'deleted_old_pages', 'old_sha256', 'new_sha256'}
    if not isinstance(overrides, dict) or set(overrides) - allowed:
        raise SyncMatchError('Override object has invalid or unknown keys.')
    if type(overrides.get('version')) is not int or overrides['version'] != 1:
        raise SyncMatchError('Override version must be integer 1.')
    for name, deck in (('old_sha256', old), ('new_sha256', new)):
        if name in overrides:
            supplied = overrides[name]
            if not isinstance(supplied, str) or not re.fullmatch('[0-9a-fA-F]{64}', supplied) or supplied.lower() != str(deck.get('sha256', '')).lower():
                raise SyncMatchError('%s does not match the inspected deck.' % name)
    mappings = overrides.get('mappings', [])
    deleted = overrides.get('deleted_old_pages', [])
    if not isinstance(mappings, list) or not isinstance(deleted, list):
        raise SyncMatchError('mappings and deleted_old_pages must be arrays.')
    result: Dict[int, List[int]] = {}
    used: Set[int] = set()
    for mapping in mappings:
        if not isinstance(mapping, dict) or set(mapping) != {'new_page', 'old_pages'}:
            raise SyncMatchError('Each override mapping requires only new_page and old_pages.')
        new_page = _page_number(mapping['new_page'], new['slide_count'], 'new_page')
        if new_page in result or not isinstance(mapping['old_pages'], list):
            raise SyncMatchError('Duplicate new_page or invalid old_pages array.')
        old_pages = [_page_number(page, old['slide_count'], 'old_pages item') for page in mapping['old_pages']]
        if len(old_pages) != len(set(old_pages)) or used.intersection(old_pages):
            raise SyncMatchError('An old page may appear in only one mapping and only once.')
        result[new_page] = old_pages
        used.update(old_pages)
    deleted_set = {_page_number(page, old['slide_count'], 'deleted_old_pages item') for page in deleted}
    if len(deleted_set) != len(deleted) or deleted_set.intersection(used):
        raise SyncMatchError('Duplicate deleted page or conflict between mapping and deletion.')
    return result, deleted_set


def _features(slides: Dict[int, Dict[str, Any]]) -> Dict[int, Dict[str, Any]]:
    line_counts: Counter = Counter()
    images: Counter = Counter()
    for slide in slides.values():
        line_counts.update(set(filter(None, (_normal(line) for line in slide.get('text', '').splitlines()))))
        images.update(set(slide.get('image_hashes', [])))
    result: Dict[int, Dict[str, Any]] = {}
    for page, slide in slides.items():
        text, title = _normal(slide.get('text', '')), _normal(slide.get('title', ''))
        lines = [_normal(line) for line in slide.get('text', '').splitlines()]
        informative = ''.join(line for line in lines if line and line_counts[line] == 1)
        # The first paragraph may be an entire long unlabelled textbox. Only
        # remove a short, recognizable title for body/merge evidence.
        body = informative
        if title and body.startswith(title) and (len(title) < 60 or slide.get('title_source') == 'placeholder'):
            body = body[len(title):]
        result[page] = {
            'text': text, 'title': title, 'informative': informative, 'body': body,
            'images': set(slide.get('image_hashes', [])),
            'distinct_images': {value for value in slide.get('image_hashes', []) if images[value] == 1},
        }
    return result


def _similarity(a: str, b: str) -> Tuple[float, float, float]:
    if not a or not b:
        return 0.0, 0.0, 0.0
    if a == b:
        return 1.0, 1.0, 1.0
    matcher = difflib.SequenceMatcher(None, a, b, autojunk=max(len(a), len(b)) > 2000)
    matches = sum(block.size for block in matcher.get_matching_blocks())
    return 2 * matches / (len(a) + len(b)), matches / len(a), matches / len(b)


def _grams(text: str, width: int = 5) -> Set[str]:
    return {text[index:index + width] for index in range(max(0, len(text) - width + 1))}


def _pair(old_slide: Dict[str, Any], new_slide: Dict[str, Any], a: Dict[str, Any], b: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    basis: List[str] = []
    same_signature = bool(old_slide.get('content_hash')) and old_slide.get('content_hash') == new_slide.get('content_hash')
    if same_signature:
        return {'old_pages': [old_slide['page']], 'score': 1.0, 'basis': ['identical_structural_content'], 'strong': True}
    score, strong = 0.0, False
    # Neither a shared title nor a logo is sufficient evidence to carry a script.
    meaningful = min(len(a['body']), len(b['body'])) >= 12 or min(len(a['informative']), len(b['informative'])) >= 60
    similarity, _, _ = _similarity(a['informative'], b['informative']) if meaningful else (0.0, 0.0, 0.0)
    if meaningful and a['text'] and a['text'] == b['text']:
        score, strong = .95, True
        basis.append('identical_full_native_text_but_structural_content_changed')
    elif meaningful and similarity >= .46:
        score = .40 + .55 * similarity
        strong = similarity >= .82
        basis.append('full_native_text_similarity:%.4f' % similarity)
    if a['title'] and a['title'] == b['title']:
        basis.append('shared_title_only_is_insufficient')
        score = max(score, .25)
    distinct_images = a['distinct_images'] & b['distinct_images']
    if distinct_images:
        basis.append('shared_nonrepeated_image_content')
        if not a['text'] and not b['text'] and a['images'] == b['images']:
            score, strong = max(score, .92), True
        elif meaningful and similarity >= .65:
            score = min(.97, score + .02)
        else:
            score = max(score, .35)
    same_id = bool(old_slide.get('slide_id')) and old_slide.get('slide_id') == new_slide.get('slide_id')
    same_part = bool(old_slide.get('part')) and old_slide.get('part') == new_slide.get('part')
    if score >= .65:
        if same_id:
            basis.append('same_slide_id_hint_only')
            score = min(.98, score + .01)
        if same_part:
            basis.append('same_part_hint_only')
            score = min(.98, score + .01)
    # Opaque screenshots have no native evidence to separate replacement from
    # editing. They remain manual candidates, never automatic ID-based matches.
    if not a['text'] and not b['text'] and a['images'] and b['images'] and not distinct_images:
        score = max(score, .20)
        basis.append('image_only_content_changed_no_ocr_correspondence_unknown')
        if same_id or same_part:
            basis.append('reused_slide_identity_is_only_a_hint')
    if not basis or not score:
        return None
    return {'old_pages': [old_slide['page']], 'score': round(score, 4), 'basis': basis, 'strong': strong}


def _merge_candidate(new_page: int, available: Iterable[int], a: Dict[int, Dict[str, Any]], b: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    target = b['body'] or b['informative']
    target_grams = _grams(target)
    if len(target) < 32 or not target_grams:
        return None
    retained: List[int] = []
    evidence: Dict[int, Set[str]] = {}
    for old_page in available:
        body = a[old_page]['body'] or a[old_page]['informative']
        if len(body) < 16:
            continue
        grams = _grams(body)
        if not grams:
            continue
        coverage = len(grams & target_grams) / len(grams)
        if coverage >= .88:
            retained.append(old_page)
            evidence[old_page] = grams & target_grams
    if not 2 <= len(retained) <= 8:
        return None
    # Every contributor must add distinct retained wording. Repeated headers,
    # nested versions of the same paragraph, and common phrases cannot create a
    # merge by themselves.
    for page in retained:
        others = set().union(*(evidence[other] for other in retained if other != page))
        unique = evidence[page] - others
        if len(unique) < 8 or len(unique) / len(evidence[page]) < .12:
            return None
    union = set().union(*(evidence[page] for page in retained))
    coverage = len(union) / len(target_grams)
    if coverage < .70:
        return None
    return {'old_pages': sorted(retained), 'score': round(min(.96, .88 + .08 * coverage), 4),
            'basis': ['multiple_old_bodies_retained', 'distinct_contribution_from_each_old_page',
                      'new_body_ngram_coverage:%.4f' % coverage, 'automatic_merge_requires_review'],
            'strong': False}


def match_decks(old: Dict[str, Any], new: Dict[str, Any], overrides: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Suggest mappings without silently resolving duplicate/competing evidence.

    old_pages is empty for ambiguous/added rows. A merge preserves explicit old
    page order and always needs review. Unassigned old pages occurring in an
    unresolved candidate are unresolved_old_pages, not deleted_pages.
    """
    old_slides, new_slides = _validate_deck(old, 'Old'), _validate_deck(new, 'New')
    forced, explicit_deleted = _overrides(overrides, old, new)
    old_features, new_features = _features(old_slides), _features(new_slides)
    rows: Dict[int, Dict[str, Any]] = {}
    used: Set[int] = set()
    warnings = ['Matching is structural/textual; visual and factual review have not been performed.',
                'Stable slide IDs and part names are hints and never sufficient by themselves.']

    def public_candidate(candidate: Dict[str, Any]) -> Dict[str, Any]:
        return {key: candidate[key] for key in ('old_pages', 'score', 'basis')}

    def make_row(new_page: int, old_pages: List[int], confidence: float, basis: List[str],
                 candidates: List[Dict[str, Any]], status: Optional[str] = None) -> Dict[str, Any]:
        current = new_slides[new_page]
        moved = bool(old_pages) and (len(old_pages) != 1 or old_pages[0] != new_page)
        old_notes = '\n\n'.join(old_slides[page].get('notes_text', '') for page in old_pages
                                if old_slides[page].get('notes_text', ''))
        notes_changed = bool(old_pages) and old_notes != current.get('notes_text', '')
        if len(old_pages) == 1:
            prior_hash = old_slides[old_pages[0]].get('notes_content_hash')
            current_hash = current.get('notes_content_hash')
            if prior_hash or current_hash:
                notes_changed = notes_changed or prior_hash != current_hash
        if status is None:
            if not old_pages:
                status = 'added'
            elif len(old_pages) > 1:
                status = 'merged'
            elif old_slides[old_pages[0]].get('content_hash') and old_slides[old_pages[0]].get('content_hash') == current.get('content_hash'):
                status = 'moved' if moved else 'unchanged'
            else:
                status = 'modified'
        return {'new_page': new_page, 'old_pages': list(old_pages), 'status': status,
                'confidence': round(confidence, 4), 'basis': list(basis),
                'candidates': [public_candidate(candidate) for candidate in candidates],
                'needs_review': status in ('modified', 'merged', 'added', 'ambiguous') or notes_changed,
                'title': current.get('title', ''), 'notes_changed': notes_changed, 'moved': moved}

    for new_page, old_pages in forced.items():
        candidate = {'old_pages': old_pages, 'score': 1.0, 'basis': ['explicit_manual_mapping']}
        rows[new_page] = make_row(new_page, old_pages, 1.0, candidate['basis'], [candidate])
        used.update(old_pages)

    # Reserve reciprocal unique exact matches before considering merges; this
    # prevents a combined-looking slide from consuming an unchanged old page
    # that has its own exact destination elsewhere.
    old_hashes: Dict[str, List[int]] = defaultdict(list)
    new_hashes: Dict[str, List[int]] = defaultdict(list)
    for page, slide in old_slides.items():
        if page not in used | explicit_deleted and slide.get('content_hash'):
            old_hashes[slide['content_hash']].append(page)
    for page, slide in new_slides.items():
        if page not in rows and slide.get('content_hash'):
            new_hashes[slide['content_hash']].append(page)
    for signature, new_pages in new_hashes.items():
        old_pages = old_hashes.get(signature, [])
        if len(old_pages) == len(new_pages) == 1:
            page = new_pages[0]
            basis = ['unique_identical_structural_content', 'notes_compared_separately']
            candidate = {'old_pages': old_pages, 'score': 1.0, 'basis': basis}
            rows[page] = make_row(page, old_pages, 1.0, basis, [candidate])
            used.update(old_pages)

    pairs: Dict[int, List[Dict[str, Any]]] = {}
    for new_page in new_slides:
        if new_page in rows:
            continue
        candidates = []
        for old_page in old_slides:
            if old_page in explicit_deleted:
                continue
            candidate = _pair(old_slides[old_page], new_slides[new_page], old_features[old_page], new_features[new_page])
            if candidate:
                if old_page in used:
                    candidate['basis'].append('old_page_already_has_another_destination')
                candidates.append(candidate)
        pairs[new_page] = sorted(candidates, key=lambda value: (-value['score'], value['old_pages']))

    merges: Dict[int, Dict[str, Any]] = {}
    for new_page in pairs:
        candidate = _merge_candidate(new_page, (page for page in old_slides if page not in used | explicit_deleted), old_features, new_features[new_page])
        if candidate:
            merges[new_page] = candidate
    merge_counts = Counter(page for candidate in merges.values() for page in candidate['old_pages'])
    for new_page, candidate in merges.items():
        conflicts = any(merge_counts[page] > 1 for page in candidate['old_pages'])
        strong_competing_destination = any(
            other_page != new_page and any(item['old_pages'][0] in candidate['old_pages'] and item['strong'] and item['score'] >= .88
                                           for item in other_candidates)
            for other_page, other_candidates in pairs.items())
        if conflicts or strong_competing_destination:
            candidate['basis'].append('competing_destinations_require_manual_mapping')
        else:
            rows[new_page] = make_row(new_page, candidate['old_pages'], candidate['score'], candidate['basis'], [candidate] + pairs[new_page])
            used.update(candidate['old_pages'])

    # Modified correspondence must be reciprocal, distinctive, and supported by
    # substantial full text or identical nonrepeated image content. It remains a
    # review item because the script is preserved rather than silently rewritten.
    best: Dict[int, Dict[str, Any]] = {}
    for new_page, candidates in pairs.items():
        if new_page in rows or new_page in merges:
            continue
        available = [candidate for candidate in candidates if candidate['old_pages'][0] not in used]
        if not available:
            continue
        first = available[0]
        second_score = available[1]['score'] if len(available) > 1 else 0.0
        if first['strong'] and first['score'] >= .88 and first['score'] - second_score >= .10:
            best[new_page] = first
    for new_page, candidate in best.items():
        old_page = candidate['old_pages'][0]
        competitors = [item['score'] for other_page, candidates in pairs.items()
                       if other_page != new_page and other_page not in rows
                       for item in candidates if item['old_pages'] == [old_page]]
        if old_page in used or (competitors and candidate['score'] - max(competitors) < .10):
            continue
        rows[new_page] = make_row(new_page, [old_page], candidate['score'], candidate['basis'], pairs[new_page])
        used.add(old_page)

    unresolved: Set[int] = set()
    for new_page, candidates in pairs.items():
        if new_page in rows:
            continue
        if new_page in merges:
            candidates = sorted([merges[new_page]] + candidates, key=lambda item: -item['score'])
        if candidates:
            rows[new_page] = make_row(new_page, [], candidates[0]['score'],
                                      ['insufficient_unique_evidence_for_automatic_correspondence'], candidates, 'ambiguous')
            unresolved.update(page for candidate in candidates for page in candidate['old_pages'] if page not in used | explicit_deleted)
        else:
            rows[new_page] = make_row(new_page, [], 0.0, ['no_supported_old_page_correspondence'], [], 'added')
    deleted = sorted((set(old_slides) - used - unresolved) | explicit_deleted)
    if any(row['status'] == 'merged' for row in rows.values()):
        warnings.append('Automatic merge candidates retain source sections and always require human review; no wording was synthesized.')
    if unresolved:
        warnings.append('Old pages with unresolved candidate destinations are not classified as deleted.')
    if any(row['notes_changed'] for row in rows.values()):
        warnings.append('Speaker notes changed on one or more mapped slides; review script sources explicitly.')
    return {'schema_version': 1, 'old_sha256': old.get('sha256'), 'new_sha256': new.get('sha256'),
            'pages': [rows[page] for page in sorted(rows)], 'deleted_pages': deleted,
            'unresolved_old_pages': sorted(unresolved), 'warnings': warnings,
            'visual_status': 'not_checked'}
