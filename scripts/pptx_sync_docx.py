#!/usr/bin/env python3
"""Loss-averse import and output of per-slide Word speaking notes.

The source OPC package is retained; output changes only ``word/document.xml``.
This keeps styles, numbering, hyperlinks, inline pictures, comments, and notes
attached to their original relationships.  Unsupported layouts fail with an
actionable error instead of being flattened into incomplete plain text.

Runtime dependency: lxml >= 4.9.  No network access or Microsoft Word required.
Rendered layout inspection is a separate, necessary final-delivery step.
"""
from __future__ import annotations

import copy
import hashlib
import io
import os
import posixpath
import re
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.parse import unquote

try:
    from lxml import etree as ET
except ImportError as exc:  # pragma: no cover - dependency diagnostics
    raise ImportError("Word synchronization requires lxml >= 4.9; install it in the selected Python runtime.") from exc

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL = "http://schemas.openxmlformats.org/package/2006/relationships"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
XML = "http://www.w3.org/XML/1998/namespace"
NS = {"w": W, "r": R, "rel": REL, "wp": WP, "a": A, "m": M}
MAX_FILE_BYTES = 100_000_000
MAX_EXPANDED_BYTES = 256_000_000
MAX_PART_BYTES = 64_000_000
MAX_XML_BYTES = 12_000_000
MAX_MEMBERS = 10_000
MAX_BLOCKS = 10_000
STATUSES = {"unchanged", "moved", "modified", "merged", "added", "ambiguous"}


class ScriptError(ValueError):
    """A source document or mapping cannot be processed without risking loss."""


@dataclass
class ScriptBlock:
    page: int
    title: str
    body_text: str
    source_hash: str
    heading_xml: bytes
    body_xml: tuple[bytes, ...]
    heading_text: str = ""
    source_xml_hash: str = ""
    source_location: str = ""


@dataclass
class ScriptDocument:
    source_path: Path
    source_sha256: str
    blocks: dict[int, ScriptBlock]
    warnings: list[str]
    preamble: str = ""
    preamble_xml: tuple[bytes, ...] = ()
    _package_bytes: bytes = field(default=b"", repr=False)
    _root_xml: bytes = field(default=b"", repr=False)
    _section_xml: bytes = field(default=b"", repr=False)


@dataclass(frozen=True)
class _Heading:
    page: int
    title: str
    number_start: int
    number_end: int
    heading_end: int
    body_start: int | None


def _qn(local: str) -> str:
    return f"{{{W}}}{local}"


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _xml(data: bytes, name: str = "XML") -> Any:
    if len(data) > MAX_XML_BYTES:
        raise ScriptError(f"XML part exceeds the {MAX_XML_BYTES:,}-byte safety limit: {name}")
    declaration_scan = data.replace(b"\x00", b"").upper()
    if b"<!DOCTYPE" in declaration_scan or b"<!ENTITY" in declaration_scan:
        raise ScriptError(f"DTD/entity declarations are unsupported: {name}")
    parser = ET.XMLParser(resolve_entities=False, no_network=True, load_dtd=False,
                          remove_blank_text=False, huge_tree=False)
    try:
        return ET.fromstring(data, parser)
    except ET.XMLSyntaxError as exc:
        raise ScriptError(f"Invalid XML in {name}: {exc}") from exc


def _serialize(element: Any) -> bytes:
    return ET.tostring(element, encoding="UTF-8", with_tail=False)


def _atom_text(node: Any) -> str | None:
    if node.tag in {_qn("t"), f"{{{M}}}t"}:
        return node.text or ""
    if node.tag == _qn("tab"):
        return "\t"
    if node.tag in {_qn("br"), _qn("cr")}:
        if node.get(_qn("type")) in {"page", "column"}:
            return ""  # Page layout is deliberately not speech prose.
        return "\n"
    if node.tag == _qn("noBreakHyphen"):
        return "\u2011"
    if node.tag == _qn("softHyphen"):
        return "\u00ad"
    return None


def _paragraph_text(element: Any) -> str:
    return "".join(text for node in element.iter()
                   if (text := _atom_text(node)) is not None)


def _element_text(element: Any) -> str:
    if element.tag == _qn("p"):
        return _paragraph_text(element)
    if element.tag == _qn("tbl"):
        return "\n".join("\t".join("\n".join(_element_text(child)
                                                 for child in cell
                                                 if child.tag in {_qn("p"), _qn("tbl")})
                                     for cell in row if cell.tag == _qn("tc"))
                         for row in element if row.tag == _qn("tr"))
    raise ScriptError(f"Unsupported body element: {ET.QName(element).localname}")


def _elements_text(elements: list[Any]) -> str:
    return "\n".join(_element_text(element) for element in elements)


