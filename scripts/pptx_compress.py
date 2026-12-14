#!/usr/bin/env python3
"""PPTX 图片分级压缩：保留原稿，受保护媒体及所有非图片部件原样保留。

Requires Python 3.11+ and Pillow. No OCR, AI, external link fetching, or rendering.
Exit codes: 0 size target met; 2 safe output still exceeds size target;
1 invalid input, write failure, or preservation/verification failure.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import io
import json
import math
import os
import shutil
import struct
import sys
import tempfile
import zipfile
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

# Support both a normal CLI and importlib-based unittest loading.
SCRIPT_DIR = str(Path(__file__).resolve().parent)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

TIERS = {
    "lossless": {"label": "原样媒体，ZIP 重打包", "dpi": None, "quality": None},
    "conservative": {"label": "优先保真", "dpi": 220.0, "quality": 95},
    "balanced": {"label": "均衡", "dpi": 180.0, "quality": 90},
    "compact": {"label": "体积优先的安全下限", "dpi": 150.0, "quality": 85},
}
PHOTO_DPI_FLOOR = 150.0
MAX_UNCOMPRESSED_BYTES = 2_000_000_000
MAX_MEDIA_BYTES = 256_000_000
MAX_PIXELS = 80_000_000
ROLES = {"photo", "text", "logo", "certificate", "artwork", "protected", "unknown"}


class CompressionError(ValueError):
    """A source/output that cannot be processed safely."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _hash_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _hash_member(zf: zipfile.ZipFile, info: zipfile.ZipInfo) -> str:
    digest = hashlib.sha256()
    with zf.open(info) as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _check_new_paths(source: Path, paths: list[Path]) -> None:
    seen: set[Path] = set()
    src = source.resolve(strict=True)
    for raw in paths:
        path = Path(raw).expanduser()
        # Check the original spelling, including dangling symbolic links.
        if path.exists() or path.is_symlink():
            raise CompressionError(f"输出已存在，拒绝覆盖：{path}")
        resolved = path.resolve()
        if resolved == src or resolved in seen:
            raise CompressionError(f"输入、输出和报告必须使用不同路径：{path}")
        seen.add(resolved)


def load_policy(path: Path | None) -> dict[str, Any] | None:
    if path is None:
        return None
    with path.open("r", encoding="utf-8-sig") as stream:
        policy = json.load(stream)
    _validate_policy(policy)
    return policy


def _validate_policy(policy: dict[str, Any] | None) -> None:
    if policy is None:
        return
    if not isinstance(policy, dict) or policy.get("schema_version", 1) != 1:
        raise CompressionError("策略必须是 schema_version=1 的 JSON 对象。")
    unexpected = set(policy) - {"schema_version", "media", "shapes", "input_sha256", "description", "notes"}
    if unexpected:
        raise CompressionError(f"策略含未知字段，拒绝忽略拼写错误：{sorted(unexpected)}")
    pinned_hash = policy.get("input_sha256")
    if pinned_hash is not None and (not isinstance(pinned_hash, str) or len(pinned_hash) != 64
                                    or any(c not in "0123456789abcdefABCDEF" for c in pinned_hash)):
        raise CompressionError("input_sha256 必须是完整的 64 位 SHA-256。")
    for key in ("media", "shapes"):
        mapping = policy.get(key, {})
        if not isinstance(mapping, dict):
            raise CompressionError(f"策略 {key} 必须是对象。")
        for name, role in mapping.items():
            if not isinstance(name, str) or not name or not isinstance(role, str) or role not in ROLES:
                raise CompressionError(f"无效策略：{key}.{name}={role!r}")


def _relationships_outside_occurrences(zf: zipfile.ZipFile, occurrences: list[dict]) -> set[str]:
    """Keep any media also used in notes/charts/unresolved parts unchanged."""
    import pptx_preflight as pf

    known = {(row.get("source_part"), row.get("media_part")) for row in occurrences}
    outside: set[str] = set()
    for info in zf.infolist():
        if not info.filename.endswith(".rels"):
            continue
        source = pf._source_for_rels(info.filename)
        for relation in pf._xml(zf, info.filename):
            if relation.get("TargetMode", "Internal").lower() == "external":
                continue
            if not relation.get("Type", "").endswith("/image"):
                continue
            part = pf._target_part(source, relation.get("Target", ""))
            if (source, part) not in known:
                outside.add(part)
    return outside


