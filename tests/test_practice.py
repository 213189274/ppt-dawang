import unittest,tempfile,sys,os
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from learn_pages import train,retrieve
import workbench
class Practice(unittest.TestCase):
    def test_neighbors(self):
        with tempfile.TemporaryDirectory() as tmp:
            r=Path(tmp)
            for i in range(3):(r/f'{i}.jpg').write_bytes(bytes([i]))
            (r/'reviews.tsv').write_text('案例ID\t使用场景\t页序\t页型\t页面内容\t布局与证据\t页图\nA\t科研\t1\t封面\t标题\t主图\t0.jpg\nA\t科研\t2\t技术\t测试系统\t流程箭头\t1.jpg\nA\t科研\t3\t应用\t验证\t对照\t2.jpg\nB\t科研\t1\t技术\t无原图\t流程\tabsent.jpg\n',encoding='utf8')
            m=train(r);self.assertEqual(m['pages'],3)
            hit=retrieve(m,'测试','科研','技术')[0]
            self.assertEqual((hit['prev'],hit['next'],hit['form']),('0.jpg','2.jpg','process'))
            self.assertFalse(retrieve(m,'标题'))
    def test_review_before_rebuild(self):
        p=dict(mode='rebuild',confirmed=False,text='说明',files=[dict(name='image.png',data='AQI=')])
        with self.assertRaises(ValueError):workbench.unpack(p)
        p['confirmed']=True
        self.assertEqual(len(workbench.unpack(p)),1)
        with patch.object(workbench.shutil,'which',return_value='codex'),patch.object(workbench,'accept',return_value=False),patch.object(workbench.subprocess,'run') as proc:
            self.assertEqual(workbench.submit(p)[0],409);proc.assert_not_called()
        p['files'][0]['name']='no.exe'
        with self.assertRaises(ValueError):workbench.unpack(p)
    def test_interruption(self):
        import providers,base64,io,urllib.error
        from PIL import Image
        buf=io.BytesIO();Image.new('RGB',(160,90),'green').save(buf,'PNG')
        reply={'data':[{'b64_json':base64.b64encode(buf.getvalue()).decode()}]}
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);o=root/'output';o.mkdir()
            uid='simulation';job=workbench.JOBS[uid]={'running':True}
            self.assertTrue(workbench.GATE.acquire(False))
            with patch.object(providers,'request',side_effect=[reply,urllib.error.URLError('offline')]) as send:
                workbench.execute(uid,root,'',None,'image-api','TEST_SECRET',[dict(page=n) for n in (3,4,5)])
                self.assertEqual(send.call_count,2)
            self.assertTrue((o/'page-003.png').is_file())
            self.assertFalse((o/'page-004.png').exists())
            self.assertIn('第 4 页失败',job['status'])
            self.assertNotIn('TEST_SECRET',str(job))
            self.assertFalse(job['running'])
            with patch.object(providers,'request',return_value=reply) as send:
                providers.completed(o,[dict(page=4)],'TEST_SECRET',{})
                self.assertEqual(send.call_count,1)
            self.assertEqual(len(list(o.glob('*.png'))),2)
            for f in o.iterdir():self.assertNotIn(b'TEST_SECRET',f.read_bytes())
            del workbench.JOBS[uid]