_CHINESE_DIGITS = {"零": 0, "〇": 0, "一": 1, "二": 2, "两": 2, "三": 3,
                   "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
_CHINESE_UNITS = {"十": 10, "百": 100, "千": 1000}
_HEAD_RE = re.compile(
    r"^\s*(?:第\s*(?P<cn>[0-9零〇一二两三四五六七八九十百千]+)\s*页"
    r"|P\s*(?P<p>[0-9]+)|Slide\s+(?P<slide>[0-9]+))(?=$|\s|[:：、.\-—|｜])",
    flags=re.IGNORECASE,
)


def _page_number(value: str) -> int:
    if value.isascii() and value.isdigit():
        return int(value)
    if all(char in _CHINESE_DIGITS for char in value):
        return int("".join(str(_CHINESE_DIGITS[char]) for char in value))
    total = 0
    digit = 0
    last_unit = 10_000
    for char in value:
        if char in _CHINESE_DIGITS:
            digit = _CHINESE_DIGITS[char]
        else:
            unit = _CHINESE_UNITS[char]
            if unit >= last_unit:
                raise ScriptError(f"Unsupported Chinese page number: {value}")
            total += (digit or 1) * unit
            digit = 0
            last_unit = unit
    return total + digit


def _heading(text: str) -> _Heading | None:
    # A line break or an explicit double pipe separates same-paragraph prose.
    # A colon by itself is part of the heading, not a guessed prose separator.
    boundaries = [(text.find("\n"), 1), (text.find(" || "), 4)]
    boundaries = [(i, size) for i, size in boundaries if i >= 0]
    end, size = min(boundaries) if boundaries else (len(text), 0)
    line = text[:end]
    match = _HEAD_RE.match(line)
    if not match:
        return None
    group = next(group for group in ("cn", "p", "slide") if match.group(group) is not None)
    page = _page_number(match.group(group))
    if page < 1:
        raise ScriptError(f"Page headings must use positive page numbers: {line!r}")
    if page > MAX_BLOCKS:
        raise ScriptError(f"Page number exceeds the supported limit {MAX_BLOCKS}: {page}")
    title = line[match.end():].strip().lstrip(":：、.-—|｜").strip()
    return _Heading(page, title, match.start(group), match.end(group), end,
                    end + size if size else None)


def _trim_paragraph(element: Any, start: int, end: int) -> Any:
    """Slice ordinary inline text while retaining runs and hyperlink attributes."""
    allowed = {_qn(name) for name in ("p", "pPr", "r", "rPr", "t", "tab", "br", "cr",
                                     "noBreakHyphen", "softHyphen", "hyperlink", "proofErr")}
    for node in element.iter():
        if node.tag in allowed:
            continue
        if any(parent.tag in {_qn("pPr"), _qn("rPr")} for parent in node.iterancestors()):
            continue
        raise ScriptError("A heading and its prose share one paragraph containing non-text objects. "
                          "Move the page heading into its own paragraph before synchronization.")
    result = copy.deepcopy(element)
    cursor = 0
    for node in list(result.iter()):
        text = _atom_text(node)
        if text is None:
            continue
        left, right = max(start, cursor), min(end, cursor + len(text))
        if right > left:
            if node.tag == _qn("t"):
                node.text = text[left - cursor:right - cursor]
                node.set(f"{{{XML}}}space", "preserve")
        elif node.getparent() is not None:
            node.getparent().remove(node)
        cursor += len(text)
    for node in reversed(list(result.iter())):
        if node.tag in {_qn("r"), _qn("hyperlink")}:
            substantive = [child for child in node if child.tag != _qn("rPr")]
            if not substantive and node.getparent() is not None:
                node.getparent().remove(node)
    return result


def _replace_text_range(element: Any, start: int, end: int, replacement: str) -> None:
    """Replace heading characters without rebuilding its runs or relationships."""
    cursor = 0
    inserted = False
    for node in element.iter():
        text = _atom_text(node)
        if text is None:
            continue
        node_start, node_end = cursor, cursor + len(text)
        cursor = node_end
        if node.tag != _qn("t"):
            continue
        if node_end <= start and not (start == end == node_end):
            continue
        if node_start >= end and not (start == end == node_start):
            continue
        left = max(0, start - node_start)
        right = min(len(text), max(0, end - node_start))
        node.text = text[:left] + (replacement if not inserted else "") + text[right:]
        node.set(f"{{{XML}}}space", "preserve")
        inserted = True
    if not inserted:
        raise ScriptError("Could not safely update the source heading's text runs.")


def _relationship_source(name: str) -> str:
    if name == "_rels/.rels":
        return ""
    directory, filename = posixpath.split(name)
    if posixpath.basename(directory) != "_rels" or not filename.endswith(".rels"):
        raise ScriptError(f"Invalid relationship part name: {name}")
    return posixpath.join(posixpath.dirname(directory), filename[:-5])


def _target_part(source: str, target: str) -> str:
    target = unquote(target.split("#", 1)[0])
    if "\\" in target or not target:
        raise ScriptError(f"Invalid internal relationship target: {source} -> {target}")
    base = "" if target.startswith("/") else posixpath.dirname(source)
    result = posixpath.normpath(posixpath.join(base, target.lstrip("/")))
    if result == ".." or result.startswith("../") or ":" in result.split("/", 1)[0]:
        raise ScriptError(f"Relationship escapes the DOCX package: {source} -> {target}")
    return result


def _inspect_package(data: bytes) -> tuple[bytes, list[str]]:
    warnings: list[str] = []
    try:
        package = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as exc:
        raise ScriptError("Input is not a readable DOCX ZIP package. Encrypted/password-protected "
                          "Word files and legacy .doc files must first be saved as an unencrypted .docx copy.") from exc
    with package:
        infos = package.infolist()
        if len(infos) > MAX_MEMBERS:
            raise ScriptError(f"DOCX exceeds the {MAX_MEMBERS:,}-part safety limit.")
        names = [info.filename for info in infos]
        duplicates = [name for name, count in Counter(names).items() if count > 1]
        if duplicates:
            raise ScriptError(f"Duplicate ZIP member names are unsupported: {duplicates[:5]}")
        if sum(info.file_size for info in infos) > MAX_EXPANDED_BYTES:
            raise ScriptError("DOCX expanded data exceeds the 256 MB safety limit.")
        for info in infos:
            name = info.filename
            if "\\" in name or name.startswith("/") or ".." in PurePosixPath(name).parts:
                raise ScriptError(f"Unsafe ZIP member path: {name}")
            if info.flag_bits & 1:
                raise ScriptError("Encrypted ZIP members are unsupported; save an unencrypted DOCX copy.")
            if info.file_size > MAX_PART_BYTES:
                raise ScriptError(f"DOCX part exceeds the 64 MB safety limit: {name}")
            lower = name.lower()
            if lower.startswith("_xmlsignatures/") or "vbaproject" in lower:
                raise ScriptError("Digitally signed or macro-enabled Word files are unsupported. "
                                  "Save a separate unsigned, macro-free .docx copy first.")
        required = {"[Content_Types].xml", "word/document.xml", "_rels/.rels"}
        if not required.issubset(names):
            raise ScriptError("Input is not a supported transitional Word DOCX package; required parts are missing.")
        names_set = set(names)
        external_count = 0
        document_rels: dict[str, Any] = {}
        for info in infos:
            if not info.filename.endswith((".xml", ".rels")):
                continue
            root = _xml(package.read(info.filename), info.filename)
            if info.filename == "[Content_Types].xml" and any(
                "macroenabled" in element.get("ContentType", "").lower()
                or "digital-signature" in element.get("ContentType", "").lower()
                for element in root
            ):
                raise ScriptError("Digitally signed or macro-enabled Word files are unsupported. Save a separate unsigned, macro-free .docx copy first.")
            if info.filename.endswith(".rels"):
                source = _relationship_source(info.filename)
                ids: set[str] = set()
                for rel in root:
                    if "digital-signature" in rel.get("Type", "").lower():
                        raise ScriptError("Digitally signed Word files are unsupported; save a separate unsigned DOCX copy first.")
                    rel_id = rel.get("Id", "")
                    if not rel_id or rel_id in ids:
                        raise ScriptError(f"Missing or duplicate relationship ID in {info.filename}")
                    ids.add(rel_id)
                    if source == "word/document.xml":
                        document_rels[rel_id] = rel
                    if rel.get("TargetMode") == "External":
                        external_count += 1
                        if rel.get("Type", "").endswith("/image"):
                            raise ScriptError("Externally linked images are unsupported. Embed the image in a local DOCX copy first.")
                        continue
                    target = _target_part(source, rel.get("Target", ""))
                    if target not in names_set:
                        raise ScriptError(f"Missing relationship target: {source} -> {target}")
        document_data = package.read("word/document.xml")
        document = _xml(document_data, "word/document.xml")
        if document.tag != _qn("document"):
            raise ScriptError("Strict OOXML Word files are unsupported; save as the standard .docx format first.")
        for element in document.iter():
            for attr, value in element.attrib.items():
                if attr in {f"{{{R}}}id", f"{{{R}}}embed", f"{{{R}}}link"} and value not in document_rels:
                    raise ScriptError(f"Missing document relationship: {value}")
        if external_count:
            warnings.append(f"Preserved {external_count} external relationship(s) without fetching their targets.")
        if any(name.startswith(("word/header", "word/footer")) and name.endswith(".xml") for name in names):
            warnings.append("Source headers and footers are preserved verbatim; their page numbers are not parsed as slide headings. Check their fit in the rendered layouts.")
        if {"word/footnotes.xml", "word/endnotes.xml"} & names_set:
            warnings.append("Footnote and endnote parts and references are preserved from the source package.")
        return document_data, warnings


def _validate_body(body: Any) -> None:
    forbidden = {
        "txbxContent": "Text-box speech is unsupported; move it into ordinary paragraphs or independent card cells.",
        "altChunk": "Embedded/imported document chunks are unsupported; convert them to ordinary Word content first.",
        "ins": "Tracked changes are unsupported; review and accept/reject them in a separate DOCX copy first.",
        "del": "Tracked changes are unsupported; review and accept/reject them in a separate DOCX copy first.",
        "moveFrom": "Tracked move revisions are unsupported; resolve them in a separate DOCX copy first.",
        "moveTo": "Tracked move revisions are unsupported; resolve them in a separate DOCX copy first.",
        "fldSimple": "Dynamic fields in speech are unsupported; convert the relevant fields to ordinary text in a copy first.",
        "fldChar": "Dynamic fields in speech are unsupported; convert the relevant fields to ordinary text in a copy first.",
        "instrText": "Dynamic fields in speech are unsupported; convert the relevant fields to ordinary text in a copy first.",
        "sdt": "Content-controlled speech is unsupported; unwrap the control in a separate DOCX copy first.",
        "object": "Embedded OLE objects are unsupported in flowing speech output; use an inline image or ordinary text in a copy.",
        "pict": "Legacy VML pictures or WordArt are unsupported for safe reflow; convert them to standard inline pictures in a separate DOCX copy first.",
        "sym": "Legacy symbol-font characters are unsupported for exact text auditing; replace them with Unicode characters in a copy.",
        "subDoc": "Linked subdocuments are unsupported; combine their content into a separate DOCX copy first.",
    }
    for element in body.iter():
        if element.tag == f"{{{WP}}}anchor":
            raise ScriptError("Floating/page-anchored pictures are unsupported for safe reflow. Change them to inline pictures in a separate DOCX copy first.")
        if isinstance(element.tag, str) and element.tag.startswith(f"{{{W}}}"):
            local = ET.QName(element).localname
            if local in forbidden:
                raise ScriptError(forbidden[local])
            if local.endswith("PrChange") or local.startswith("moveFromRange") or local.startswith("moveToRange"):
                raise ScriptError("Tracked formatting/move revisions are unsupported; resolve them in a separate DOCX copy first.")
            if local == "sectPr" and element.getparent() is not body:
                raise ScriptError("Multiple Word sections are unsupported for safe flow. Use a single-section DOCX copy first.")
    for child in body:
        if child.tag not in {_qn("p"), _qn("tbl"), _qn("sectPr")}:
            raise ScriptError(f"Unsupported body wrapper {ET.QName(child).localname}; place speech in ordinary paragraphs or card cells.")


def _card_cells(table: Any, location: str) -> list[tuple[list[Any], str]] | None:
    """Identify an independent-cell card table; ordinary body tables stay intact."""
    headings = [paragraph for paragraph in table.iter(_qn("p")) if _heading(_paragraph_text(paragraph))]
    if not headings:
        return None
    if any(node is not table for node in table.iter(_qn("tbl"))):
        raise ScriptError(f"Nested card tables are unsupported at {location}; use one independent cell per slide.")
    if table.find(".//w:vMerge", NS) is not None or table.find(".//w:gridSpan", NS) is not None:
        raise ScriptError(f"Merged card-table cells are unsupported at {location}; unmerge them in a copy first.")
    result: list[tuple[list[Any], str]] = []
    for row_number, row in enumerate(table.findall("w:tr", NS), 1):
        for cell_number, cell in enumerate(row.findall("w:tc", NS), 1):
            where = f"{location}, row {row_number}, cell {cell_number}"
            children = [child for child in cell if child.tag != _qn("tcPr")]
            if any(child.tag != _qn("p") for child in children):
                raise ScriptError(f"Unsupported card-cell content at {where}; use ordinary paragraphs in each cell.")
            meaningful = [child for child in children if _paragraph_text(child).strip()
                          or child.find(".//w:drawing", NS) is not None]
            if not meaningful:
                continue
            if not _heading(_paragraph_text(meaningful[0])):
                raise ScriptError(f"Mixed/shared card table at {where}: every occupied cell must start with its own page heading.")
            if sum(bool(_heading(_paragraph_text(child))) for child in children) != 1:
                raise ScriptError(f"Each card cell must contain exactly one page heading at {where}; split the cards into independent cells.")
            first = children.index(meaningful[0])
            result.append((children[first:], where))
    return result


def _effective_numbering(styles_root: Any | None):
    """Resolve numId through the Word paragraph-style inheritance chain.

    A missing numId inherits; an explicit numId=0 turns numbering off.  A
    paragraph without pStyle uses the default paragraph style.  The final
    fallback is docDefaults, not a guessed style name such as "Normal".
    """
    styles: dict[str, Any] = {}
    default_style: str | None = None

    def num_id(properties: Any | None) -> str | None:
        node = properties.find("w:numPr/w:numId", NS) if properties is not None else None
        if node is None:
            return None
        value = node.get(_qn("val"), "")
        if not re.fullmatch(r"[0-9]{1,10}", value):
            raise ScriptError("Invalid automatic list numbering ID; repair the numbering in a separate source copy first.")
        return str(int(value))

    if styles_root is not None:
        for style in styles_root.findall("w:style", NS):
            if style.get(_qn("type"), "paragraph") != "paragraph":
                continue
            style_id = style.get(_qn("styleId"))
            if not style_id or style_id in styles:
                raise ScriptError("Missing or duplicate paragraph style IDs prevent safe numbering resolution.")
            styles[style_id] = style
            if style.get(_qn("default"), "0") in {"1", "true", "on"}:
                if default_style is not None:
                    raise ScriptError("Multiple default paragraph styles prevent safe numbering resolution.")
                default_style = style_id
    defaults = styles_root.find("w:docDefaults/w:pPrDefault/w:pPr", NS) if styles_root is not None else None
    default_num_id = num_id(defaults)
    cache: dict[str, str | None] = {}

    def from_style(style_id: str | None) -> str | None:
        path: list[str] = []
        seen: set[str] = set()
        current = style_id
        result = default_num_id
        while current:
            if current in cache:
                result = cache[current]
                break
            if current in seen:
                raise ScriptError("A paragraph style basedOn cycle prevents safe numbering resolution; repair the style chain in a separate copy.")
            if current not in styles:
                raise ScriptError(f"Missing paragraph style {current!r} prevents safe numbering resolution; repair the source style definitions first.")
            seen.add(current)
            path.append(current)
            style = styles[current]
            inherited = num_id(style.find("w:pPr", NS))
            if inherited is not None:
                result = inherited
                break
            parent = style.find("w:basedOn", NS)
            current = parent.get(_qn("val")) if parent is not None else None
        for visited in path:
            cache[visited] = result
        return result

    def resolve(paragraph: Any) -> str | None:
        properties = paragraph.find("w:pPr", NS)
        direct = num_id(properties)
        if direct is not None:
            return None if direct == "0" else direct
        style = properties.find("w:pStyle", NS) if properties is not None else None
        style_id = style.get(_qn("val")) if style is not None else default_style
        inherited = from_style(style_id)
        return None if inherited == "0" else inherited

    return resolve


def _validate_ranges(groups: dict[Any, list[Any]], styles_root: Any | None = None) -> None:
    bookmark_groups: dict[str, Any] = {}
    for start_name, end_name, label in (("bookmarkStart", "bookmarkEnd", "bookmark"),
                                        ("commentRangeStart", "commentRangeEnd", "comment")):
        starts: dict[str, Any] = {}
        ends: dict[str, Any] = {}
        for group, elements in groups.items():
            for element in elements:
                for node in element.iter():
                    if node.tag not in {_qn(start_name), _qn(end_name)}:
                        continue
                    target = starts if node.tag == _qn(start_name) else ends
                    ident = node.get(_qn("id"), "")
                    if ident in target:
                        raise ScriptError(f"Duplicate {label} range ID {ident}; repair the source copy first.")
                    target[ident] = group
                    if node.tag == _qn("bookmarkStart") and node.get(_qn("name")):
                        bookmark_groups[node.get(_qn("name"))] = group
        if set(starts) != set(ends):
            raise ScriptError(f"Unbalanced {label} ranges are unsupported; repair the source copy first.")
        for ident, group in starts.items():
            if ends[ident] != group:
                raise ScriptError(f"A {label} range crosses slide boundaries (ID {ident}); split/remove that range in a separate copy first.")
    for group, elements in groups.items():
        for element in elements:
            for hyperlink in element.iter(_qn("hyperlink")):
                anchor = hyperlink.get(_qn("anchor"))
                if anchor and bookmark_groups.get(anchor) != group:
                    raise ScriptError("An internal hyperlink targets a missing bookmark or another slide block. Replace that cross-slide link with ordinary text in a copy before separating the script and archive.")
    numbered: dict[str, set[Any]] = defaultdict(set)
    effective_num_id = _effective_numbering(styles_root)
    if effective_num_id(ET.Element(_qn("p"))) is not None:
        raise ScriptError("Default paragraph numbering is unsupported because generated status/placeholders would continue its counter. Convert that numbering to ordinary text in a separate copy before synchronization.")
    for group, elements in groups.items():
        if type(group) is int and elements and effective_num_id(elements[0]) is not None:
            raise ScriptError("Automatic numbering on page headings is unsupported because new headings would continue its counter. Convert heading numbering to ordinary text in a separate copy first.")
        for element in elements:
            for paragraph in element.iter(_qn("p")):
                num_id = effective_num_id(paragraph)
                if num_id is not None:
                    numbered[num_id].add(group)
    if any(len(groups_) > 1 for groups_ in numbered.values()):
        raise ScriptError("Automatic list numbering is shared across slide blocks. Restart each slide's list separately or convert its numbers to text in a copy before reordering.")


def read_script(path: Path, expected_pages: int | None = None) -> ScriptDocument:
    """Read distinct page blocks; preserve source text and source XML separately.

    Headings may be ``第27页 标题``, ``第 27 页``, ``P27``, or ``Slide 27``;
    Chinese numerals are supported.  A line break or `` || `` can explicitly
    separate heading and prose within one paragraph.  Header/footer numbers do
    not count.  Missing script pages warn; duplicate/out-of-range headings fail.
    """
    path = Path(path).resolve(strict=True)
    if not path.is_file():
        raise ScriptError(f"Not a source file: {path}")
    if expected_pages is not None and (type(expected_pages) is not int or expected_pages < 1):
        raise ScriptError("expected_pages must be a positive integer.")
    if path.stat().st_size > MAX_FILE_BYTES:
        raise ScriptError("Source DOCX exceeds the 100 MB safety limit.")
    with path.open("rb") as stream:
        data = stream.read(MAX_FILE_BYTES + 1)
    if len(data) > MAX_FILE_BYTES:
        raise ScriptError("Source DOCX exceeds the 100 MB safety limit.")
    document_xml, warnings = _inspect_package(data)
    root = _xml(document_xml, "word/document.xml")
    body = root.find("w:body", NS)
    if body is None:
        raise ScriptError("Source DOCX has no Word document body.")
    _validate_body(body)
    sections = body.findall("w:sectPr", NS)
    if len(sections) > 1:
        raise ScriptError("Multiple terminal Word section settings are unsupported.")
    section = copy.deepcopy(sections[0]) if sections else ET.Element(_qn("sectPr"))
    raw_blocks: dict[int, tuple[_Heading, Any, list[Any], str]] = {}
    preamble: list[Any] = []
    current: int | None = None
    body_after_cards = False

    def accept(elements: list[Any], location: str, isolated: bool = False) -> None:
        nonlocal current, body_after_cards
        if isolated:
            current = None
        for element in elements:
            parsed = _heading(_paragraph_text(element)) if element.tag == _qn("p") else None
            if parsed:
                if parsed.page in raw_blocks:
                    raise ScriptError(f"Duplicate page heading for page {parsed.page} at {location}; one script block per original slide is required.")
                if expected_pages is not None and parsed.page > expected_pages:
                    raise ScriptError(f"Page heading {parsed.page} at {location} is out of range for the {expected_pages}-slide original deck.")
                heading_element = copy.deepcopy(element)
                body_elements: list[Any] = []
                if parsed.body_start is not None:
                    text = _paragraph_text(element)
                    heading_element = _trim_paragraph(element, 0, parsed.heading_end)
                    body_elements.append(_trim_paragraph(element, parsed.body_start, len(text)))
                    warnings.append(f"Page {parsed.page}: separated an explicit same-paragraph heading/prose boundary while retaining text runs.")
                raw_blocks[parsed.page] = (parsed, heading_element, body_elements, location)
                current = parsed.page
                body_after_cards = False
            elif current is not None:
                raw_blocks[current][2].append(copy.deepcopy(element))
            elif body_after_cards and (_element_text(element).strip() or element.find(".//w:drawing", NS) is not None):
                raise ScriptError("Unlabelled content follows a card table. Give it a page heading or place it inside its intended card cell.")
            elif not body_after_cards:
                preamble.append(copy.deepcopy(element))
        if isolated:
            current = None
            body_after_cards = True

    for index, element in enumerate(body, 1):
        if element.tag == _qn("sectPr"):
            continue
        location = f"body item {index}"
        cards = _card_cells(element, location) if element.tag == _qn("tbl") else None
        if cards is not None:
            for elements, where in cards:
                accept(elements, where, isolated=True)
            warnings.append(f"{location}: unwrapped {len(cards)} independent card cell(s) into flowing paragraphs; original cell/table decoration is not reproduced.")
        else:
            accept([element], location)
    if not raw_blocks:
        raise ScriptError("No supported page headings were found. Add headings such as '第 1 页 标题', 'P1', or 'Slide 1' to ordinary body paragraphs or independent card cells.")
    if len(raw_blocks) > MAX_BLOCKS:
        raise ScriptError(f"Source exceeds the {MAX_BLOCKS}-block safety limit.")
    blocks: dict[int, ScriptBlock] = {}
    groups: dict[Any, list[Any]] = {"preamble": preamble}
    for page, (parsed, heading_element, elements, location) in raw_blocks.items():
        text = _elements_text(elements)
        xml_parts = tuple(_serialize(element) for element in elements)
        blocks[page] = ScriptBlock(page, parsed.title, text, _sha(text.encode("utf-8")),
                                   _serialize(heading_element), xml_parts,
                                   _paragraph_text(heading_element), _sha(b"\0".join(xml_parts)), location)
        groups[page] = [heading_element, *elements]
    styles_root = None
    with zipfile.ZipFile(io.BytesIO(data)) as package:
        rels_name = "word/_rels/document.xml.rels"
        if rels_name in package.namelist():
            for relationship in _xml(package.read(rels_name), rels_name):
                if relationship.get("Type", "").endswith("/styles"):
                    if relationship.get("TargetMode") == "External":
                        raise ScriptError("External paragraph styles prevent safe numbering resolution; embed the styles in a separate DOCX copy first.")
                    styles_part = _target_part("word/document.xml", relationship.get("Target", ""))
                    styles_root = _xml(package.read(styles_part), styles_part)
                    break
    _validate_ranges(groups, styles_root)
    if expected_pages is not None:
        missing = sorted(set(range(1, expected_pages + 1)) - set(blocks))
        if missing:
            warnings.append(f"Original deck pages without script headings: {', '.join(map(str, missing))}. Their output will require script placeholders.")
    if preamble and any(_element_text(element).strip() for element in preamble):
        warnings.append("Source content before the first page heading is preserved as an unassigned preamble; it is not attached to any slide.")
    if _sha_file(path) != _sha(data):
        raise ScriptError("Source DOCX changed while it was being read; retry against a stable copy.")
    return ScriptDocument(path, _sha(data), blocks, list(dict.fromkeys(warnings)),
                          _elements_text(preamble), tuple(_serialize(element) for element in preamble),
                          data, document_xml, _serialize(section))


def _int_pages(value: Any, label: str) -> list[int]:
    if not isinstance(value, list) or any(type(page) is not int or page < 1 for page in value):
        raise ScriptError(f"{label} must be a list of positive page integers.")
    if len(value) != len(set(value)):
        raise ScriptError(f"{label} contains duplicate page numbers.")
    return value


def _validate_plan(plan: dict, new_deck: dict | None = None) -> list[dict]:
    if not isinstance(plan, dict) or not isinstance(plan.get("pages"), list) or not plan["pages"]:
        raise ScriptError("The synchronization plan must contain a nonempty pages list.")
    entries = plan["pages"]
    seen_new: set[int] = set()
    used_old: set[int] = set()
    for entry in entries:
        if not isinstance(entry, dict):
            raise ScriptError("Every synchronization page must be an object.")
        new_page = entry.get("new_page")
        if type(new_page) is not int or new_page < 1 or new_page in seen_new:
            raise ScriptError("Synchronization plan has invalid or duplicate new_page numbers.")
        seen_new.add(new_page)
        status = entry.get("status")
        if status not in STATUSES:
            raise ScriptError(f"Unsupported mapping status for new page {new_page}: {status!r}")
        old_pages = _int_pages(entry.get("old_pages", []), f"old_pages for new page {new_page}")
        if status == "added" and old_pages:
            raise ScriptError(f"Added page {new_page} cannot consume old script pages.")
        if status in {"unchanged", "moved", "modified"} and len(old_pages) > 1:
            raise ScriptError(f"New page {new_page} consumes multiple old pages without merged status.")
        if status == "merged" and len(old_pages) < 2:
            raise ScriptError(f"Merged page {new_page} must name at least two original pages.")
        if status != "ambiguous":
            duplicate = used_old & set(old_pages)
            if duplicate:
                raise ScriptError(f"Old script pages are consumed more than once: {sorted(duplicate)}. Resolve the mapping before writing.")
            used_old.update(old_pages)
    if seen_new != set(range(1, len(entries) + 1)):
        raise ScriptError("New page numbers must cover every page from 1 without gaps.")
    if new_deck:
        count = new_deck.get("slide_count", new_deck.get("page_count"))
        if count is None and isinstance(new_deck.get("slides"), list):
            count = len(new_deck["slides"])
        if count is not None and count != len(entries):
            raise ScriptError("The synchronization plan does not cover the new deck's complete slide count.")
    deleted = _int_pages(plan.get("deleted_pages", []), "deleted_pages")
    unresolved = _int_pages(plan.get("unresolved_old_pages", []), "unresolved_old_pages")
    if set(deleted) & set(unresolved):
        raise ScriptError("The plan marks an original page as both deleted and unresolved; resolve this contradiction first.")
    if used_old & (set(deleted) | set(unresolved)):
        raise ScriptError("The plan marks a consumed original page as deleted or unresolved; resolve this contradiction first.")
    return sorted(entries, key=lambda entry: entry["new_page"])


def _add(parent: Any, local: str, **attributes: Any) -> Any:
    child = ET.SubElement(parent, _qn(local))
    for key, value in attributes.items():
        child.set(_qn(key), str(value))
    return child


def _property(parent: Any, local: str, **attributes: Any) -> Any:
    element = parent.find(f"w:{local}", NS)
    if element is None:
        element = _add(parent, local)
    for key, value in attributes.items():
        element.set(_qn(key), str(value))
    return element


def _ppr(paragraph: Any) -> Any:
    ppr = paragraph.find("w:pPr", NS)
    if ppr is None:
        ppr = ET.Element(_qn("pPr"))
        paragraph.insert(0, ppr)
    return ppr


def _rpr(run: Any) -> Any:
    rpr = run.find("w:rPr", NS)
    if rpr is None:
        rpr = ET.Element(_qn("rPr"))
        run.insert(0, rpr)
    return rpr


def _new_paragraph(text: str, role: str = "body") -> Any:
    paragraph = ET.Element(_qn("p"))
    ppr = _ppr(paragraph)
    if role == "heading":
        _add(ppr, "keepNext")
        _add(ppr, "outlineLvl", val="1")
    run = _add(paragraph, "r")
    rpr = _rpr(run)
    _add(rpr, "rFonts", ascii="Microsoft YaHei", hAnsi="Microsoft YaHei", eastAsia="微软雅黑")
    _add(rpr, "color", val="000000")
    _add(rpr, "sz", val="24" if role == "heading" else "21" if role == "marker" else "22")
    if role == "heading":
        _add(rpr, "b")
    node = _add(run, "t")
    node.set(f"{{{XML}}}space", "preserve")
    node.text = text
    return paragraph


def _new_heading(script: ScriptDocument, text: str) -> Any:
    """Give new slide headings the source heading's paragraph/run appearance."""
    paragraph = _new_paragraph(text, "heading")
    if not script.blocks:
        return paragraph
    source = _xml(next(iter(script.blocks.values())).heading_xml)
    source_ppr = source.find("w:pPr", NS)
    if source_ppr is not None:
        paragraph.remove(paragraph.find("w:pPr", NS))
        paragraph.insert(0, copy.deepcopy(source_ppr))
    source_runs = [run for run in source.iter(_qn("r")) if run.find("w:t", NS) is not None]
    if source_runs:
        source_rpr = source_runs[0].find("w:rPr", NS)
        if source_rpr is not None:
            run = paragraph.find("w:r", NS)
            run.remove(run.find("w:rPr", NS))
            run.insert(0, copy.deepcopy(source_rpr))
    return paragraph


def _new_title(entry: dict, new_deck: dict, script: ScriptDocument) -> str:
    title = entry.get("title")
    if not title and isinstance(new_deck.get("slides"), list):
        for index, slide in enumerate(new_deck["slides"], 1):
            if slide.get("page", slide.get("slide_number", index)) == entry["new_page"]:
                title = slide.get("title", "")
                break
    if not title and entry.get("old_pages"):
        block = script.blocks.get(entry["old_pages"][0])
        title = block.title if block else ""
    return str(title or "").replace("\n", " ").strip()


def _output_heading(block: ScriptBlock, new_page: int, title: str | None = None,
                    source_label: bool = False) -> Any:
    heading = _xml(block.heading_xml)
    parsed = _heading(_paragraph_text(heading))
    if parsed is None:
        raise ScriptError(f"Stored page heading became invalid for original page {block.page}.")
    if title is not None:
        # Replace the complete visible heading but keep its run containers,
        # bookmarks, comments, and formatting references in the copied XML.
        _replace_text_range(heading, 0, len(_paragraph_text(heading)), f"第 {new_page} 页" + (f" {title}" if title else ""))
    else:
        _replace_text_range(heading, parsed.number_start, parsed.number_end, str(new_page))
    if source_label:
        _replace_text_range(heading, 0, 0, "原")
    return heading


def _section(script: ScriptDocument, layout: str) -> Any:
    section = _xml(script._section_xml)
    size = _property(section, "pgSz", w=11906 if layout == "a4" else 7937,
                     h=16838 if layout == "a4" else 5669)
    if layout == "cards":
        size.set(_qn("orient"), "landscape")
    else:
        size.attrib.pop(_qn("orient"), None)
    margin = 1134 if layout == "a4" else 397
    _property(section, "pgMar", top=margin, right=margin, bottom=margin, left=margin,
              header=283 if layout == "a4" else 142, footer=283 if layout == "a4" else 142, gutter=0)
    _property(section, "cols", num=1, space=0)
    for local in ("docGrid", "pgBorders", "textDirection", "vAlign", "paperSrc", "type"):
        node = section.find(f"w:{local}", NS)
        if node is not None:
            section.remove(node)
    return section


def _fit_table(table: Any, width_twips: int) -> bool:
    grid = table.find("w:tblGrid", NS)
    columns = list(grid) if grid is not None else []
    widths = [int(column.get(_qn("w"), "0")) for column in columns]
    total = sum(widths)
    if not total or total <= width_twips:
        return False
    ratio = width_twips / total
    for column, width in zip(columns, widths):
        column.set(_qn("w"), str(max(1, round(width * ratio))))
    for cell_width in table.findall(".//w:tcPr/w:tcW", NS):
        if cell_width.get(_qn("type"), "dxa") == "dxa":
            cell_width.set(_qn("w"), str(max(1, round(int(cell_width.get(_qn("w"), "0")) * ratio))))
    properties = table.find("w:tblPr", NS)
    if properties is not None:
        _property(properties, "tblW", w=width_twips, type="dxa")
    return True


def _normalize(element: Any, layout: str, role: str, adjustments: Counter) -> None:
    """Change layout controls, never prose or emphasis in retained source runs."""
    paragraphs = [element] if element.tag == _qn("p") else list(element.iter(_qn("p")))
    for paragraph in paragraphs:
        ppr = _ppr(paragraph)
        old_break = ppr.find("w:pageBreakBefore", NS)
        if old_break is not None and old_break.get(_qn("val"), "1") not in {"0", "false", "off"}:
            adjustments["page_breaks"] += 1
        _property(ppr, "pageBreakBefore", val=0)
        _property(ppr, "keepNext", val=1 if role in {"heading", "marker"} else 0)
        _property(ppr, "keepLines", val=0)
        _property(ppr, "widowControl", val=1)
        for node in list(paragraph.iter(_qn("br"))):
            if node.get(_qn("type")) in {"page", "column"}:
                node.getparent().remove(node)
                adjustments["page_breaks"] += 1
        for node in list(paragraph.iter(_qn("lastRenderedPageBreak"))):
            node.getparent().remove(node)
        if layout == "cards":
            _property(ppr, "spacing", before=70 if role == "heading" else 0,
                      after=50 if role == "heading" else 40, line=264, lineRule="auto")
            indent = _property(ppr, "ind", left=0, right=0, firstLine=0)
            indent.attrib.pop(_qn("hanging"), None)
            tabs = ppr.find("w:tabs", NS)
            if tabs is not None:
                ppr.remove(tabs)
                adjustments["tabs"] += 1
            for run in paragraph.iter(_qn("r")):
                rpr = _rpr(run)
                fonts = _property(rpr, "rFonts", ascii="Microsoft YaHei", hAnsi="Microsoft YaHei", eastAsia="微软雅黑", cs="Microsoft YaHei")
                for attr in list(fonts.attrib):
                    if ET.QName(attr).localname.endswith("Theme"):
                        del fonts.attrib[attr]
                points2 = 24 if role == "heading" else 19 if role in {"marker", "placeholder"} else 22
                _property(rpr, "sz", val=points2)
                _property(rpr, "szCs", val=points2)
        if role == "heading":
            for run in paragraph.iter(_qn("r")):
                color = _property(_rpr(run), "color", val="000000")
                for attr in list(color.attrib):
                    if ET.QName(attr).localname != "val":
                        del color.attrib[attr]
    width_twips = 9638 if layout == "a4" else 7143
    if element.tag == _qn("tbl") and _fit_table(element, width_twips):
        adjustments["tables"] += 1
    max_width = int((17.0 if layout == "a4" else 12.6) * 360000)
    max_height = int((24.0 if layout == "a4" else 7.4) * 360000)
    for inline in element.iter(f"{{{WP}}}inline"):
        extent = inline.find("wp:extent", NS)
        if extent is None:
            continue
        width, height = int(extent.get("cx", "0")), int(extent.get("cy", "0"))
        if width <= 0 or height <= 0:
            raise ScriptError("Inline picture has invalid dimensions; repair it in the source copy.")
        ratio = min(1.0, max_width / width, max_height / height)
        if ratio < 1.0:
            new_width, new_height = round(width * ratio), round(height * ratio)
            extent.set("cx", str(new_width))
            extent.set("cy", str(new_height))
            for drawing_extent in inline.findall(".//a:xfrm/a:ext", NS):
                drawing_extent.set("cx", str(new_width))
                drawing_extent.set("cy", str(new_height))
            adjustments["pictures"] += 1


def _status_marker(entry: dict) -> str | None:
    page = entry["new_page"]
    old = "、".join(str(number) for number in entry.get("old_pages", []))
    status = entry["status"]
    markers: list[str] = []
    if status == "moved":
        markers.append(f"【页序调整：原第{old}页 → 现第{page}页】")
    elif status == "modified":
        markers.append(f"【内容变更，请更新讲稿：原第{old or '待确认'}页 → 现第{page}页】")
    elif status == "merged":
        markers.append(f"【合并页，请校对讲稿：原第{old}页 → 现第{page}页】")
    elif entry.get("needs_review") and status == "unchanged":
        markers.append("【请人工复核匹配与讲稿】")
    if entry.get("notes_changed"):
        markers.append("【PPT 备注已变更，请复核讲稿】")
    return " ".join(markers) if markers else None


def _candidates_text(entry: dict) -> str:
    values: list[str] = []
    for candidate in entry.get("candidates", []):
        if isinstance(candidate, dict) and isinstance(candidate.get("old_pages"), list):
            group = candidate["old_pages"]
            if group and all(type(page) is int and page > 0 for page in group):
                values.append(" + ".join(map(str, group)))
            continue
        page = candidate if type(candidate) is int else candidate.get("old_page", candidate.get("candidate_page", candidate.get("page"))) if isinstance(candidate, dict) else None
        if page is not None:
            values.append(str(page))
    if not values:
        values = [str(page) for page in entry.get("old_pages", [])]
    return "【候选原页：" + "、".join(dict.fromkeys(values)) + "；原讲稿另存归档，请确认后再合入】" if values else "【原讲稿另存归档，请确认对应关系后再合入】"


def _assert_source(script: ScriptDocument) -> None:
    if not script._package_bytes or _sha(script._package_bytes) != script.source_sha256:
        raise ScriptError("The retained source DOCX package/hash is inconsistent; reload the source.")
    if not script.source_path.is_file() or _sha_file(script.source_path) != script.source_sha256:
        raise ScriptError("The source DOCX changed after import; reload it before writing any output.")
    for block in script.blocks.values():
        if _sha(block.body_text.encode("utf-8")) != block.source_hash:
            raise ScriptError(f"Original body hash is inconsistent for page {block.page}; reload the source.")
        if _sha(b"\0".join(block.body_xml)) != block.source_xml_hash:
            raise ScriptError(f"Original body XML hash is inconsistent for page {block.page}; reload the source.")
        if _elements_text([_xml(element) for element in block.body_xml]) != block.body_text:
            raise ScriptError(f"Original text/XML disagree for page {block.page}; reload the source.")


def _output_root(script: ScriptDocument) -> tuple[Any, Any]:
    root = _xml(script._root_xml)
    body = root.find("w:body", NS)
    for child in list(body):
        body.remove(child)
    return root, body


def _write_package(script: ScriptDocument, root: Any, output: Path) -> None:
    output = Path(output)
    if output.resolve(strict=False) == script.source_path.resolve(strict=True):
        raise ScriptError("Output must not be the source DOCX, including a symlink alias.")
    if os.path.lexists(output):
        raise FileExistsError(f"Output already exists; choose a new filename: {output}")
    _assert_source(script)
    output.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    descriptor = os.open(output, flags, 0o600)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            with zipfile.ZipFile(io.BytesIO(script._package_bytes)) as source:
                with zipfile.ZipFile(stream, "w") as target:
                    target.comment = source.comment
                    for info in source.infolist():
                        payload = ET.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True) if info.filename == "word/document.xml" else source.read(info.filename)
                        target.writestr(info, payload)
        _assert_source(script)
    except BaseException:
        output.unlink(missing_ok=True)
        raise


