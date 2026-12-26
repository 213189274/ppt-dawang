"""Exercise the API worker with synthetic images and no model/network calls."""
import base64
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import directions
import model_tasks


def png(n):
    buf = io.BytesIO()
    Image.new('RGB', (160, 90), (n, 0, 0)).save(buf, 'PNG')
    return buf.getvalue()


class FirstDraft(unittest.TestCase):
    def test_web_client_reads_same_rules(self):
        js=(Path(__file__).resolve().parents[1] / 'docs' / 'conversation.js').read_text('utf8')
        for key,value in [('draftRules',directions.DRAFT_RULES),('pageRules',directions.PAGE_RULES),('layerRules',directions.LAYER_RULES)]:
            line=next(line for line in js.splitlines() if line.startswith('const '+key+'='))
            self.assertEqual(json.loads(line.split('=',1)[1].rstrip(';')),value)

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.out = Path(folder.name) / 'output'
        self.out.mkdir()
        self.plan = [dict(title=str(i), body='材料', design='构图', role=role)
                     for i, role in enumerate(('cover', 'other', 'typical', 'other', 'dense'), 1)]
        self.payload = dict(mode='image', task='full', files=[], requireImage=True,
                            text='本轮要求', request='整套五页')
        self.progress = []
        self.descriptions = []

    def run_job(self):
        def draw(profile, desc, refs):
            self.descriptions.append(desc)
            return png(int(json.loads(desc.splitlines()[-1])['title']))

        with patch.dict(os.environ, PPT_MAX_IMAGES='12'), \
             patch.object(model_tasks, 'ask', return_value=json.dumps(dict(pages=self.plan))) as ask, \
             patch.object(model_tasks, 'image', side_effect=draw), \
             patch.object(model_tasks.providers, 'request', side_effect=AssertionError('no network')):
            model_tasks.produce(self.payload, self.out, {'kind':'mock'}, {'kind':'image'}, self.progress.append)
            ask.assert_called_once()
            return ask.call_args.args[1]

    def order(self):
        return [int(json.loads(desc.splitlines()[-1])['title']) for desc in self.descriptions]

    def test_first_three_and_playback(self):
        self.assertIn(directions.DRAFT_RULES, self.run_job())
        self.assertEqual(self.order(), [1, 3, 5, 2, 4])
        for desc in self.descriptions:
            self.assertIn(directions.PAGE_RULES, desc)
            self.assertIn('第一稿就按成品标准设计', desc)
            self.assertNotIn('"role"', desc)
        for i in range(1, 6):
            with Image.open(self.out / f'page-{i:02}.png') as page:
                self.assertEqual(page.getpixel((0, 0))[0], i)

    def test_missing_roles(self):
        for page in self.plan:
            page.pop('role')
        self.plan[1]['title'] = '目录'
        self.plan[4]['body'] = '2024 年 13 人，2025 年 23 人'
        self.assertEqual(model_tasks._deck_order(self.plan), [0, 2, 4, 1, 3])
        self.assertEqual(model_tasks._deck_order(self.plan[:1]), [0])

    def test_targeted_work_preserves_selected_order(self):
        names = [f'page-{i:02}.png' for i in (7, 8, 10, 13, 19)]
        self.payload.update(task='image', targets=names)
        self.run_job()
        self.assertEqual(self.order(), [1, 2, 3, 4, 5])
        self.assertEqual(sorted(p.name for p in self.out.iterdir()), names)

    def test_chat(self):
        self.payload.update(mode='script', task='chat', requireImage=False)
        prompt = self.run_job()
        self.assertIn('只讨论', prompt)
        self.assertIn('$shuorenhua', prompt)
        self.assertNotIn(directions.PAGE_RULES, prompt)
        self.assertNotIn(directions.DRAFT_RULES, prompt)
        self.assertNotIn('出图前先审', prompt)
        self.assertFalse(self.descriptions)
        self.payload['requireImage'] = True
        with self.assertRaises(model_tasks.TaskError):
            self.run_job()

    def test_assets_keep_transparency_trigger(self):
        self.plan = self.plan[:1]
        self.payload.update(task='assets', files=[dict(name='input.png', data=base64.b64encode(png(0)).decode())])
        self.run_job()
        self.assertTrue(self.descriptions[0].startswith('无字独立素材'))
        self.assertNotIn(directions.PAGE_RULES, self.descriptions[0])


if __name__ == '__main__':
    unittest.main()
