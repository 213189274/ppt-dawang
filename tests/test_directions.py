"""No user history or live model required."""
from pathlib import Path
import hashlib,sys,sqlite3,tempfile,unittest,uuid,base64
from contextlib import closing
from unittest.mock import patch
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import directions,preview_files,model_tasks,workbench,task_methods,visual_study

class Directions(unittest.TestCase):
    def test_matrix(self):
        m=directions.load_matrix()
        self.assertEqual(set(m),set(task_methods.METHODS))
        for k,v in m.items():
            self.assertEqual(len(set(v.values())),3)
            for lane,s in v.items():
                self.assertIn(s,directions.spec(lane,k))
    def test_cases(self):
        for name,route in [('挑战杯创业计划竞赛','contest'),('学位论文答辩','research'),('高端包装设计','design'),('青教赛课堂设计','contest'),('省重点研发计划','research'),('大创赛品牌设计','contest'),('待定','')]:
            self.assertEqual(directions.route(dict(scene='',kind='PPT'),name)[0],route,name)
    def test_remove(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            im=d/'sample.png';Image.new('RGB',(600,330)).save(im)
            def row(tag):
                return dict(pic='test',tag=tag,search='品牌设计',kind='PPT',scene='工艺',checked=False)
            for tag in ('广告','内容页'):
                photos={'test':'sample.png'}
                self.assertEqual(directions.catalog([row(tag)],photos,d,d),[])
                self.assertFalse(photos)
            self.assertTrue(im.exists())
            with closing(sqlite3.connect(d/'library-directions.sqlite3')) as con:
                self.assertEqual(con.execute('select count(*) from exclusions').fetchone()[0],1)
                self.assertEqual(con.execute('select count(*) from materials').fetchone()[0],0)
    def test_generated_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp).resolve();sid=str(uuid.uuid4());source=d/sid;source.mkdir()
            out=d/'output';out.mkdir()
            real=source/f'exec-{uuid.uuid4()}.png'
            Image.new('RGB',(80,45),'red').save(real)
            Image.new('RGB',(80,45),'blue').save(out/'page-01.png')
            found=preview_files.collect_generated(out,sid,0,d)
            self.assertEqual(found,{'page-02.png':hashlib.sha256(real.read_bytes()).hexdigest()})
            preview_files.mark(out,found)
            self.assertNotIn('page-01.png',(d/'preview-index.json').read_text())
    def test_vendor(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'test.png';Image.new('RGB',(800,450)).save(p)
            raw=p.read_bytes()
            with patch.object(model_tasks.providers,'request',return_value={'data':[{'b64_json':base64.b64encode(raw).decode()}]}) as rq:
                model_tasks.image(dict(kind='image',model='test',url='https://ark.cn-beijing.volces.com/api/v3/images/generations',key='test'),'试作',[raw])
                self.assertTrue(rq.call_args.args[2]['image'][0].startswith('data:image/png;base64,'))
    def test_no_automatic_layout(self):
        code,_=workbench.submit(dict(task='tech',mode='tech',provider='codex',files=[],text='试作'))
        self.assertEqual(code,409)
