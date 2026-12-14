#!/usr/bin/env python3
"""PPT 与逐页 Word 汇报稿同步。输入只读，结果仅写入全新目录。

Python 3.9+；Word 处理依赖 lxml>=4.9。分析 PPT 本身仅用标准库。
退出码：0 已生成且无内容待复核项；2 已生成待复核稿或仅分析结果；
1 输入、参数或执行失败。任何退出码都不代表视觉排版已经检查。
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import re
import sys
import traceback
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from pptx_sync_match import inspect_deck, match_decks

VERSION = "1.1.0"
STATUS_ZH = {
    "unchanged": "内容未改", "moved": "页序变化", "modified": "内容变化",
    "merged": "合并页面", "added": "新增页面", "ambiguous": "对应待确认",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"映射文件含重复 JSON 键：{key}")
        result[key] = value
    return result


def read_mapping(path: Path) -> Dict[str, Any]:
    if path.stat().st_size > 4_000_000:
        raise ValueError("映射文件超过 4 MB，请检查文件是否正确。")
    with path.open("r", encoding="utf-8-sig") as source:
        result = json.load(source, object_pairs_hook=_unique_keys,
                           parse_constant=lambda value: (_ for _ in ()).throw(
                               ValueError(f"不接受非有限数字：{value}")))
    if not isinstance(result, dict):
        raise ValueError("映射文件最外层必须是 JSON 对象。")
    return result


def _write_json(path: Path, data: Any) -> None:
    with path.open("x", encoding="utf-8") as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")


def _write_text(path: Path, text: str) -> None:
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(text)


def _md(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\r", "").replace("\n", " / ")


def _join_pages(pages: List[int]) -> str:
    return "、".join(map(str, pages)) if pages else "—"


def _warning_zh(warning: str) -> str:
    """Human report is Chinese; machine JSON retains the component diagnostics."""
    exact = {
        "Matching is structural/textual; visual and factual review have not been performed.":
            "已完成结构与文本对应分析，尚未进行视觉及事实核验。",
        "Stable slide IDs and part names are hints and never sufficient by themselves.":
            "slide编号和内部文件名仅作线索，不能单独决定页面对应。",
        "Automatic merge candidates retain source sections and always require human review; no wording was synthesized.":
            "合并页保留各来源段落，仍需人工核对衔接；没有合成或改写措辞。",
        "Old pages with unresolved candidate destinations are not classified as deleted.":
            "仍有可能对应新版的旧页列为待确认，没有直接判成删除页。",
        "Speaker notes changed on one or more mapped slides; review script sources explicitly.":
            "部分页面的演讲者备注已经变化，请另行检查原讲稿是否需要修改。",
        "Source headers and footers are preserved verbatim; their page numbers are not parsed as slide headings. Check their fit in the rendered layouts.":
            "保留原页眉页脚；其中页码不当作PPT页码更新。请检查新纸张上的位置。",
        "Footnote and endnote parts and references are preserved from the source package.":
            "保留原文档的脚注、尾注文件及引用。",
        "Source content before the first page heading is preserved as an unassigned preamble; it is not attached to any slide.":
            "第一个逐页标题之前的内容保留为文前说明，未分配给某一张PPT。",
        "Structural preservation is verified; physical page count, overflow, and typography still require rendered visual review.":
            "已检查正文复制一致性；实际纸张页数、溢出和字体效果仍需渲染检查。",
    }
    if warning in exact:
        return exact[warning]
    rules = [
        (r"Original script pages not inserted into this synchronized document must be retained in the separate archive: (.+)\.",
         lambda m: f"旧第{m[1]}页讲稿未放入同步正文，已安排独立归档。"),
        (r"Removed (\d+) explicit source page/column break control\(s\) for continuous flowing output; speech text was retained\.",
         lambda m: f"为连续排版移除了{m[1]}处原分页或分栏控制，讲稿正文保留。"),
        (r"Resized (\d+) body table\(s\) proportionally to the printable width; inspect the rendered table layout\.",
         lambda m: f"按可打印宽度等比例调整了{m[1]}个正文表格，请检查实际排版。"),
        (r"Scaled (\d+) oversized inline picture\(s\) proportionally to fit the requested page size\.",
         lambda m: f"等比例缩小了{m[1]}张过大的行内图片，以适应所选纸张。"),
        (r"Removed fixed tab-stop positions from (\d+) card paragraph\(s\); tab characters and prose were retained\.",
         lambda m: f"调整了{m[1]}个手卡段落的固定制表位置，制表字符和原文保留。"),
        (r"Preserved (\d+) external relationship\(s\) without fetching their targets\.",
         lambda m: f"保留{m[1]}个外部链接，没有联网读取其目标内容。"),
        (r"Original deck pages without script headings: (.+)\. Their output will require script placeholders\.",
         lambda m: f"旧Word缺少第{m[1]}页标题及对应讲稿，需要补稿。"),
        (r"Page (\d+): separated an explicit same-paragraph heading/prose boundary while retaining text runs\.",
         lambda m: f"旧第{m[1]}页标题与正文同段，已按明确分隔拆开并保留文字格式。"),
        (r"(.+): unwrapped (\d+) independent card cell\(s\) into flowing paragraphs; original cell/table decoration is not reproduced\.",
         lambda m: f"将{m[2]}个独立手卡单元格转为连续段落；不复刻原表格边框和装饰。"),
        (r"New page (\d+): original page (\d+) has no source script block\.",
         lambda m: f"新第{m[1]}页对应旧第{m[2]}页，但旧Word没有该讲稿块。"),
        (r"New page (\d+) has no source script mapping\.",
         lambda m: f"新第{m[1]}页没有对应原讲稿。"),
        (r"Archive requested original page (\d+), but the source script has no corresponding heading\.",
         lambda m: f"旧第{m[1]}页需要归档，但Word没有对应标题及讲稿。"),
        (r"Original page (\d+) was not consumed or explicitly categorized; retained in the archive for review\.",
         lambda m: f"旧第{m[1]}页尚未分配或归类，已保留在归档中供核对。"),
    ]
    if warning.startswith("Card typography is normalized"):
        return "手卡使用微软雅黑：正文11磅、页标题12磅、状态提示9.5磅；保留原文、加粗、斜体、链接和图片引用，原字号及字体按手卡规格调整。"
    if warning.startswith("External relationship was not fetched:"):
        return "PPT含外部链接，未联网读取或验证其内容。"
    for pattern, replacement in rules:
        match = re.fullmatch(pattern, warning)
        if match:
            return replacement(match)
    return warning


def _script_metadata(script) -> Dict[str, Any]:
    if script is None:
        return {"provided": False}
    return {
        "provided": True,
        "source_path": str(script.source_path),
        "source_sha256": script.source_sha256,
        "blocks": [
            {"old_page": page, "title": block.title, "body_sha256": block.source_hash,
             "body_text": block.body_text, "body_characters": len(block.body_text)}
            for page, block in sorted(script.blocks.items())
        ],
        "warnings": script.warnings,
    }


def _review_template(plan: Dict[str, Any], old: Dict[str, Any],
                     new: Dict[str, Any]) -> Dict[str, Any]:
    # Ambiguous rows are deliberately absent: [] is an explicit NEW decision,
    # never a synonym for "please guess". Candidate choices remain in matching.json.
    return {
        "version": 1,
        "old_sha256": old["sha256"],
        "new_sha256": new["sha256"],
        "mappings": [
            {"new_page": row["new_page"], "old_pages": row["old_pages"]}
            for row in plan["pages"] if row["status"] != "ambiguous"
        ],
        "deleted_old_pages": list(plan.get("deleted_pages", [])),
    }


def _text_diff(old: Dict[str, Any], new: Dict[str, Any], plan: Dict[str, Any]) -> str:
    old_by_page = {s["page"]: s for s in old["slides"]}
    new_by_page = {s["page"]: s for s in new["slides"]}
    lines = ["# PPT 全文与备注变化", "",
             "本文件显示结构中读取到的完整文字差异，不把新增 PPT 内容自动写成讲稿。",
             "图片内部文字没有 OCR；图像差异请结合页面预览检查。", ""]
    for row in plan["pages"]:
        if row["status"] in ("unchanged", "moved") and not row.get("notes_changed"):
            continue
        new_slide = new_by_page[row["new_page"]]
        lines.extend([f"## 新第{row['new_page']}页 {_md(row.get('title', ''))}", "",
                      f"状态：{STATUS_ZH.get(row['status'], row['status'])}；旧页：{_join_pages(row['old_pages'])}。", ""])
        if row["status"] == "ambiguous":
            lines.extend(["页面对应尚未确定。请先在 matching.json 中查看候选，再编辑 mapping_review.json。", ""])
        for field, label in (("text", "页面文本"), ("notes_text", "演讲者备注")):
            before = "\n".join(old_by_page[p].get(field, "") for p in row["old_pages"])
            after = new_slide.get(field, "")
            if before == after:
                continue
            lines.extend([f"### {label}", ""])
            diff = "\n".join(difflib.unified_diff(before.splitlines(), after.splitlines(),
                                                  fromfile="旧稿", tofile="新稿", lineterm=""))
            # Indentation avoids a slide containing ``` closing our report code fence.
            lines.extend(["    " + line for line in diff.splitlines()])
            lines.append("")
    return "\n".join(lines) + "\n"


def _report(result: Dict[str, Any]) -> str:
    old, new, plan = result["old_deck"], result["new_deck"], result["plan"]
    counts = Counter(row["status"] for row in plan["pages"])
    mode_text = ("已生成待核对的 Word 同步稿" if result["word_outputs"] else
                 "仅生成分析报告，未生成 Word 稿")
    lines = ["# PPT 与逐页汇报稿同步报告", "", f"{mode_text}。", "",
             f"工具版本：{VERSION}。检查时间：{result['created_at_china']}（中国标准时间）。", "",
             "## 本次输入与保护", "",
             f"旧 PPT：{_md(Path(old['input_path']).name)}，{old['slide_count']} 页。",
             f"新 PPT：{_md(Path(new['input_path']).name)}，{new['slide_count']} 页。", "",
             f"输入文件前后 SHA-256 检查：{'一致' if result['inputs_unchanged'] else '不一致，结果不可使用'}。",
             "脚本不写入 PPT，不覆盖 Word 原稿。页码指 PPT 顺序，不是 Word 纸张的页码。", "",
             "## 新旧页面对照", "",
             "| 新 PPT 页 | 旧 PPT 页 | 状态 | 匹配分数 | 后续处理 |",
             "|---|---|---|---|---|"]
    for row in plan["pages"]:
        action = "需复核" if row["needs_review"] else "保留原稿正文，仅调整页码和位置"
        if row.get("script_missing_pages"):
            action += "；旧稿缺少第" + _join_pages(row["script_missing_pages"]) + "页讲稿"
        lines.append(f"| {row['new_page']} | {_join_pages(row['old_pages'])} | "
                     f"{STATUS_ZH.get(row['status'], row['status'])} | {row['confidence']:.3f} | {action} |")
    lines.extend(["", "分数是算法用于排序的启发式分值，不是经过统计校准的正确率。", "",
                  "统计：" + "；".join(f"{STATUS_ZH[s]} {counts[s]} 页" for s in STATUS_ZH) + "。", "",
                  f"新版未找到对应、需核对删除的旧页：{_join_pages(plan.get('deleted_pages', []))}。",
                  f"关系尚不确定的旧页：{_join_pages(plan.get('unresolved_old_pages', []))}。", "",
                  "## 原稿保留与待处理内容", "",
                  "1. 未改页及调序页原文按块复制，正文不进行措辞改写。页标题中的 PPT 页码单独更新。",
                  "2. 内容变化页保留原讲稿并加复核提示，不假定 PPT 的新文字已经进入讲稿。",
                  "3. 合并页依顺序汇集相关旧页原文，标明来源；重复句、过渡句和总时长需要人工处理。",
                  "4. 新增页或缺稿页只放待补稿标记，不编造经历和事实。",
                  "5. 对应不明确时不擅自分配原稿；删除页和未分配原稿另存归档。", ""])
    if result["script"].get("provided"):
        lines.append(f"已识别旧 Word 中 {len(result['script']['blocks'])} 个逐页讲稿块。")
        lines.append("逐块原文与哈希见 source_manifest.json；输出复制审计见 word_audit.json。")
        lines.append("")
    lines.extend(["## 输出文件", ""])
    for name in result["output_files"]:
        lines.append(f"- `{name}`")
    lines.extend(["", "## 复核映射的方法", "",
                  "复制并编辑 mapping_review.json，再用 --mapping 指定它，并选一个新的输出目录。",
                  "mappings 中 new_page 是新 PPT 页码；old_pages 是有顺序的旧页数组。",
                  "一个旧页对应一个新页时填 [3]；两个旧页合并填 [3,4]；明确新增时填 []。",
                  "歧义行不会预填到映射模板中，须根据 matching.json 的候选与页面内容自行添加。",
                  "确认确实删除的旧页可填入 deleted_old_pages；同一旧页不能同时复用或删除。",
                  "模板绑定两份 PPT 的 SHA-256。换了任何输入版本，应重新运行分析，不手工移除哈希保护。", "",
                  "## 纸张与视觉检查边界", "",
                  "A4 稿使用 21×29.7 厘米纸张，手卡使用宽14×高10厘米纸张，采用连续排版。",
                  "这不是 A4 双卡裁切拼版，也不保证一张卡恰好对应一张 PPT。长稿允许换到下一张卡。",
                  "原文与主要文字样式保留；纸张、页边距、分页等因重新排版而改变。", "",
                  "本工具没有运行 PowerPoint、Word 或 OCR，不证明图片内文字相同、字体未替换、",
                  "手卡不溢出或每页视觉一致。交付使用前仍须在实际 Office/WPS 和打印设置中逐页检查。",
                  "图片版重压缩或替换图片后可能无法自动匹配；请使用人工映射。",
                  "一页拆成多页不自动复制原稿，需人工决定如何分稿。", ""])
    warnings = result["warnings"]
    if warnings:
        lines.extend(["## 本次提示", ""])
        lines.extend(f"- {_md(_warning_zh(warning))}" for warning in warnings)
    return "\n".join(lines) + "\n"


def run_sync(old_path: Path, new_path: Path, script_path: Optional[Path], out_dir: Path,
             mapping_path: Optional[Path] = None, layout: str = "both",
             analyze_only: bool = False, strict: bool = False) -> Dict[str, Any]:
    if layout not in {"both", "a4", "cards"}:
        raise ValueError("layout 必须为 both、a4 或 cards。")
    if script_path is None and not analyze_only:
        raise ValueError("生成 Word 稿需要 --script；仅检查 PPT 可使用 --analyze-only。")
    inputs = [old_path.resolve(strict=True), new_path.resolve(strict=True)]
    if script_path is not None:
        inputs.append(script_path.resolve(strict=True))
    if mapping_path is not None:
        inputs.append(mapping_path.resolve(strict=True))
    for path in inputs:
        if not path.is_file():
            raise ValueError(f"输入不是普通文件：{path}")
    old_path, new_path = inputs[:2]
    if old_path.suffix.lower() != ".pptx" or new_path.suffix.lower() != ".pptx":
        raise ValueError("仅支持 .pptx；请先另存旧格式 .ppt，原件保持不变。")
    if script_path is not None:
        script_path = script_path.resolve(strict=True)
        if script_path.suffix.lower() != ".docx":
            raise ValueError("逐页讲稿必须为 .docx；PDF 或 .doc 请先另存为可编辑 Word。")
    # Reject existing paths including dangling symlinks before any write.
    out_dir = out_dir.absolute()
    if out_dir.exists() or out_dir.is_symlink():
        raise FileExistsError(f"输出目录已存在，请选全新目录：{out_dir}")
    out_dir = out_dir.resolve()
    before = {str(path): sha256_file(path) for path in inputs}
    old, new = inspect_deck(old_path), inspect_deck(new_path)
    override = read_mapping(mapping_path) if mapping_path else None
    plan = match_decks(old, new, override)
    script = None
    warnings = list(old.get("warnings", [])) + list(new.get("warnings", [])) + list(plan.get("warnings", []))
    if override is not None and not all(k in override for k in ("old_sha256", "new_sha256")):
        warnings.append("人工映射未同时绑定两份 PPT 的 SHA-256；请核实使用的是正确版本。")
    if script_path:
        try:
            from pptx_sync_docx import read_script, write_archive_docx, write_synced_docx
        except ImportError as exc:
            raise RuntimeError("Word 组件不可用。请保留三个脚本在同一目录，并安装 requirements-sync.txt。") from exc
        script = read_script(script_path, expected_pages=old["slide_count"])
        warnings.extend(script.warnings)
        for row in plan["pages"]:
            missing = [p for p in row["old_pages"] if p not in script.blocks]
            if missing:
                row["script_missing_pages"] = missing
                row["needs_review"] = True
                warnings.append(f"新第{row['new_page']}页对应旧第{_join_pages(missing)}页，但旧 Word 中没有该页讲稿。")
    review_pages = [row["new_page"] for row in plan["pages"] if row["needs_review"]]
    # Unassigned originals and missing source coverage always remain visible.
    needs_review = bool(review_pages or plan.get("unresolved_old_pages") or plan.get("deleted_pages"))
    produce_word = script is not None and not analyze_only and not (strict and needs_review)
    result: Dict[str, Any] = {
        "schema_version": 1, "tool_version": VERSION,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "created_at_china": datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds"),
        "old_deck": old, "new_deck": new, "plan": plan,
        "script": _script_metadata(script),
        "analyze_only": analyze_only, "strict": strict,
        "review_pages": review_pages, "needs_review": needs_review,
        "review_deleted_pages": list(plan.get("deleted_pages", [])),
        "visual_status": "not_checked", "inputs_unchanged": False,
        "word_outputs": [], "word_audit": {},
        "output_directory": str(out_dir), "warnings": warnings,
        "output_files": ["matching.json", "mapping_review.json", "source_manifest.json",
                         "text_changes.md", "sync_report.md"],
    }
    # No output directory is created until every input, mapping and Word block
    # has passed validation. mkdir(exist_ok=False) also rejects racing reuse.
    out_dir.mkdir(parents=True, exist_ok=False)
    try:
        if produce_word:
            for selected in (("a4", "cards") if layout == "both" else (layout,)):
                filename = "script_a4.docx" if selected == "a4" else "script_cards_14x10.docx"
                audit = write_synced_docx(script, plan, new, out_dir / filename,
                                          layout=selected, marked=True)
                result["word_outputs"].append(filename)
                result["word_audit"][filename] = audit
                warnings.extend(audit.get("warnings", []))
            if plan.get("deleted_pages") or plan.get("unresolved_old_pages"):
                filename = "script_archive.docx"
                archive_audit = write_archive_docx(script, plan, out_dir / filename)
                result["word_audit"][filename] = archive_audit
                warnings.extend(archive_audit.get("warnings", []))
                result["word_outputs"].append(filename)
            result["output_files"].extend(result["word_outputs"])
            result["output_files"].append("word_audit.json")
        after = {str(path): sha256_file(path) for path in inputs}
        result["inputs_unchanged"] = before == after
        if not result["inputs_unchanged"]:
            raise RuntimeError("运行期间输入文件发生变化，不能使用本次结果。请固定版本后重跑。")
        result["warnings"] = list(dict.fromkeys(str(w) for w in warnings))
        manifest = {
            "schema_version": 1, "tool_version": VERSION,
            "inputs": [{"path": key, "sha256_before": digest,
                        "sha256_after": after[key]} for key, digest in before.items()],
            "inputs_unchanged": result["inputs_unchanged"],
            "script": result["script"],
        }
        _write_json(out_dir / "source_manifest.json", manifest)
        _write_json(out_dir / "matching.json", result)
        _write_json(out_dir / "mapping_review.json", _review_template(plan, old, new))
        if produce_word:
            _write_json(out_dir / "word_audit.json", result["word_audit"])
        _write_text(out_dir / "text_changes.md", _text_diff(old, new, plan))
        _write_text(out_dir / "sync_report.md", _report(result))
    except Exception as exc:
        # Keep partial generated files reviewable, never remove anything supplied
        # by the user and never label this directory a successful result.
        failure_path = out_dir / "INCOMPLETE.txt"
        if not failure_path.exists():
            _write_text(failure_path, "本次运行失败，目录内文件不应直接使用。\n" + str(exc) + "\n")
        raise
    return result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=VERSION)
    parser.add_argument("--old", required=True, type=Path, help="旧版 PPTX")
    parser.add_argument("--new", required=True, type=Path, help="新版 PPTX")
    parser.add_argument("--script", type=Path, help="与旧版对应的逐页 Word 讲稿")
    parser.add_argument("--out-dir", required=True, type=Path, help="必须不存在的输出目录")
    parser.add_argument("--mapping", type=Path, help="经检查的 JSON 页面映射")
    parser.add_argument("--layout", choices=("both", "a4", "cards"), default="both",
                        help="输出纸张：both（默认）、a4 或 cards（14×10厘米）")
    parser.add_argument("--analyze-only", action="store_true", help="只输出对照与差异报告")
    parser.add_argument("--strict", action="store_true", help="有待复核项时只输出报告，不生成 Word")
    parser.add_argument("--debug", action="store_true", help="失败时显示完整错误栈")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = run_sync(args.old, args.new, args.script, args.out_dir, args.mapping,
                          args.layout, args.analyze_only, args.strict)
        code = 2 if result["needs_review"] else 0
        print(json.dumps({
            "status": "needs_review" if code == 2 else "completed",
            "output_directory": result["output_directory"],
            "old_pages": result["old_deck"]["slide_count"],
            "new_pages": result["new_deck"]["slide_count"],
            "review_pages": result["review_pages"],
            "word_outputs": result["word_outputs"],
            "inputs_unchanged": result["inputs_unchanged"],
            "visual_status": result["visual_status"],
        }, ensure_ascii=False))
        return code
    except Exception as exc:
        print(f"同步失败：{exc}", file=sys.stderr)
        if args.debug:
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
