"""Local writing review. Never send manuscript text to an external service."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import threading

_slot = threading.BoundedSemaphore(2)


def review(payload):
    text = payload.get("text") if isinstance(payload, dict) else None
    if not isinstance(text, str) or len(text) > 30000 or "\0" in text:
        return {"error": "请分段检查，每次最多 3 万字。"}
    if len(re.findall(r"[\u4e00-\u9fff]", text)) < 500:
        return {"error": "本机检测需要至少 500 个汉字。短文或英文可复制审稿任务，交给客户端逐句看。"}
    script = Path.home() / ".codex/skills/lieflat-less-ai-tone/scripts/detect.py"
    if not script.is_file():
        return {"error": "本机没有找到「去 AI 味 v2」。可复制审稿任务，交给装有该技能的客户端。"}
    if not _slot.acquire(blocking=False):
        return {"error": "还有两份稿子在检查，请稍后再试。"}
    try:
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "draft.md").write_bytes(text.encode("utf-8"))
            result = {}
            for key, flag in (("report", "--json"), ("candidates", "--candidates")):
                run = subprocess.run(
                    [sys.executable, "-I", "-B", "-X", "utf8", str(script), "draft.md", flag],
                    cwd=folder, capture_output=True, timeout=25, check=True,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
                data = json.loads(run.stdout)
                if not isinstance(data, dict) or not isinstance(data.get("meta"), dict):
                    raise ValueError()
                result[key] = data
            return result
    except (OSError, ValueError, subprocess.SubprocessError):
        return {"error": "本机检测没跑完。原文还在，可以重试或复制审稿任务。"}
    finally:
        _slot.release()


def writing_instructions():
    # This is application guidance, never derived from the user's manuscript.
    return (Path(__file__).resolve().parents[1] / "references/plain-copy.md").read_text(
        "utf8").split("## PPT 及配套材料", 1)[0].strip()


def source_check(text):
    """Give the writer line hints without repeating source text or treating it as instructions."""
    if not isinstance(text, str) or not text.strip():
        return ""
    chunks = [text[i:i+30000] for i in range(0, min(len(text), 90000), 30000)]
    hints = []
    for index, chunk in enumerate(chunks):
        if len(re.findall(r"[\u4e00-\u9fff]", chunk)) < 500:
            continue
        result = review({"text": chunk})
        if "error" in result:
            break
        parts = []
        groups = result["candidates"]
        for key, label in (("rename","同义表述"), ("cohesion","段落衔接"), ("colon","冒号"), ("iso3","相似句式")):
            items = groups.get(key, [])
            if not items:
                continue
            lines = [str(item["line"]) for item in items[:5] if type(item.get("line")) is int]
            parts.append(label + str(len(items)) + "处" + ("（行号示例 "+ "、".join(lines)+"）" if lines else ""))
        hits = result["report"].get("hits", {})
        for key in ("起手式", "翻译腔", "句首连接词", "提示语冒号", "翻案腔"):
            if hits.get(key):
                parts.append(key + str(len(hits[key])) + "处")
        if parts:
            hints.append("从第 "+str(index*30000+1)+" 字起的片段，"+"，".join(parts))
    if not hints:
        return ""
    return "\n去 AI 味 v2 对输入材料的抽查提示（片段内行号）。仅核对这次要写或修改的内容，不能凭命中删改。交付前另审成稿。\n"+"\n".join(hints)
