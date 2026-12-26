import sys, unittest, uuid, tempfile
from pathlib import Path
from unittest.mock import patch
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import attachment_sync, preview_files, local_history

class IntakeFlow(unittest.TestCase):
    def test_cached_material_and_expiry(self):
        data=b'project source'
        with patch.object(attachment_sync,'cache',attachment_sync.collections.OrderedDict()):
            item=attachment_sync.stage('.txt',data)
            self.assertEqual(attachment_sync.read(item['token'],'.txt'),data)
            with self.assertRaisesRegex(ValueError,'expired'):
                attachment_sync.read(item['token'],'.jpg')
            with patch.object(attachment_sync.time,'monotonic',return_value=10**12):
                with self.assertRaisesRegex(ValueError,'expired'):
                    attachment_sync.read(item['token'],'.txt')

    def test_only_linked_final_from_current_session(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp).resolve()
            sid=str(uuid.uuid4())
            folder=base/sid
            folder.mkdir()
            proof={}
            for i in (1,2):
                f=folder/('exec-'+str(uuid.uuid4())+'.png')
                Image.new('RGB',(900,600),(i*100,20,50)).save(f)
                proof[f'page-0{i}.png']=preview_files.digest(f)
            self.assertEqual(preview_files.final_selection(proof,sid,str(f),base),['page-02.png'])
            self.assertEqual(preview_files.final_selection(proof,str(uuid.uuid4()),str(f),base),[])

    def test_deleted_jobs_stay_hidden(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(local_history,'HOME',Path(tmp)),patch.object(local_history,'DB',Path(tmp)/'test.db'):
            uid=uuid.uuid4().hex
            self.assertFalse(local_history.removed(uid))
            with local_history.db() as db:
                db.execute('INSERT INTO removed VALUES(?)',(uid,))
            self.assertTrue(local_history.removed(uid))

class ReviewStandard(unittest.TestCase):
    def test_real_photo_and_benchmark(self):
        import directions
        for key in directions.NAMES:
            for feature in directions.load_matrix():
                text=directions.spec(key,feature)
                self.assertIn('禁止用生成照片',text)
                if feature in directions.SLIDE_TASKS:
                    self.assertIn('职规赛对应岗位要求',text)
                    self.assertIn('测点',text)
                else:
                    self.assertNotIn(directions.OUTPUT_STANDARD,text)
                    self.assertNotIn(directions.DRAFT_RULES,text)
                    if feature=='rebuild':
                        self.assertIn(directions.LAYER_RULES,text)

    def test_missing_and_repeat(self):
        from directions import review_summary
        row='核对｜1｜相邻页｜原件记录｜原件实拍第3页｜已比对'
        self.assertIn('待核稿',review_summary(row+'\n'+row,2))
        self.assertIn('待核稿',review_summary(row.replace('原件实拍','生成照片'),1))
        self.assertIn('待核稿',review_summary('',1))
        self.assertIn('待你查看',review_summary(row,1))
