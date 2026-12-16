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
