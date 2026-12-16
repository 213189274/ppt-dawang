"""Optional, per-model API profiles. Account secrets are kept in process memory."""
import json,os,re,secrets,threading,urllib.parse
import providers

PROFILES={}
LOCK=threading.Lock()
DEFAULTS={
 'OpenAI · Responses':('responses','https://api.openai.com/v1/responses'),
 'OpenAI · Chat Completions':('chat','https://api.openai.com/v1/chat/completions'),
 'Kimi · 月之暗面':('chat','https://api.moonshot.cn/v1/chat/completions'),
 '小米 MiMo':('chat','https://api.xiaomimimo.com/v1/chat/completions'),
 '中国电信 · 星辰 TeleChat3-438B-A24B':('chat','https://openapi.teleagi.cn/aipaas/algo/v1/telechat3-438b-a24b/v1/chat/completions'),
 '中国电信 · 星辰 TokenHub':('chat','https://ai.ctaigw.cn/v1/chat/completions'),
 '阿里云百炼 · 通义千问':('chat','https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions'),
 '火山方舟 · 豆包':('chat','https://ark.cn-beijing.volces.com/api/v3/chat/completions'),
 '腾讯混元':('chat','https://api.hunyuan.cloud.tencent.com/v1/chat/completions'),
 '百度智能云 · 千帆':('chat','https://qianfan.baidubce.com/v2/chat/completions'),
 '智谱 GLM':('chat','https://open.bigmodel.cn/api/paas/v4/chat/completions'),
 '科大讯飞 · 星火':('chat','https://spark-api-open.xf-yun.com/v1/chat/completions'),
 '硅基流动':('chat','https://api.siliconflow.cn/v1/chat/completions'),
 'Google Gemini':('chat','https://generativelanguage.googleapis.com/v1beta/openai/chat/completions'),
 'DeepSeek':('chat','https://api.deepseek.com/chat/completions'),
 'Claude · Messages':('messages','https://api.anthropic.com/v1/messages'),
 '火山方舟 · Seedream':('image','https://ark.cn-beijing.volces.com/api/v3/images/generations'),
 'OpenAI · Image':('image','https://api.openai.com/v1/images/generations')
}
def endpoints():
    choices=DEFAULTS.copy()
    # Extra destinations must be authorized by the local operator, not a website.
    for var,protocol in [('PPT_DAWANG_CHAT_URL','chat'),('PPT_DAWANG_IMAGE_URL','image'),('PPT_DAWANG_RESPONSES_URL','responses')]:
        url=os.getenv(var,'')
        if not url:continue
        u=urllib.parse.urlsplit(url)
        if u.scheme=='https' and u.hostname and not (u.username or u.password or u.query or u.fragment):
            choices['自定义 '+protocol+' · '+u.hostname]=(protocol,url)
    return choices

def public():
    with LOCK:
        return {'endpoints':endpoints(),'profiles':[dict(id=i,alias=v.get('alias',''),name=v['name'],model=v['model'],kind=v['kind']) for i,v in PROFILES.items()]}

def change(obj):
    with LOCK:
        if obj.get('remove'):
            PROFILES.pop(obj['remove'],None)
        else:
            name=obj['name'];model=obj['model'];key=obj['key']
            kind,url=endpoints()[name]
            if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._:/-]{0,119}',model):raise ValueError('model')
            if not re.fullmatch(r'[\x21-\x7e]{1,4096}',key):raise ValueError('key')
            alias=str(obj.get('alias','')).strip()[:36]
            if key in alias or key in model:raise ValueError('secret in label')
            new_id=secrets.token_hex(16)
            PROFILES[new_id]=dict(name=name,alias=alias or '密钥 '+new_id[:5],model=model,key=key,kind=kind,url=url)
    return public()
def get(ident):
    with LOCK:return PROFILES.get(ident)
def run(profile,out,prompt,pages,job):
    kind=profile['kind'];url=profile['url'];key=profile['key'];model=profile['model']
    if kind=='image':
        return providers.completed(out,pages,key,job,model=model,url=url)
    text=prompt+'\n这是文字接口，不操作电脑。仅依据材料生成逐页稿，不声称已制作文件。只返回 JSON 对象 {"pages":[{"title":"标题","body":"摘要","design":"版式和图证"}]}，标题最多56字，首页副题最多94字，其余正文每页1至180字，分段拆页，最多100页。'
    if kind=='responses':
        result=providers.request(url,key,dict(model=model,input=text,store=False))
        answer='\n'.join(part['text'] for m in result['output'] if m.get('type')=='message' for part in m.get('content',[]) if part.get('type')=='output_text')
    else:
        body=dict(model=model,messages=[dict(role='user',content=text)])
        if kind=='messages':
            body['max_tokens']=8192
            result=providers.request(url,key,body,anthropic=True)
            answer='\n'.join(part['text'] for part in result['content'] if part.get('type')=='text')
        else:answer=providers.request(url,key,body)['choices'][0]['message']['content']
    if not isinstance(answer,str) or not answer.strip():raise ValueError('empty response')
    providers.text_reply(out,answer)