def _adjustment_warnings(adjustments: Counter) -> list[str]:
    warnings = []
    if adjustments["page_breaks"]:
        warnings.append(f"Removed {adjustments['page_breaks']} explicit source page/column break control(s) for continuous flowing output; speech text was retained.")
    if adjustments["tables"]:
        warnings.append(f"Resized {adjustments['tables']} body table(s) proportionally to the printable width; inspect the rendered table layout.")
    if adjustments["pictures"]:
        warnings.append(f"Scaled {adjustments['pictures']} oversized inline picture(s) proportionally to fit the requested page size.")
    if adjustments["tabs"]:
        warnings.append(f"Removed fixed tab-stop positions from {adjustments['tabs']} card paragraph(s); tab characters and prose were retained.")
    return warnings


def write_synced_docx(script: ScriptDocument, plan: dict, new_deck: dict,
                      output: Path, layout: str = "a4", marked: bool = True) -> dict:
    """Write all new-slide slots, keeping each selected original body verbatim.

    ``cards`` means 14 x 10 cm landscape with 0.7 cm margins and compact,
    consecutive blocks; it deliberately does not force one slide per card.
    Deleted/unresolved originals are written by :func:`write_archive_docx`.
    """
    if layout not in {"a4", "cards"}:
        raise ScriptError("layout must be 'a4' or 'cards'.")
    _assert_source(script)
    entries = _validate_plan(plan, new_deck)
    root, body = _output_root(script)
    warnings = list(script.warnings)
    if layout == "cards":
        warnings.append("Card typography is normalized to Microsoft YaHei / 微软雅黑: body 11 pt, headings 12 pt, status labels 9.5 pt. Original bold/italic emphasis, text, hyperlinks, and picture relationships are retained; original font families and sizes are intentionally replaced.")
    adjustments: Counter = Counter()
    audit: list[dict] = []

    def append(element: Any, role: str = "body") -> None:
        _normalize(element, layout, role, adjustments)
        body.append(element)

    for data in script.preamble_xml:
        append(_xml(data))
    consumed: set[int] = set()
    for entry in entries:
        page, status = entry["new_page"], entry["status"]
        old_pages = entry.get("old_pages", [])
        title = _new_title(entry, new_deck, script)
        sources = [script.blocks[old] for old in old_pages if old in script.blocks] if status != "ambiguous" else []
        missing = [old for old in old_pages if old not in script.blocks] if status != "ambiguous" else []
        if len(sources) == 1 and status not in {"merged", "added", "ambiguous"}:
            append(_output_heading(sources[0], page, title if status == "modified" else None), "heading")
        else:
            append(_new_heading(script, f"第 {page} 页" + (f" {title}" if title else "")), "heading")
        if marked and (marker := _status_marker(entry)):
            append(_new_paragraph(marker, "marker"), "marker")
        if status == "added":
            append(_new_paragraph("【新增页，待补充讲稿】", "marker"), "placeholder")
        elif status == "ambiguous":
            append(_new_paragraph("【匹配待确认，待补充讲稿】", "marker"), "marker")
            append(_new_paragraph(_candidates_text(entry), "marker"), "placeholder")
        elif not sources and not old_pages:
            append(_new_paragraph("【缺少对应讲稿，待补充讲稿】", "marker"), "placeholder")
            warnings.append(f"New page {page} has no source script mapping.")
        for old in missing:
            append(_new_paragraph(f"【缺少原第{old}页讲稿，待补充讲稿】", "marker"), "placeholder")
            warnings.append(f"New page {page}: original page {old} has no source script block.")
        source_hashes: dict[str, str] = {}
        for source in sources:
            if status == "merged":
                append(_output_heading(source, source.page, source_label=True), "heading")
            elements = [_xml(data) for data in source.body_xml]
            before = _elements_text(elements)
            for element in elements:
                append(element)
            if _elements_text(elements) != before or before != source.body_text:
                raise ScriptError(f"Output would change original prose for page {source.page}; no file was written.")
            source_hashes[str(source.page)] = source.source_hash
            consumed.add(source.page)
        audit.append({"new_page": page, "old_pages": list(old_pages), "status": status,
                      "source_pages_found": [source.page for source in sources],
                      "missing_source_pages": missing, "source_hashes": source_hashes,
                      "source_xml_hashes": {str(source.page): source.source_xml_hash for source in sources},
                      "body_text_preserved": True,
                      "typography_changes": {"font_family": "Microsoft YaHei / 微软雅黑", "body_size_pt": 11, "heading_size_pt": 12, "marker_size_pt": 9.5} if layout == "cards" else {},
                      "needs_review": bool(entry.get("needs_review") or missing or status in {"added", "ambiguous", "merged", "modified"})})
    body.append(_section(script, layout))
    archived = sorted(set(script.blocks) - consumed)
    if archived:
        warnings.append("Original script pages not inserted into this synchronized document must be retained in the separate archive: " + ", ".join(map(str, archived)) + ".")
    warnings.extend(_adjustment_warnings(adjustments))
    warnings.append("Structural preservation is verified; physical page count, overflow, and typography still require rendered visual review.")
    _write_package(script, root, Path(output))
    return {"output_path": str(Path(output).resolve()), "layout": layout,
            "page_size_cm": [21.0, 29.7] if layout == "a4" else [14.0, 10.0],
            "margins_cm": [2.0] * 4 if layout == "a4" else [0.7] * 4,
            "blocks_audit": audit, "archive_required_pages": archived,
            "source_sha256": script.source_sha256, "source_unchanged": True,
            "new_page_count": len(entries), "warnings": list(dict.fromkeys(warnings))}


