"""Optional local detector. Never send manuscript text to an external service."""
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
