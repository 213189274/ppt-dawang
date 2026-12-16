import sys,json,tempfile,unittest,subprocess
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import gpt_settings,providers,workbench,task_methods

class Settings(unittest.TestCase):
    def test_model_options(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            item=dict(slug='test-model',visibility='list',supported_reasoning_levels=[{'effort':'persistent'}],service_tiers=[dict(id='priority',description='1.5x speed')])
            (root/'models_cache.json').write_text(json.dumps(dict(models=[item,dict(slug='secret',visibility='hide')])))
            meta=gpt_settings.catalog(root)
            self.assertEqual(list(meta['models']),['test-model'])
            self.assertEqual(meta['models']['test-model']['fast'],'1.5×')
            with patch.object(gpt_settings,'catalog',return_value=meta):
                req=dict(model='test-model',effort='persistent',speed='priority')
                args=gpt_settings.options('codex',req)
                self.assertIn('model_reasoning_effort="persistent"',args)
                self.assertIn('service_tier="priority"',args)
                for bad in [dict(model='../bad'),dict(effort='bad'),dict(speed='ultra"')]:
                    with self.assertRaises(ValueError):gpt_settings.options('codex',req|bad)
                out=root/'output';out.mkdir()
                with patch.object(subprocess,'run',return_value=subprocess.CompletedProcess([],0)) as run:
                    providers.run_agent('codex','codex',root,'sample',args)
                    self.assertTrue(set(args).issubset(run.call_args.args[0]))
                    self.assertFalse(run.call_args.kwargs['shell'])
    def test_flow_assets(self):
        self.assertEqual(set(task_methods.METHODS),workbench.MODES|{'studio','library'})
        for ref,pic,how,verify in task_methods.METHODS.values():
            self.assertTrue((workbench.D/'references'/(ref+'.md')).is_file())
            self.assertTrue((workbench.DOC/(pic+'.jpg')).is_file())
            self.assertTrue(how and verify)
    def test_clean_install(self):
        with tempfile.TemporaryDirectory() as d,patch.object(workbench,'HOME',Path(d)),patch.object(workbench,'ROOT',Path(d)),patch.object(workbench,'PHOTOS',{}):
            rows=json.loads(workbench.index())
            self.assertEqual(len(rows),15)
            self.assertTrue(all(workbench.PHOTOS[r['pic']].is_file() for r in rows))
    def test_local_images(self):
        import connect_cases
        from contextlib import closing
        with tempfile.TemporaryDirectory() as temp,patch.object(workbench,'HOME',Path(temp)),patch.object(workbench,'ROOT',Path(temp)),patch.object(workbench,'PHOTOS',{}):
            source=Path(temp)/'folder';source.mkdir();f=source/'test.jpg';from PIL import Image
            Image.new('RGB',(720,450)).save(f)
            with closing(connect_cases.open_index(Path(temp))) as c:
                c.execute('insert into sources values(?,?)',('test',json.dumps({'path':str(source)})))
                c.execute('insert into items values(?,?,?,?,?,?,?,?,?)',('test',str(f),'1','title','body','layout','image','preview',''))
                c.commit()
            row=json.loads(workbench.index())[0]
            self.assertEqual(workbench.PHOTOS[row['pic']],f.resolve())


class GateAndProfiles(unittest.TestCase):
    def test_model_keys_are_separate_and_hidden(self):
        import local_api
        with patch.object(local_api,'PROFILES',{}):
            for name in ('alpha','beta'):
                data=local_api.change(dict(name='DeepSeek',model=name,key='fixture-'+name))
            self.assertEqual(len(data['profiles']),2)
            self.assertNotIn('fixture-',json.dumps(data))
            for row in data['profiles']:
                key=local_api.get(row['id'])['key']
                self.assertEqual(key,'fixture-'+row['model'])
                local_api.change(dict(remove=row['id']))
            self.assertFalse(local_api.public()['profiles'])
    def test_all_text_responses(self):
        import local_api
        text=json.dumps({'pages':[dict(title='Demo',body='For tests')]})
        examples={'responses':dict(output=[dict(type='message',content=[dict(type='output_text',text=text)])]),'messages':dict(content=[dict(type='text',text=text)]),'chat':dict(choices=[dict(message=dict(content=text))])}
        for kind,reply in examples.items():
            with tempfile.TemporaryDirectory() as d,patch.object(providers,'request',return_value=reply):
                local_api.run(dict(kind=kind,url='https://example.invalid/api',model='test',key='dummy'),Path(d),'sample',[],{})
                self.assertEqual(json.loads((Path(d)/'逐页稿.json').read_text('utf8')),json.loads(text))
    def test_missing_and_inconsistent_review_fails(self):
        import review_gate,shutil
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);out=root/'output';out.mkdir()
            baselines=review_gate.save_baselines([workbench.DOC/'weave.jpg'],root/'reference-layouts.json')
            f=out/'demo.pptx';shutil.copy2(workbench.D/'examples/field.pptx',f)
            with self.assertRaises(ValueError):review_gate.inspect(out,baselines)
            pages=[]
            for n in range(1,6):
                sample=workbench.DOC/('field'+(str(n-1) if n>1 else '')+'.jpg')
                shutil.copy2(sample,out/sample.name)
                pages.append(dict(page=n,reference=next(iter(baselines)),render=sample.name,render_sha256=review_gate.digest(sample),claim='synthetic test',evidence='synthetic test',layout='synthetic test',readability='synthetic test',comparison='TEST FIXTURE '+str(n),visual_review=True,verdict='pass'))
            def write():
                (out/'review.json').write_text(json.dumps(dict(files=[dict(name=f.name,sha256=review_gate.digest(f),pages=pages)])),encoding='utf8')
            write();self.assertIn(f.name,review_gate.inspect(out,baselines))
            pages[-1]['verdict']='revise';write()
            with self.assertRaises(ValueError):review_gate.inspect(out,baselines)
            pages.pop();write()
            with self.assertRaises(ValueError):review_gate.inspect(out,baselines)

