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
