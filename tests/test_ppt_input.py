"""Small offline fixtures only. No login, local job directory or microphone needed."""
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import ppt_media, local_history

class WorkbenchInput(unittest.TestCase):
    def test_image_order_dedup_and_external(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp).resolve()
            src=folder/'input-01.pptx'
            raw=io.BytesIO()
            Image.new('RGB',(24,15),'green').save(raw,format='PNG')
            with zipfile.ZipFile(src,'w') as z:
                z.writestr('ppt/presentation.xml','<p xmlns:r="r"><sldId r:id="s2"/><sldId r:id="s1"/></p>')
                z.writestr('ppt/_rels/presentation.xml.rels','<rels><r Id="s1" Target="slides/slide1.xml"/><r Id="s2" Target="slides/slide2.xml"/></rels>')
                for n in (1,2):
                    z.writestr(f'ppt/slides/slide{n}.xml',f'<p xmlns:r="r"><t>test {n}</t><blip r:embed="img"/><blip r:embed="web"/></p>')
                    z.writestr(f'ppt/slides/_rels/slide{n}.xml.rels','<rels><r Id="img" Target="../media/pic.png"/><r Id="web" TargetMode="External" Target="https://example.invalid/x.png"/></rels>')
                z.writestr('ppt/media/pic.png',raw.getvalue())
            sheets,note,report=ppt_media.prepare(folder,[src])
            self.assertEqual(len(sheets),1)
            self.assertIn('2 页',report)
            self.assertIn('1 张去重原图',report)
            self.assertLess(note.index('test 2'),note.index('test 1'))
            rows=json.loads((sheets[0].parent/'index.json').read_text('utf8'))
            self.assertEqual(rows[0]['pictures'],rows[1]['pictures'])
            self.assertEqual((sheets[0].parent/'img-001.png').read_bytes(),raw.getvalue())

    def test_feature_is_not_backend_mode(self):
        row=dict(grp='tech',view='iterate')
        self.assertEqual(local_history.features(row,dict(task='tech',entry='tech')),['tech'])
        self.assertEqual(local_history.features(row,dict(task='script',entry='studio')),['script'])
        self.assertEqual(local_history.features(row,dict(task='script',entry='tech')),['tech','script'])

    def test_photo_requests(self):
        for phrase in ['不要AI生成的图片','必须用实拍','用原稿的真实照片']:
            self.assertTrue(ppt_media.prefer_photos(phrase))
        self.assertFalse(ppt_media.prefer_photos('请设计封面'))
