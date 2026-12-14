"""An isolated synthetic case. No local personal documents used."""
import json,os,shutil,sys,subprocess,tempfile,time,unittest
from pathlib import Path

class LibraryTest(unittest.TestCase):
 def test_article_image_review_and_revision(self):
  try:from PIL import Image
  except ImportError:self.skipTest('Requires Pillow for case indexing')
  with tempfile.TemporaryDirectory() as temp:
   root=Path(temp)/'skill'
   shutil.copytree(Path(__file__).resolve().parents[1]/'scripts',root/'scripts',ignore=shutil.ignore_patterns('ocr','html-assets','local-review-sheets','__pycache__'))
   src=Path(temp)/'input'
   pics=src/'示例'/'图片'/'测试'
   pics.mkdir(parents=True)
   article=src/'示例'/'测试.html'
   article.write_text('<meta property="og:title" content="茶叶项目策划书"><p>市场调研、合作与风险分析</p><script>不可执行</script>',encoding='utf8')
   img=pics/'a.png'
   def write(color):
    Image.new('RGB',(720,405),color).save(img)
    for p in (img,article):os.utime(p,(time.time()-10,time.time()-10))
   def run(script,*args,data=None):
    return subprocess.check_output([sys.executable,'-B',str(root/'scripts'/(script+'.py')),*args],cwd=root,input=data,env=dict(os.environ,PYTHONIOENCODING='utf8')).decode('utf8')
   def sync():
    run('import_local_materials','--source',str(src))
    for report in (root/'cases/local-material-library/同步记录').glob('*.json'):self.assertFalse(json.loads(report.read_text('utf8'))['deferred_active_files'])
    run('study_materials')
   write('red');sync()
   lib=root/'cases/local-material-library'
   case=next((lib/'条目').iterdir())
   self.assertNotIn('不可执行',(case/'原文.txt').read_text('utf8'))
   self.assertEqual(len(json.loads(run('find_case_pages','--mode','articles','--query','调研','--material','策划书'))),1)
   self.assertTrue((lib/'案例库.html').is_file())
   self.assertFalse(json.loads(run('find_case_pages','--query','合作')))
   run('record_local_review',case.name,data=json.dumps({'rows':[['合作主体','并列两栏']],'material_type':'策划书','actual_theme':'茶叶项目'}).encode())
   sync()
   self.assertEqual(len(json.loads(run('find_case_pages','--query','合作'))),1)
   write('blue');sync()
   self.assertFalse(json.loads(run('find_case_pages','--query','合作')))
   self.assertTrue(list((lib/'历史版本').rglob('*.png')))
if __name__=='__main__':unittest.main()

