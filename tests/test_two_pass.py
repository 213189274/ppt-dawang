"""Use generated solid-color fixtures only, no model or network."""
import sys,uuid,threading,tempfile,unittest
from pathlib import Path
from unittest.mock import MagicMock,patch
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import desktop_link as link, preview_files, two_pass_design as policy, design_policy

class DesignReview(unittest.TestCase):
    def test_scope(self):
        for kind in ('studio','image','iterate','full','tech','refine','contest','restyle','part'):
            self.assertTrue(design_policy.needs_redesign(kind,''))
        for kind in ('rebuild','chat','script','papers','quality','assets'):
            self.assertFalse(design_policy.needs_redesign(kind,''))
        self.assertFalse(design_policy.needs_redesign('iterate','只改第3页的标题，其余不动'))
        self.assertTrue(design_policy.needs_redesign('iterate','只改第3页的构图'))
        self.assertFalse(design_policy.needs_redesign('image','只看一份草稿'))
        self.assertFalse(design_policy.needs_redesign('image','仅出图 1 次'))
        self.assertFalse(design_policy.needs_redesign('iterate','仅替换照片'))
        self.assertTrue(design_policy.needs_redesign('iterate','不只改标题，整体重做'))

    def test_web_scope_matches_worker(self):
        js=(Path(__file__).resolve().parents[1]/'docs'/'conversation.js').read_text('utf8')
        self.assertIn('const lockedEdit=/'+design_policy._LOCKED_EDIT.pattern+'/;',js)
        self.assertIn('首轮设计一律作废',js)
        self.assertIn('不得拿试稿补位',js)

    def run_rounds(self,colors,interrupt=False,trials=('red','orange'),retry=False,reencode=False):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        home=Path(tmp.name).resolve()
        folder=home/'jobs'/uuid.uuid4().hex
        out=folder/'output'
        out.mkdir(parents=True)
        client=MagicMock()
        client.__enter__.return_value=client
        client.edit=threading.Lock()
        first,second=str(uuid.uuid4()),str(uuid.uuid4())
        events=[]
        traces=[]
        def call(method,params,*args):
            if method=='thread/start':
                return dict(thread=dict(id=first if 'trial-' in params['cwd'] else second,projectId=None))
            self.assertEqual(method,'turn/start')
            sid=params['threadId']
            trial=sid==first
            traces.append(params)
            if not trial:
                self.assertFalse(list(out.iterdir()))
                self.assertIn('照片太小',params['additionalContext']['trial_review']['value'])
                self.assertNotIn('exec-',params['additionalContext']['trial_review']['value'])
                self.assertIn('补充123',str(params['input']))
            return dict(turn=dict(id='t'+sid))
        client.call.side_effect=call
        def simulate(until):
            if not events:
                sid=traces[-1]['threadId']
                trial=sid==first
                root=home/'.codex'/'generated_images'/sid
                root.mkdir(parents=True)
                task=link.ACTIVE[folder.name][2]
                if trial:task['forwardInputs'].append(dict(type='text',text='补充123'))
                def evt(name,**fields):
                    return dict(method=name,params=dict(threadId=sid,turnId='t'+sid,**fields))
                names=[]
                if retry:task['imageIssue']='第一次没成功'
                for color in (trials if trial else colors):
                    name='exec-'+str(uuid.uuid4())+'.png'
                    names.append(name)
                    Image.new('RGBA' if reencode and not trial else 'RGB',(160,90),color).save(root/name)
                    events.append(evt('item/completed',item=dict(type='imageGeneration',status='completed')))
                if interrupt and not trial:events.append(None)
                answer='试稿｜1｜照片太小\n试稿｜2｜图证太小' if trial else '本轮修改完成'
                events.append(evt('item/completed',item=dict(type='agentMessage',text=answer+'\n'+'\n'.join(names))))
                events.append(evt('turn/completed',turn=dict(id='t'+sid,status='completed')))
            e=events.pop(0)
            if not e:raise ConnectionError('test')
            return e
        client.recv.side_effect=simulate
        job=dict(twoPass=True,designPages=2,task='image',capture=True,requireImage=True,testRun=True,ephemeral=True,running=True,instruction='做两页')
        def save():
            self.assertFalse(job.get('imageProof'))
            self.assertFalse(list(out.iterdir()))
            self.assertNotIn('照片太小',str(job))
        with patch.object(link,'Link',return_value=client),patch.object(Path,'home',return_value=home),patch.object(link,'ACTIVE',{}):
            if interrupt or 'red' in colors or len(colors)!=2:
                with self.assertRaises((ValueError,ConnectionError)):
                    link.run(folder,'原件',job,None,save)
                self.assertFalse(list(out.iterdir()))
                self.assertFalse(job.get('secondPassReady'))
            else:
                link.run(folder,'原件',job,None,save)
                self.assertEqual(job['rejectedCount'],len(trials))
                self.assertNotIn('imageIssue',job)
                self.assertTrue(job['secondPassReady'])
                self.assertEqual(len(job['imageProof']),2)
                for i,color in enumerate(colors,1):
                    with Image.open(out/f'page-{i:02}.png') as image:
                        self.assertEqual(image.getpixel((0,0)),Image.new('RGB',(1,1),color).getpixel((0,0)))
                preview_files.mark(out,job['imageProof'])
                self.assertEqual(preview_files.reopen(home,folder.name)['reopened'],job['imageProof'])
            self.assertFalse(link.ACTIVE)
            self.assertEqual([v['threadId'] for v in traces],[first,second])
    def test_submit_failure_does_not_publish_any_proof(self):
        import workbench as wb
        # Exercise submit and execute synchronously without a real account or journal.
        with tempfile.TemporaryDirectory() as tmp:
            home=Path(tmp).resolve()
            class Immediate:
                def __init__(self,*,target,args,daemon):self.target,self.args=target,args
                def start(self):self.target(*self.args)
            def fail(folder,prompt,job,resume,save):
                pic=folder/'output'/'page-01.png'
                Image.new('RGB',(160,90),'red').save(pic)
                job.update(imageProof={pic.name:preview_files.digest(pic)},response='不可交付',partial='未完成')
                raise ConnectionError('test')
            with patch.object(wb,'HOME',home),patch.object(wb,'JOBS',{}), \
                 patch.object(wb.journal,'lessons',return_value=''), \
                 patch.object(wb.providers,'locate',return_value='mock'), \
                 patch.object(link,'run',side_effect=fail) as invoke, \
                 patch.object(wb.threading,'Thread',Immediate):
                payload=dict(thread='a'*32,task='full',mode='image',provider='codex',direct=True,
                    request='做一套 2 页的竞赛 PPT',text='完整材料',consent='run-selected-material',
                    skipReference=True,requireImage=True,files=[])
                code,res=wb.submit(payload)
                self.assertEqual(code,200)
                job=wb.JOBS[res['id']]
                self.assertEqual(job['designPages'],2)
                self.assertTrue(job['twoPass'])
                self.assertIn('未交付试稿',job['status'])
                self.assertFalse(job['running'])
                for field in ('response','partial','imageProof','secondPassReady'):
                    self.assertNotIn(field,job)
                self.assertIsNone(preview_files.reopen(home,res['id']))
                self.assertNotIn('output/page-01.png',invoke.call_args.args[1])
                invoke.side_effect=None
                _,single=wb.submit(dict(payload,request='只改第 1 页的标题'))
                self.assertFalse(wb.JOBS[single['id']].get('twoPass'))
    def test_old_images_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()
            sid=str(uuid.uuid4())
            src=root/sid
            src.mkdir()
            out=root/'output'
            out.mkdir()
            Image.new('RGB',(160,90),'red').save(src/('exec-'+str(uuid.uuid4())+'.png'))
            old=preview_files.existing_outputs(sid,root)
            self.assertFalse(preview_files.collect_generated(out,sid,0,root,exclude=old))
            Image.new('RGB',(160,90),'green').save(src/('exec-'+str(uuid.uuid4())+'.png'))
            self.assertEqual(len(preview_files.collect_generated(out,sid,0,root,exclude=old)),1)
    def test_page_counts(self):
        self.assertEqual(design_policy.page_count('做一套 16 页的党课PPT'),16)
        self.assertIsNone(design_policy.page_count('参照第3页修改第8页'))
        self.assertEqual(policy.reviewed_pages('试稿｜1｜照片小\n试稿｜1｜重画'),1)
        with self.assertRaises(ValueError):policy.reviewed_pages('试稿｜2｜缺第一页')
    def test_retries(self):self.run_rounds(['blue','green'],trials=['red','orange','yellow'],retry=True)
    def test_new_results(self):self.run_rounds(['blue','green'])
    def test_renamed_rejection(self):self.run_rounds(['red','green'])
    def test_same_pixels_reencoded(self):self.run_rounds(['red','green'],reencode=True)
    def test_missing_page(self):self.run_rounds(['blue'])
    def test_connection_loss(self):self.run_rounds(['green','blue'],True)

if __name__=='__main__':unittest.main()
