"""Run with python cloud/test_service.py. Temporary isolated database, no provider calls."""
import os,tempfile,sys,base64,json,unittest,io
from pathlib import Path
from unittest.mock import patch
from cryptography.fernet import Fernet
from fastapi.testclient import TestClient
from PIL import Image
tmp=tempfile.TemporaryDirectory()
os.environ.update(DATABASE_URL='sqlite:///'+tmp.name+'/test.db',SITE_ORIGIN='http://localhost',SITE_URL='http://localhost/',STORAGE_DIR=tmp.name,VAULT_KEY=Fernet.generate_key().decode(),REDIS_URL='',S3_BUCKET='')
import app
app.init()
def login(name):
    client=TestClient(app.app)
    body=dict(email=name+'@example.test',password='sample-password')
    response=client.post('/register',json=body)
    assert response.status_code==200,response.text
    client.headers.update({'Authorization':'Bearer '+client.post('/login',json=body).json()['token']})
    return client
img=app.model_tasks.pictures((app.model_tasks.ROOT/'docs/weave2.jpg').read_bytes())
data=base64.b64encode(img).decode()
class Test(unittest.TestCase):
    def test_design_history_and_downloads(self):
        c=login('design')
        def key(name):
            profiles=c.post('/keys',json=dict(name=name,model='demo',key='local-test-key')).json()['profiles']
            return next(p['id'] for p in profiles if p['name']==name)
        def png(color):
            buf=io.BytesIO()
            Image.new('RGB',(160,90),color).save(buf,'PNG')
            return buf.getvalue()
        payload=dict(group='studio',text='设计单页',task='image',mode='image',viewType='image',request='重新设计第8页',
                     targets=['page-08.png'],consent='run-selected-material',files=[],requireImage=True,
                     writer=key('DeepSeek'),artist=key('OpenAI · Image'))
        trial=png('red')
        final=png('blue')
        plan='{"pages":[{"title":"产品","body":"证据","design":"主体居中"}]}'
        redo='{"pages":[{"design":"左侧展示产品，右侧放大构件"}]}'
        for second in (final,trial,TimeoutError()):
            thread=app.uid()
            i=c.post('/job',json=dict(payload,thread=thread)).json()['id']
            path='/result/'+i+'/page-08.png'
            with patch('model_tasks.ask',side_effect=[plan,redo]),patch('model_tasks.image',side_effect=[trial,second]) as draw:
                app.process(i)
                self.assertEqual(draw.call_count,2)
            progress=c.get('/progress/'+i).json()
            self.assertFalse(progress['running'])
            if second==final:
                self.assertTrue(progress['secondPassReady'])
                self.assertEqual(progress['files'],['page-08.png'])
                self.assertEqual(c.get(path).content,final)
            else:
                self.assertEqual(progress['files'],[])
                self.assertIn('未交付试稿',progress['status'])
                self.assertEqual(c.get(path).status_code,404)
            files=list(app.root.glob('*/'+i+'/*'))
            self.assertFalse(any(f.read_bytes()==trial for f in files))
            self.assertEqual(c.get('/threads/'+thread).json()['jobs'][0]['request'],payload['request'])
            self.assertTrue(c.delete('/threads/'+thread).is_success)

    def test_service(self):
        c=login('one');other=login('two')
        self.assertEqual(TestClient(app.app).get('/keys').status_code,401)
        for i in range(2):
            res=c.post('/keys',json=dict(model='demo',key='test-secret-'+str(i),alias='alias'+str(i),name='DeepSeek'))
            self.assertNotIn('test-secret',res.text)
        keys=res.json()['profiles']
        self.assertEqual(len(keys),2)
        self.assertNotIn('test-secret',str(app.run('select data from profiles')))
        self.assertEqual(other.get('/keys').json()['profiles'],[])
        pic=c.post('/cases',json=dict(title='灯具设计',data=data)).json()['id']
        self.assertEqual(other.get('/cases/'+pic).status_code,404)
        self.assertEqual(c.get('/cases/'+pic).status_code,200)
        self.assertTrue(c.delete('/cases/'+pic).is_success)
        profile=next(p for p in keys if p['alias']=='alias1')
        t=app.uid()
        job=dict(thread=t,group='studio',text='演讲手卡',task='script',mode='image',viewType='script-image',request='做一张手卡',targets=[],consent='run-selected-material',writer=profile['id'],files=[dict(name='draft.txt',data='SGk=')],requireImage=True)
        self.assertEqual(c.post('/job',json=job).status_code,400)
        profiles=c.post('/keys',json=dict(name='OpenAI · Image',model='demo',key='test-image-key')).json()['profiles']
        job['artist']=next(p['id'] for p in profiles if p['kind']=='image')
        self.assertEqual(other.post('/job',json=job).status_code,404)
        i=c.post('/job',json=job).json()['id']
        self.assertEqual(c.delete('/threads/'+t).status_code,409)
        self.assertTrue(c.get('/progress/'+i).json()['running'])
        self.assertEqual(other.get('/progress/'+i).status_code,404)
        with patch('model_tasks.ask',return_value='{"pages":[{"title":"读书会","body":"翻到第三页","design":"3 秒"}]}') as call,patch('model_tasks.image',return_value=img) as draw:
            app.process(i);app.process(i)
            self.assertEqual(call.call_args.args[0]['key'],'test-secret-1')
            self.assertEqual(draw.call_count,1)
        result=c.get('/progress/'+i).json()
        self.assertIn('说明.txt',result['files'],result)
        self.assertIn('page-01.png',result['files'])
        self.assertEqual(other.get('/result/'+i+'/page-01.png').status_code,404)
        self.assertEqual(c.get('/result/'+i+'/page-01.png').content,img)
        self.assertEqual(c.get('/sources/'+t+'/0').content,b'Hi')
        self.assertEqual(c.get('/threads/'+t).json()['jobs'][0]['request'],job['request'])
        self.assertEqual(other.delete('/threads/'+t).status_code,404)
        self.assertEqual(len(c.get('/threads').json()),1)
        self.assertTrue(c.delete('/threads/'+t).is_success)
        self.assertEqual(c.get('/threads').json(),[])
        self.assertEqual(c.get('/result/'+i+'/page-01.png').status_code,404)
        self.assertTrue(c.post('/logout',json={}).is_success)
        self.assertEqual(c.get('/keys').status_code,401)
    def test_clients(self):
        import local_api
        with patch.object(local_api,'PROFILES',{}):
            a=local_api.change(dict(name='Kimi · 月之暗面',model='kimi',key='one-key'))
            b=local_api.change(dict(name='Kimi · 月之暗面',model='kimi',key='two-key'))
            self.assertEqual(len(b['profiles']),2)
            self.assertNotIn('one-key',str(a))
            self.assertEqual(len(local_api.change(dict(remove=a['profiles'][0]['id']))['profiles']),1)
    def test_provider_protocols(self):
        for name,(kind,url) in app.local_api.endpoints().items():
            p=dict(name=name,kind=kind,url=url,model='test',key='not-a-key')
            result={'output':[{'content':[{'type':'output_text','text':'OK'}]}],'content':[{'type':'text','text':'OK'}],'choices':[{'message':{'content':'OK'}}],'data':[{'b64_json':data}]}
            with patch('providers.request',return_value=result) as req:
                app.model_tasks.probe(p);self.assertEqual(req.call_args.args[0],url)
    def test_layer(self):
        with tempfile.TemporaryDirectory() as td,patch('model_tasks.ask',return_value='{"pages":[{"title":"测试","body":"正文","layers":[{"kind":"text","text":"第一章","box":[40,40,900,110]}]}]}'):
            out=Path(td)/'output';out.mkdir()
            p=dict(task='rebuild',mode='rebuild',confirmed=True,files=[dict(name='page.png',data=data)],text='只还原标题')
            result=app.model_tasks.produce(p,out,{'model':'test'},None,lambda x:None)
            self.assertTrue((out/result['proof']['name']).exists())
            self.assertEqual(len(result['proof']['renders']),1)
if __name__=='__main__':
    try:unittest.main()
    finally:app.db.dispose();tmp.cleanup()
