import os,sys,subprocess,sqlite3,hashlib,json,tempfile,unittest,zipfile
from pathlib import Path
from contextlib import closing
class Sources(unittest.TestCase):
 def test_flow(self):
  with tempfile.TemporaryDirectory() as tmp:
   r=Path(tmp);home=r/'cache';folder=r/'案例';folder.mkdir()
   env=dict(os.environ,PPT_DAWANG_HOME=str(home),PYTHONIOENCODING='utf8')
   scripts=Path(__file__).resolve().parent
   if scripts.name=='tests':scripts=scripts.parent/'scripts'
   def run(*a,script='connect_cases.py'):return json.loads(subprocess.check_output([sys.executable,'-B',str(scripts/script),*a],env=env).decode('utf8'))
   self.assertEqual(run('search','销售'),[])
   p=folder/'路演.pptx'
   with zipfile.ZipFile(p,'w') as z:
    z.writestr('ppt/presentation.xml','<p xmlns:r="r"><sldIdLst><sldId r:id="s2"/><sldId r:id="s1"/></sldIdLst><sldSz cx="100" cy="100"/></p>')
    z.writestr('ppt/_rels/presentation.xml.rels','<R><r Id="s1" Target="slides/slide1.xml"/><r Id="s2" Target="slides/slide2.xml"/></R>')
    for i,t in enumerate(['经营','调研'],1):z.writestr(f'ppt/slides/slide{i}.xml','<sld><sp><t>'+t+'</t></sp><pic><xfrm><off x="60" y="30"/><ext cx="30" cy="20"/></xfrm></pic></sld>')
   self.assertEqual(run('add','路演',str(folder),'--scene','竞赛')['rows'],2)
   hit=run('search','调研')[0]
   self.assertEqual(hit['page'],'1');self.assertIn('右图',hit['layout'])
   self.assertEqual(run('refresh','路演')[0]['updated'],0)
   (folder/'方案.md').write_text('运营改进',encoding='utf8')
   self.assertEqual(run('refresh','路演')[0]['rows'],3)
   db=r/'my.db'
   with closing(sqlite3.connect(db)) as conn,conn:
    conn.execute('create table data(title,scene,secret)');conn.execute("insert into data values('销售分析','年终汇报','hidden')")
   sha=lambda:hashlib.sha256(db.read_bytes()).digest()
   base=sha();self.assertEqual(run('schema',str(db))['data'][0],'title')
   run('add','数据库',str(db),'--table','data','--fields','title','scene')
   self.assertEqual(run('search','hidden'),[])
   self.assertEqual(run('search',"' OR 1=1"),[])
   self.assertEqual(run('search','销售 年终')[0]['source'],'数据库')
   self.assertEqual(run('--mode','connected','--query','销售',script='find_case_pages.py')[0]['scene'],'年终汇报')
   idx=r/'lib.json';self.assertEqual(run('export',str(idx))['rows'],4)
   self.assertNotIn('hidden',idx.read_text('utf8'));self.assertNotIn(str(folder),idx.read_text('utf8'))
   run('detach' ,'数据库');self.assertEqual(run('search','销售'),[])
   self.assertEqual(base,sha());self.assertTrue(p.exists())
if __name__=='__main__':unittest.main()
