import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import tone_review


class ToneReviewTest(unittest.TestCase):
    text = "核查三组数字，保留原文。" * 60

    def test_invalid_and_short_text_does_not_launch(self):
        with patch.object(tone_review.subprocess, "run") as run:
            for body in (None, {}, {"text": 20}, {"text": "短稿"}, {"text": "字"*30001}):
                self.assertIn("error", tone_review.review(body))
            run.assert_not_called()

    def test_missing_skill_is_explicit(self):
        with patch.object(Path, "is_file", return_value=False):
            self.assertIn("去 AI 味 v2", tone_review.review({"text": self.text})["error"])

    def test_preserves_input_and_removes_temporary_copy(self):
        folders = []
        def fake(args, cwd, **opts):
            folders.append(Path(cwd))
            self.assertEqual(Path(cwd, "draft.md").read_text("utf8"), self.text)
            self.assertNotIn(self.text, args)
            return SimpleNamespace(stdout=json.dumps({"meta": {"stage": args[-1]}}))
        with patch.object(Path, "is_file", return_value=True), patch.object(tone_review.subprocess, "run", fake):
            out = tone_review.review({"text": self.text})
        self.assertEqual(out["report"]["meta"]["stage"], "--json")
        self.assertEqual(out["candidates"]["meta"]["stage"], "--candidates")
        self.assertTrue(all(not folder.exists() for folder in folders))

    def test_failure_does_not_expose_manuscript(self):
        with patch.object(Path, "is_file", return_value=True), patch.object(tone_review.subprocess, "run", side_effect=OSError(self.text)):
            error = tone_review.review({"text": self.text})["error"]
            self.assertNotIn(self.text, error)


    def test_default_policy_includes_both_skills_without_confirmation(self):
        policy = tone_review.writing_instructions()
        for word in ("$shuorenhua", "$lieflat-less-ai-tone", "自动审稿", "直接交付", "只标问题"):
            self.assertIn(word, policy)
        self.assertNotIn("等用户确认修改范围", policy)

    def test_long_input_triggers_local_detector_without_click(self):
        raw = {"report": {"hits":{"起手式": [{"text":"保密例句"}]}},
               "candidates": {"rename": [{"line": 3, "para": "保密例句"}]}}
        with patch.object(tone_review, "review", return_value=raw) as run:
            hints = tone_review.source_check(self.text)
            run.assert_called_once_with({"text":self.text})
        self.assertIn("同义表述1处", hints)
        self.assertNotIn("保密例句", hints)

    def test_short_text_and_unavailable_detector_keep_model_review(self):
        with patch.object(tone_review, "review", return_value={"error":"unavailable"}) as run:
            self.assertEqual("", tone_review.source_check("简短内容"))
            run.assert_not_called()
            self.assertEqual("", tone_review.source_check(self.text))
        self.assertIn("短文、英文", tone_review.writing_instructions())

    def test_api_writer_receives_both_rules_in_one_request(self):
        import model_tasks
        from tempfile import TemporaryDirectory
        payload = dict(mode="chat", task="chat", files=[], text="测试", request=self.text)
        with TemporaryDirectory() as d, patch.object(model_tasks, "ask", return_value="已核对。") as ask, \
                patch.object(tone_review, "source_check", return_value="审稿提示") as check:
            model_tasks.produce(payload, Path(d), {"kind":"test"}, None, lambda _:None)
            self.assertEqual(Path(d,"说明.txt").read_text("utf8"),"已核对。")
            check.assert_called_once_with(self.text)
            self.assertEqual(ask.call_count, 1)
            for term in ("$shuorenhua", "$lieflat-less-ai-tone", "审稿提示"):
                self.assertIn(term, ask.call_args.args[1])