def write_archive_docx(script: ScriptDocument, plan: dict, output: Path) -> dict:
    """Keep every unused source block, including unlisted mapping omissions."""
    _assert_source(script)
    entries = _validate_plan(plan)
    used = {old for entry in entries if entry["status"] != "ambiguous" for old in entry.get("old_pages", [])}
    deleted = set(plan.get("deleted_pages", []))
    unresolved = set(plan.get("unresolved_old_pages", []))
    pages = sorted(set(script.blocks) - used)
    root, body = _output_root(script)
    adjustments: Counter = Counter()
    warnings = list(script.warnings)
    audit = []

    def append(element: Any, role: str = "body") -> None:
        _normalize(element, "a4", role, adjustments)
        body.append(element)

    title = _new_heading(script, "原讲稿归档")
    _property(_ppr(title), "pStyle", val="Title")
    append(title, "heading")
    if not pages:
        append(_new_paragraph("本次同步没有需要单独归档的原讲稿。"))
    for page in pages:
        block = script.blocks[page]
        category = "deleted" if page in deleted else "unresolved" if page in unresolved else "unmapped"
        label = {"deleted": "已删除页", "unresolved": "对应关系待确认", "unmapped": "未映射原页，待确认"}[category]
        append(_new_paragraph(f"【{label}：原第{page}页】", "marker"), "marker")
        append(_output_heading(block, page, source_label=True), "heading")
        elements = [_xml(data) for data in block.body_xml]
        for element in elements:
            append(element)
        if _elements_text(elements) != block.body_text:
            raise ScriptError(f"Archiving would change original prose for page {page}; no file was written.")
        audit.append({"old_page": page, "category": category, "source_hash": block.source_hash,
                      "source_xml_hash": block.source_xml_hash, "body_text_preserved": True})
        if category == "unmapped":
            warnings.append(f"Original page {page} was not consumed or explicitly categorized; retained in the archive for review.")
    for page in sorted((deleted | unresolved) - set(script.blocks)):
        append(_new_paragraph(f"【原第{page}页没有可归档的讲稿正文】", "marker"), "placeholder")
        warnings.append(f"Archive requested original page {page}, but the source script has no corresponding heading.")
    body.append(_section(script, "a4"))
    warnings.extend(_adjustment_warnings(adjustments))
    _write_package(script, root, Path(output))
    return {"output_path": str(Path(output).resolve()), "layout": "a4",
            "page_size_cm": [21.0, 29.7], "margins_cm": [2.0] * 4,
            "blocks_audit": audit, "archived_pages": pages,
            "source_sha256": script.source_sha256, "source_unchanged": True,
            "warnings": list(dict.fromkeys(warnings))}