def _requirements(rows: list[dict], width: int, height: int, dpi: float,
                  screen_density: float) -> tuple[tuple[int, int] | None, str | None]:
    """Take the maximum requirement of EVERY use before scaling shared media."""
    needed_width = needed_height = 1.0
    minimum_scale = 0.0
    density = max(dpi, screen_density)
    for row in rows:
        if row.get("protected", True) or not row.get("geometry_known", False):
            return None, "至少一处用途受保护或显示尺寸未知"
        dw, dh = row.get("display_width_in"), row.get("display_height_in")
        crop = row.get("crop", {})
        if not isinstance(crop, dict):
            return None, "裁剪参数未知"
        try:
            l, t, r, b = (float(crop.get(k, 0.0)) for k in ("l", "t", "r", "b"))
            dw, dh = float(dw), float(dh)
            if not all(math.isfinite(v) for v in (dw, dh, l, t, r, b)):
                return None, "非有限几何参数"
        except (TypeError, ValueError):
            return None, "几何参数无效"
        if dw <= 0 or dh <= 0 or min(l, t, r, b) < 0 or l + r >= 1 or t + b >= 1:
            return None, "不支持的裁剪或非正显示尺寸"
        fx, fy = 1.0 - l - r, 1.0 - t - b
        axis_dpi = min(width * fx / dw, height * fy / dh)
        conservative = row.get("min_effective_dpi", axis_dpi)
        if not isinstance(conservative, (int, float)) or not math.isfinite(conservative) or conservative <= 0:
            return None, "保守有效分辨率不可用"
        # A non-orthogonal affine map can stretch more along a diagonal than
        # either basis axis. The detector supplies the singular-value bound.
        existing_dpi = min(axis_dpi, conservative)
        # Do not further degrade an already undersampled image.
        if existing_dpi + 1e-7 < max(PHOTO_DPI_FLOOR, screen_density):
            return None, "原图已低于照片安全下限或目标屏幕采样，不再压缩"
        needed_width = max(needed_width, dw * density / fx)
        needed_height = max(needed_height, dh * density / fy)
        minimum_scale = max(minimum_scale, density / existing_dpi)
    scale = min(1.0, max(needed_width / width, needed_height / height, minimum_scale))
    # Ceiling avoids falling under the requested resolution due to rounding.
    return (min(width, math.ceil(width * scale)), min(height, math.ceil(height * scale))), None


def _encode_photo(original: bytes, dimensions: tuple[int, int], quality: int,
                  expected_format: str) -> tuple[bytes | None, str | None]:
    from PIL import Image

    with Image.open(io.BytesIO(original)) as image:
        if image.format != expected_format or image.mode not in ("RGB", "L"):
            return None, "只压缩标准 RGB/灰度 JPEG 或 PNG，其他色彩模式保持原样"
        if getattr(image, "n_frames", 1) != 1:
            return None, "多帧图片保持原样"
        if image.width * image.height > MAX_PIXELS:
            return None, "像素数量超过压缩安全上限"
        if image.getexif().get(274, 1) not in (None, 1):
            return None, "带 EXIF 旋转的图片保持原样，需人工确认方向"
        if "transparency" in image.info:
            return None, "透明图保持原始字节"
        image.load()
        metadata = {key: image.info[key] for key in ("icc_profile", "exif", "dpi") if key in image.info}
        if image.format == "PNG":
            # Preserve text chunks too, even for a positively identified photo.
            from PIL.PngImagePlugin import PngInfo
            chunks = PngInfo()
            for key, value in getattr(image, "text", {}).items():
                chunks.add_text(key, value)
            # Pillow does not automatically round-trip these colour chunks.
            # Keep their original payloads to preserve display interpretation.
            offset = 8
            color_chunks = {b"gAMA", b"cHRM", b"sRGB", b"cICP", b"mDCV", b"cLLI", b"sBIT", b"bKGD"}
            while offset + 12 <= len(original):
                length = struct.unpack_from(">I", original, offset)[0]
                end = offset + 12 + length
                if end > len(original):
                    raise CompressionError("PNG 块长度无效。")
                kind = original[offset + 4:offset + 8]
                if kind in color_chunks:
                    chunks.add(kind, original[offset + 8:offset + 8 + length])
                offset = end
                if kind == b"IEND":
                    break
            metadata["pnginfo"] = chunks
        if image.size != dimensions:
            result = image.resize(dimensions, resample=Image.Resampling.LANCZOS)
        else:
            result = image.copy()
        dest = io.BytesIO()
        if expected_format == "JPEG":
            result.save(dest, format="JPEG", quality=quality, subsampling=0,
                        optimize=True, progressive=False, **metadata)
        else:
            result.save(dest, format="PNG", optimize=True, compress_level=9, **metadata)
    encoded = dest.getvalue()
    if len(encoded) >= len(original):
        return None, "重编码未减小媒体体积，沿用原始字节"
    with Image.open(io.BytesIO(encoded)) as check:
        check.load()
        if check.format != expected_format or check.size != dimensions:
            raise CompressionError("压缩媒体回读校验失败。")
    return encoded, None


