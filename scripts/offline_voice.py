"""Optional local Vosk. PCM16 mono, 16 kHz, no recording kept on disk."""
import ctypes as c,os,threading,json,re
from learn_pages import HOME
ROOT=HOME/'voice'
MODEL=ROOT/'vosk-model-small-cn-0.22'
LOCK=threading.Lock()
dll=model=handle=None
def available():
    return os.name=='nt' and (ROOT/'vosk/libvosk.dll').is_file() and (MODEL/'am/final.mdl').is_file()
def load():
    global dll,model,handle
    if model:return
    lib=ROOT/'vosk'
    handle=os.add_dll_directory(str(lib))
    dll=c.CDLL(str(lib/'libvosk.dll'))
    for name,ret,args in [
       ('set_log_level',None,[c.c_int]),('model_new',c.c_void_p,[c.c_char_p]),
       ('recognizer_new',c.c_void_p,[c.c_void_p,c.c_float]),
       ('recognizer_accept_waveform',c.c_int,[c.c_void_p,c.c_char_p,c.c_int]),
       ('recognizer_partial_result',c.c_char_p,[c.c_void_p]),('recognizer_result',c.c_char_p,[c.c_void_p]),
       ('recognizer_final_result',c.c_char_p,[c.c_void_p]),('recognizer_free',None,[c.c_void_p])]:
        fn=getattr(dll,'vosk_'+name);fn.argtypes=args;fn.restype=ret
    dll.vosk_set_log_level(-1)
    model=dll.vosk_model_new(str(MODEL).encode('utf8'))
    if not model:raise ValueError('speech model')
def recognize(data):
    if not available() or not 2000<=len(data)<=32000*75 or len(data)%2:raise ValueError('PCM')
    with LOCK:
        load()
        rec=dll.vosk_recognizer_new(model,16000)
        if not rec:raise ValueError()
        try:
            if dll.vosk_recognizer_accept_waveform(rec,data,len(data))<0:raise ValueError()
            result=json.loads(dll.vosk_recognizer_final_result(rec))
            text=re.sub(r'\s+','',result.get('text',''))
            return re.sub(r'(第[一二三四五六七八九十百零两0-9]+)也(?=保留|的|改|加|删|[，。]|$)',r'\1页',text)
        finally:dll.vosk_recognizer_free(rec)

class Live:
    def __init__(self):
        with LOCK:
            load()
            self.rec=dll.vosk_recognizer_new(model,16000)
        if not self.rec:raise ValueError('识别器启动失败')
        self.saved=''
    def accept(self,raw,final=False):
        if not self.rec:return self.saved
        for i in range(0,len(raw),3200):
            data=raw[i:i+3200]
            n=dll.vosk_recognizer_accept_waveform(self.rec,data,len(data))
            if n<0:raise ValueError('识别中断')
            if n:self.saved+=json.loads(dll.vosk_recognizer_result(self.rec)).get('text','')
        if final:
            tail=json.loads(dll.vosk_recognizer_final_result(self.rec)).get('text','')
            self.close()
        else:tail=json.loads(dll.vosk_recognizer_partial_result(self.rec)).get('partial','')
        return re.sub(r'(第[一二三四五六七八九十百零两0-9]+)也(?=保留|的|改|加|删|[，。]|$)',r'\1页',re.sub(r'\s+','',self.saved+tail))
    def close(self):
        if self.rec:
            dll.vosk_recognizer_free(self.rec);self.rec=None
