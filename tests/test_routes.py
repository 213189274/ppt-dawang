import sys,unittest,json,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import practice,native_revision
from pptx import Presentation
from pptx.util import Inches
from PIL import Image

class RouteTest(unittest.TestCase):
    def test_method_for_every_feature(self):
        self.assertEqual(set(practice.METHODS),set(practice.SUPPORT))
        self.assertEqual(len(practice.TASKS),15)
        for key,(_,_,action,avoid) in practice.TASKS.items():
            brief=practice.brief(key,False)
            self.assertIn(action,brief)
            self.assertIn(avoid,brief)
            self.assertIn(practice.METHODS[key][-1],brief)
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.src=self.root/'test.pptx'
        self.img=self.root/'sample.png'
        Image.new('RGB',(100,60),'green').save(self.img)
        deck=Presentation()
        for i in range(2):
            s=deck.slides.add_slide(deck.slide_layouts[6])
            t=s.shapes.add_textbox(Inches(1),Inches(1),Inches(4),Inches(1))
            t.text='现有标题'
            t.text_frame.paragraphs[0].runs[0].font.bold=True
            s.shapes.add_picture(str(self.img),Inches(2),Inches(2)).crop_left=.12
        deck.save(self.src)
        self.data={'edits':[{'page':2,'changes':{str(t.shape_id):'新标题'}}]}
    def test_keep_native_layers(self):
        old=self.src.read_bytes()
        self.assertIn('现有标题',native_revision.describe(self.src))
        f,n,_=native_revision.revise(self.src,self.root,json.dumps(self.data),'修改标题')
        d=Presentation(f)
        self.assertEqual(n,1)
        self.assertEqual(d.slides[0].shapes[0].text,'现有标题')
        self.assertEqual(d.slides[1].shapes[0].text,'新标题')
        self.assertTrue(d.slides[1].shapes[0].text_frame.paragraphs[0].runs[0].font.bold)
        self.assertEqual(d.slides[1].shapes[1].crop_left,.12)
        self.assertEqual(d.slides[1].shapes[1].image.blob,self.img.read_bytes())
        self.assertEqual(old,self.src.read_bytes())
    def test_protect_pages(self):
        self.data['onlyPages']=[2]
        with self.assertRaises(ValueError):
            native_revision.revise(self.src,self.root,json.dumps(self.data),'保留所有页')
    def test_no_missing_shape(self):
        self.data['edits'][0]['changes']={'999':'未知对象'}
        with self.assertRaises(KeyError):
            native_revision.revise(self.src,self.root,json.dumps(self.data),'修改标题')