def _write_candidate(source: Path, destination: Path, quality_report: dict,
                     tier: str, screen_density: float) -> list[dict]:
    rows_by_part: dict[str, list[dict]] = defaultdict(list)
    for row in quality_report.get("occurrences", []):
        if row.get("media_part"):
            rows_by_part[row["media_part"]].append(row)
    changes: list[dict] = []
    spec = TIERS[tier]
    with zipfile.ZipFile(source) as src, zipfile.ZipFile(destination, "x", zipfile.ZIP_DEFLATED,
                                                       compresslevel=9, allowZip64=True) as out:
        outside = _relationships_outside_occurrences(src, quality_report.get("occurrences", []))
        out.comment = src.comment
        for info in src.infolist():
            part = info.filename
            media = quality_report.get("media", {}).get(part)
            replacement: bytes | None = None
            dimensions = None
            reason = None
            original: bytes | None = None
            if media is not None:
                rows = rows_by_part.get(part, [])
                if tier == "lossless":
                    reason = "原样媒体，仅重打包 ZIP"
                elif media.get("protected", True) or not media.get("compression_safe", False):
                    reason = "受保护、用途未知或解析不完整的媒体保持原样"
                elif not rows or part in outside:
                    reason = "存在未覆盖用途，保持原样"
                elif info.file_size > MAX_MEDIA_BYTES:
                    reason = "媒体文件超过压缩安全上限"
                else:
                    fmt = str(media.get("format", "")).upper()
                    extension = Path(part).suffix.lower()
                    allowed = (fmt == "JPEG" and extension in (".jpg", ".jpeg")) or (fmt == "PNG" and extension == ".png")
                    if not allowed:
                        reason = "非标准 JPEG/PNG 或后缀不匹配，保持原样"
                    else:
                        width = media.get("width_px")
                        height = media.get("height_px")
                        if not isinstance(width, int) or not isinstance(height, int) or min(width, height) <= 0:
                            reason = "真实像素尺寸不可用"
                        else:
                            dimensions, reason = _requirements(rows, width, height, spec["dpi"], screen_density)
                            if dimensions is not None:
                                original = src.read(info)
                                replacement, reason = _encode_photo(original, dimensions, spec["quality"], fmt)
                record = {
                    "media_part": part,
                    "changed": replacement is not None,
                    "protected": media.get("protected", True),
                    "pages": sorted({r.get("page") for r in rows if isinstance(r.get("page"), int)}),
                    "before_bytes": info.file_size,
                    "after_bytes": len(replacement) if replacement is not None else info.file_size,
                    "before_px": [media.get("width_px"), media.get("height_px")],
                    "after_px": list(dimensions) if replacement is not None else [media.get("width_px"), media.get("height_px")],
                    "before_sha256": media.get("sha256"),
                    "after_sha256": _hash_bytes(replacement) if replacement is not None else media.get("sha256"),
                    "reason": reason if replacement is None else "照片按所有用途的最大需求压缩，未放大像素",
                    "encoding": None if replacement is None else {"format": media["format"], "jpeg_quality": spec["quality"] if str(media["format"]).upper() == "JPEG" else None,
                                                                  "jpeg_subsampling": "4:4:4" if str(media["format"]).upper() == "JPEG" else None},
                }
                changes.append(record)
            entry = copy.copy(info)
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry._compresslevel = 9
            if replacement is not None:
                out.writestr(entry, replacement)
            else:
                # Stream even non-image payloads; don't load a video or OLE file into RAM.
                with src.open(info) as reader, out.open(entry, "w", force_zip64=info.file_size >= 2**31) as writer:
                    shutil.copyfileobj(reader, writer, length=1024 * 1024)
    return changes


