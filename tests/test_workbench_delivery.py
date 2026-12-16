"""Offline regression checks. No account, model request or user library required."""
from pathlib import Path
import sys,json,time,unittest,tempfile,shutil
from unittest.mock import patch
from PIL import Image
HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE/'scripts'))
import workbench as wb,preview_files as pf,layers

class DeliveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name).resolve()
    def test_image_flag_cannot_silently_downgrade(self):
        with self.assertRaises(ValueError):
            wb.unpack(dict(mode='script',files=[],text='讲稿',requireImage=True))
    def test_image_capture(self):
        sid='01234567-1234-1234-1234-123456789abc'
        folder=self.base/sid;folder.mkdir()
        Image.new('RGB',(200,100),'blue').save(folder/('exec-'+sid+'.png'))
        out=self.base/'output';out.mkdir()
        event=json.dumps(dict(type='thread.started',thread_id=sid)).encode()
        self.assertEqual(pf.from_events(out,event,time.time(),self.base),1)
        self.assertTrue(pf.safe_image(out/'page-01.png'))
        self.assertEqual(pf.from_events(out,event,time.time(),self.base),0)
    def test_bad_session(self):
        self.assertFalse(pf.from_events(self.base,b'{"type":"thread.started","thread_id":"../"}',0))
    def test_layers(self):
        from pptx import Presentation
        pic=self.base/'input-01.png'
        Image.new('RGB',(320,180),'teal').save(pic)
        out=self.base/'output';out.mkdir()
        spec={'title':'标题','body':'说明','layers':[dict(kind='text',box=[20,50,500,100],text='标题'),dict(kind='photo',box=[610,0,390,800]),dict(kind='table',box=[5,250,560,600],rows=[['阶段','指标'],['一期','10']])]}
        f=layers.build(out,json.dumps(dict(pages=[spec])))
        page=Presentation(f).slides[0]
        self.assertEqual(page.shapes[0].text,'标题')
        self.assertEqual(page.shapes[-1].table.cell(1,1).text,'10')
        with self.assertRaises(ValueError):layers.bounds([10,10,1000,1000])
    def test_delivery(self):
        def run(folder,prompt,job,resume,save):
            capture=job['capture']
            self.assertTrue(capture);self.assertIn('必须实际调用 Image',prompt)
            (folder/'output/说明.txt').write_text('{"pages":[{"title":"开场","body":"口述稿"}]}','utf8')
        with patch.object(wb,'HOME',self.base),patch.object(wb.providers,'locate',return_value='test'),patch.object(wb.desktop_link,'run',side_effect=run):
            for mode in ('script','papers'):
                code,res=wb.submit(dict(thread='a'*32,task=mode,mode='image',text='仅测试',provider='codex',direct=True,consent='run-selected-material',skipReference=True,requireImage=True,files=[]))
                self.assertEqual(code,200)
                j=wb.JOBS[res['id']]
                for _ in range(100):
                    if not j['running']:break
                    time.sleep(.01)
                self.assertIn('出图失败',j['status']);self.assertEqual(j['task'],mode)
    def test_draft(self):
        self.assertFalse(wb.draft_pages('{"pages":[{}]}'))
        self.assertEqual(wb.draft_pages('文字 {"pages":[{"title":"A","body":"B","path":"xx"}]}'),[{'title':'A','body':'B'}])