def verify_preservation(source: Path, candidate: Path, changed_parts: set[str], protected_parts: set[str]) -> dict:
    from PIL import Image

    if changed_parts & protected_parts:
        raise CompressionError("内部保护冲突：受保护图片出现在修改列表。")
    with zipfile.ZipFile(source) as before, zipfile.ZipFile(candidate) as after:
        before_names = before.namelist()
        if before_names != after.namelist():
            raise CompressionError("压缩后成员名称或顺序发生变化。")
        if after.testzip() is not None:
            raise CompressionError("压缩后 ZIP CRC 校验失败。")
        unchanged_hashes: dict[str, str] = {}
        for info in before.infolist():
            if info.filename in changed_parts:
                with Image.open(io.BytesIO(after.read(info.filename))) as image:
                    image.load()
                continue
            digest = _hash_member(before, info)
            if digest != _hash_member(after, after.getinfo(info.filename)):
                raise CompressionError(f"本应原样保留的部件改变了：{info.filename}")
            unchanged_hashes[info.filename] = digest
        missing_protected = protected_parts - set(before_names)
        if missing_protected:
            raise CompressionError(f"保护清单指向缺失媒体：{sorted(missing_protected)}")
    return {
        "zip_crc": "passed",
        "member_names_and_order": "unchanged",
        "unchanged_part_count": len(unchanged_hashes),
        "nonmodified_part_bytes": "sha256_identical",
        "protected_media_count": len(protected_parts),
        "protected_media_bytes": "sha256_identical",
        "protected_sha256": {p: unchanged_hashes[p] for p in sorted(protected_parts)},
        "visual_status": "not_checked",
    }


def _exclusive_copy(source: Path, destination: Path) -> None:
    """O_EXCL creation protects existing files, symlinks, and hardlinks."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    created = False
    try:
        with destination.open("xb") as out:
            created = True
            with source.open("rb") as src:
                shutil.copyfileobj(src, out, length=1024 * 1024)
            out.flush()
            os.fsync(out.fileno())
    except BaseException:
        if created:
            destination.unlink(missing_ok=True)
        raise


def compress_pptx(source: str | Path, output: str | Path, *, policy: dict | None = None,
                  max_mb: float = 50.0, tier: str = "auto", screen_px: tuple[int, int] = (1920, 1080)) -> dict:
    """Create a separate verified copy; return an honest, machine-readable result.

    If no safe tier reaches the target, write the smallest safe candidate and
    return status='target_unmet'. The caller must not label that output compliant.
    Each tier reads the original media; there is no cumulative recompression.
    """
    import pptx_preflight as pf
    import pptx_image_quality as iq

    source = Path(source).expanduser().resolve(strict=True)
    output = Path(output).expanduser()
    if not source.is_file():
        raise CompressionError("输入必须是文件。")
    if output.suffix.lower() != ".pptx":
        raise CompressionError("压缩输出必须以 .pptx 结尾。")
    if not math.isfinite(max_mb) or max_mb <= 0:
        raise CompressionError("--max-mb 必须是有限正数。")
    limit = int(max_mb * 1_000_000)
    if limit < 1:
        raise CompressionError("目标体积不能小于 1 字节。")
    if tier not in (*TIERS, "auto"):
        raise CompressionError(f"未知压缩级别：{tier}")
    if len(screen_px) != 2 or any(type(p) is not int or p <= 0 or p > 32768 for p in screen_px):
        raise CompressionError("目标屏幕尺寸必须是 1—32768 的两个正整数。")
    _validate_policy(policy)
    _check_new_paths(source, [output])
    source_hash = sha256_file(source)
    source_size = source.stat().st_size
    with zipfile.ZipFile(source) as check:
        if sum(i.file_size for i in check.infolist()) > MAX_UNCOMPRESSED_BYTES:
            raise CompressionError("解包总体积超过 2 GB 安全上限。")
        if any(n.startswith("_xmlsignatures/") for n in check.namelist()):
            raise CompressionError("含数字签名的 PPTX 不自动修改，请先另存未签名工作副本。")
    structure = pf.inspect_pptx(source, deep_crc=True)
    if structure["errors"]:
        raise CompressionError("原稿有结构错误，停止压缩：" + "; ".join(structure["errors"][:5]))
    quality = iq.inspect_images(source, target_dpi=150.0, protected_dpi=220.0,
                                screen_px=screen_px, policy=policy)
    media = quality.get("media", {})
    protected = {part for part, item in media.items() if item.get("protected", True) or not item.get("compression_safe", False)}
    slide_width = structure["slide_size_emu"]["width"] / 914400.0
    slide_height = structure["slide_size_emu"]["height"] / 914400.0
    # The full slide is aspect-fitted into the viewport, with letterboxing.
    screen_density = min(screen_px[0] / slide_width, screen_px[1] / slide_height)
    stages: list[dict] = []
    result: dict[str, Any] = {
        "schema_version": 1,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_path": str(source),
        "output_path": str(output.resolve()),
        "source_sha256": source_hash,
        "source_size_bytes": source_size,
        "limit_bytes": limit,
        "max_mb_decimal": max_mb,
        "screen_px": list(screen_px),
        "screen_fit": "aspect_fit_letterbox",
        "requested_tier": tier,
        "policy": policy or {"schema_version": 1, "media": {}, "shapes": {}},
        "stages": stages,
        "visual_status": "not_checked",
        "limitations": [
            "有效像素及 PPI 达标不证明照片对焦、文字可辨、人脸真实或色彩正确。",
            "工具不执行 OCR、AI 修复或插值放大，不删除页面、图片、裁剪外像素或媒体。",
            "文字、校徽、证书、艺术字、透明图、向量及未知用途默认保护；保护媒体原始字节保持一致。",
            "PNG 照片保留 PNG 格式，JPEG 照片保留 JPEG 格式；不把文字与照片扁平化。",
            "照片重编码有损，JPEG 4:4:4 仍不能保证主观观感不变，须逐页检查关键区域。",
            "某些文件在保护要求下无法达到 50 MB；target_unmet 不能视为验收通过。",
        ],
    }
    # Candidate files are isolated and removed whether a tier succeeds or fails.
    with tempfile.TemporaryDirectory(prefix="pptx-compress-") as work:
        best_path, best_size, best_tier = source, source_size, "original_copy"
        best_changes: list[dict] = []
        if tier == "auto" and source_size <= limit:
            stages.append({"tier": "original_copy", "size_bytes": source_size, "target_met": True,
                           "changed_media_count": 0, "note": "原稿已满足体积限制，保留媒体与整个文件字节。"})
        else:
            for label in (list(TIERS) if tier == "auto" else [tier]):
                candidate = Path(work) / (label + ".pptx")
                changes = _write_candidate(source, candidate, quality, label, screen_density)
                current_size = candidate.stat().st_size
                changed_parts = {c["media_part"] for c in changes if c["changed"]}
                verify_preservation(source, candidate, changed_parts, protected)
                stages.append({"tier": label, "label": TIERS[label]["label"], "size_bytes": current_size,
                               "target_met": current_size <= limit,
                               "changed_media_count": len(changed_parts),
                               "photo_dpi": TIERS[label]["dpi"], "jpeg_quality": TIERS[label]["quality"]})
                if current_size < best_size:
                    best_path, best_size, best_tier, best_changes = candidate, current_size, label, changes
                if current_size <= limit and tier == "auto":
                    # Earliest passing stage has the greatest fidelity.
                    best_path, best_size, best_tier, best_changes = candidate, current_size, label, changes
                    break
        changed = {c["media_part"] for c in best_changes if c["changed"]}
        verification = verify_preservation(source, best_path, changed, protected)
        output_policy = {k: v for k, v in (policy or {}).items() if k != "input_sha256"}
        after_quality = iq.inspect_images(best_path, target_dpi=150.0, protected_dpi=220.0,
                                           screen_px=screen_px, policy=output_policy)
        if changed:
            before_rows = quality.get("occurrences", [])
            after_rows = after_quality.get("occurrences", [])
            if len(before_rows) != len(after_rows):
                raise CompressionError("压缩前后图片使用次数不一致。")
            tier_density = max(TIERS[best_tier]["dpi"], screen_density)
            for before_row, after_row in zip(before_rows, after_rows):
                if before_row.get("media_part") not in changed:
                    continue
                keys = ("page", "source_part", "shape_id", "media_part", "kind")
                if any(before_row.get(k) != after_row.get(k) for k in keys):
                    raise CompressionError("压缩前后图片使用位置不一致。")
                original_dpi = before_row.get("min_effective_dpi")
                final_dpi = after_row.get("min_effective_dpi")
                if not isinstance(original_dpi, (int, float)) or not isinstance(final_dpi, (int, float)):
                    raise CompressionError("压缩后有效分辨率无法复核。")
                if final_dpi + 0.02 < min(original_dpi, tier_density):
                    raise CompressionError("压缩后保守有效分辨率低于所选档位或原有下限。")
            verification["modified_uses_resolution"] = "verified_with_conservative_affine_ppi"
        if sha256_file(source) != source_hash:
            raise CompressionError("读取期间原稿发生变化，未写出最终文件。")
        result.update({
            "status": "target_met" if best_size <= limit else "target_unmet",
            "target_met": best_size <= limit,
            "selected_tier": best_tier,
            "output_size_bytes": best_size,
            "saved_bytes": source_size - best_size,
            "saved_percent": round(100 * (source_size - best_size) / source_size, 3),
            "changed_media_count": len(changed),
            "changes": best_changes,
            "protected_media_count": len(protected),
            "protected_media_total_bytes": sum(media[p].get("bytes", 0) for p in protected),
            "verification": verification,
            "source_quality_summary": quality.get("summary", {}),
            "output_quality_summary": after_quality.get("summary", {}),
            "output_occurrences": after_quality.get("occurrences", []),
        })
        _exclusive_copy(best_path, output)
    output_hash = sha256_file(output)
    result["output_sha256"] = output_hash
    result["input_unchanged"] = sha256_file(source) == source_hash
    if not result["input_unchanged"]:
        raise CompressionError("写出过程中原稿发生变化，请使用稳定的输入重试。")
    if not result["target_met"]:
        result["next_steps"] = [
            "已输出最小安全候选，仍超过指定字节上限，不能提交为达标版。",
            "根据逐页报告确认哪些未知素材确实为照片，再在策略文件中标记 photo。",
            "检查视频、音频、OLE 附件和重复素材占用；工具不会擅自删除这些部件。",
            "对大体积证书/艺术字使用更合适的原始素材，或经本人确认后拆分文件。",
        ]
    return result


def markdown_report(report: dict) -> str:
    def cell(value: Any) -> str:
        return str(value).replace("|", "\\|").replace("\n", " ").replace("\r", " ")

    met = report["target_met"]
    lines = [
        "# PPT 高清图片分级压缩报告", "",
        f"**体积结论：{'已达到指定上限' if met else '仍超限，不能作为达标版本提交'}**", "",
        f"- 原稿：`{cell(report['source_path'])}`",
        f"- 新稿：`{cell(report['output_path'])}`",
        f"- 原大小：{report['source_size_bytes']:,} 字节（{report['source_size_bytes']/1_000_000:.3f} MB）",
        f"- 新大小：{report['output_size_bytes']:,} 字节（{report['output_size_bytes']/1_000_000:.3f} MB）",
        f"- 上限：{report['limit_bytes']:,} 字节；1 MB = 1,000,000 字节",
        f"- 采用级别：`{report['selected_tier']}`，节省 {report['saved_percent']:.3f}%",
        f"- 已修改照片：{report['changed_media_count']}；严格保留媒体：{report['protected_media_count']}",
        f"- 原稿 SHA-256：`{report['source_sha256']}`",
        f"- 新稿 SHA-256：`{report['output_sha256']}`",
        f"- 原稿未改变：{'是' if report['input_unchanged'] else '否'}", "",
        "## 逐级结果", "",
        "| 级别 | 实际字节数 | MB（十进制） | 修改媒体数 | 体积达标 |",
        "|---|---:|---:|---:|---|",
    ]
    for row in report["stages"]:
        lines.append(f"| {cell(row['tier'])} | {row['size_bytes']:,} | {row['size_bytes']/1_000_000:.3f} | {row['changed_media_count']} | {'是' if row['target_met'] else '否'} |")
    lines += ["", "## 媒体处理记录", "",
              "| 媒体 | 页码 | 原像素 → 新像素 | 原字节 → 新字节 | 处理原因 |", "|---|---|---|---:|---|"]
    for row in report["changes"]:
        before = "×".join(str(n) for n in row["before_px"])
        after = "×".join(str(n) for n in row["after_px"])
        lines.append(f"| {cell(row['media_part'])} | {cell(row['pages'])} | {before} → {after} | {row['before_bytes']:,} → {row['after_bytes']:,} | {cell(row['reason'])} |")
    if not report["changes"]:
        lines += ["| 原样复制 | 全部 | 不变 | 不变 | 原稿已达标或没有更小的安全候选 |"]
    verify = report["verification"]
    lines += ["", "## 保留性验证", "",
              f"- ZIP CRC：{verify['zip_crc']}；部件名称及顺序不变。",
              f"- {verify['unchanged_part_count']} 个未修改部件的解包字节 SHA-256 一致。",
              f"- {verify['protected_media_count']} 个受保护媒体原始字节 SHA-256 一致。",
              "- 所有非修改部件（包括文本、母版、版式、关系、图表、备注等）逐一校验，不重存 XML。", "",
              "## 视觉检查边界", "", "**本工具未执行 PowerPoint 渲染或目视检查。**", ""]
    lines.extend(f"- {text}" for text in report["limitations"])
    if not met:
        lines += ["", "## 下一步", ""] + [f"- {text}" for text in report["next_steps"]]
    return "\n".join(lines) + "\n"


def _screen(value: str) -> tuple[int, int]:
    try:
        parts = tuple(int(x) for x in value.lower().replace("×", "x").split("x"))
    except ValueError as exc:
        raise argparse.ArgumentTypeError("屏幕尺寸示例：1920x1080") from exc
    if len(parts) != 2 or any(p <= 0 or p > 32768 for p in parts):
        raise argparse.ArgumentTypeError("屏幕尺寸示例：1920x1080；每边不超过32768")
    return parts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pptx", type=Path)
    parser.add_argument("--output", type=Path, required=True, help="新文件；拒绝覆盖任何已有文件。")
    parser.add_argument("--policy", type=Path, help="JSON：media/shapes 显式用途；photo 不能取消保护关键词。")
    parser.add_argument("--max-mb", type=float, default=50.0, help="十进制 MB，默认上限为50,000,000字节。")
    parser.add_argument("--tier", choices=["auto", *TIERS], default="auto")
    parser.add_argument("--screen", type=_screen, default=(1920, 1080), help="完整页面适配的目标屏幕，例如3840x2160。")
    parser.add_argument("--report", type=Path, required=True, help="新 JSON 报告。")
    parser.add_argument("--markdown", type=Path, help="可选的新中文 Markdown 报告。")
    args = parser.parse_args(argv)
    try:
        source = args.pptx.expanduser().resolve(strict=True)
        outputs = [args.output, args.report] + ([args.markdown] if args.markdown else [])
        _check_new_paths(source, outputs)
        if args.report.suffix.lower() != ".json":
            raise CompressionError("--report 必须以 .json 结尾。")
        if args.markdown and args.markdown.suffix.lower() not in (".md", ".markdown"):
            raise CompressionError("--markdown 必须以 .md 或 .markdown 结尾。")
        if args.policy and any(p.resolve() == args.policy.resolve() for p in outputs):
            raise CompressionError("输出路径不能覆盖策略文件。")
        report = compress_pptx(source, args.output, policy=load_policy(args.policy), max_mb=args.max_mb,
                               tier=args.tier, screen_px=args.screen)
        for dest, text in [(args.report, json.dumps(report, ensure_ascii=False, indent=2) + "\n"),
                           *(([(args.markdown, markdown_report(report))]) if args.markdown else [])]:
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("x", encoding="utf-8") as stream:
                stream.write(text)
        print(json.dumps({"status": report["status"], "output": report["output_path"],
                          "output_size_bytes": report["output_size_bytes"], "limit_bytes": report["limit_bytes"],
                          "selected_tier": report["selected_tier"], "changed_media_count": report["changed_media_count"],
                          "input_unchanged": report["input_unchanged"], "visual_status": "not_checked"}, ensure_ascii=False))
        return 0 if report["target_met"] else 2
    except (OSError, ValueError, zipfile.BadZipFile, RuntimeError, KeyError, ImportError) as exc:
        print(f"压缩失败：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
