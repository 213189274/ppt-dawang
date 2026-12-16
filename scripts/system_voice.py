"""Windows default recording endpoint. Explicit start only. Audio stays in RAM."""
import ctypes as c
from ctypes import wintypes as t
import time,threading,secrets,os,array,math
import offline_voice
class Format(c.Structure):
    _pack_=1
    _fields_=[('tag',t.WORD),('channels',t.WORD),('rate',t.DWORD),('bps',t.DWORD),
              ('align',t.WORD),('bits',t.WORD),('extra',t.WORD)]
class Header(c.Structure):
    _fields_=[('data',c.c_void_p),('size',t.DWORD),('received',t.DWORD),
              ('user',c.c_size_t),('flags',t.DWORD),('loops',t.DWORD),
              ('next',c.c_void_p),('reserved',c.c_size_t)]
def available():return os.name=='nt' and offline_voice.available()
def stream(rec):
    w=c.windll.winmm
    h=c.c_void_p()
    # WAVE_MAPPER chooses the current Windows default every time the user starts.
    fmt=Format(1,1,16000,32000,2,16,0)
    def ok(code):
        if code:raise OSError(code,'wave input')
    ok(w.waveInOpen(c.byref(h),c.c_uint(0xffffffff),c.byref(fmt),0,0,0))
    pool=[]
    try:
        idx=t.UINT()
        cap=c.create_string_buffer(80)
        if not w.waveInGetID(h,c.byref(idx)) and not w.waveInGetDevCapsW(idx,cap,len(cap)):
            rec.device=c.wstring_at(c.addressof(cap)+8,32).split('\0')[0]
        for i in range(8):
            buf=c.create_string_buffer(3200);hdr=Header(c.addressof(buf),len(buf))
            ok(w.waveInPrepareHeader(h,c.byref(hdr),c.sizeof(hdr)));pool.append((buf,hdr))
            ok(w.waveInAddBuffer(h,c.byref(hdr),c.sizeof(hdr)))
        ok(w.waveInStart(h))
        pos=0
        while rec.alive():
            buf,hdr=pool[pos]
            if not hdr.flags&1:
                time.sleep(.01);continue
            rec.push(buf.raw[:hdr.received])
            ok(w.waveInAddBuffer(h,c.byref(hdr),c.sizeof(hdr)))
            pos=(pos+1)%len(pool)
        w.waveInReset(h)
        for buf,hdr in pool[pos:]+pool[:pos]:
            if hdr.flags&1 and hdr.received:rec.push(buf.raw[:hdr.received])
    finally:
        w.waveInReset(h)
        for buf,hdr in pool:w.waveInUnprepareHeader(h,c.byref(hdr),c.sizeof(hdr))
        w.waveInClose(h)
class Session:
    def __init__(self):
        self.token=secrets.token_hex(24)
        self.start=self.seen=time.monotonic()
        self.stop=threading.Event()
        self.done=threading.Event()
        self.device='Windows 默认输入'
        self.level=self.peak=0
        self.data=bytearray()
        self.speech=offline_voice.Live()
        self.offset=0
        self.error=''
    def alive(self):
        return not self.stop.is_set() and time.monotonic()-self.seen<4 and time.monotonic()-self.start<61
    def push(self,raw):
        if not raw:return
        a=array.array('h',raw)
        self.level=min(100,round(math.sqrt(sum(x*x for x in a)/len(a))/36))
        self.peak=max(self.peak,self.level)
        self.data.extend(raw)
    def run(self):
        try:stream(self)
        except Exception:self.error='无法打开电脑默认麦克风。请检查麦克风静音键、Windows 隐私权限或切换到浏览器听写。'
        finally:
            if not self.stop.is_set() and time.monotonic()-self.seen>=4:
                self.data.clear();self.error='页面连接中断，录音已丢弃。'
            self.done.set()
            self.stop.wait(12)
            with LOCK:
                if current is self:self.data.clear();self.speech.close()
LOCK=threading.Lock()
current=None
def handle(info):
    global current
    action=info.get('op')
    with LOCK:
        if action=='start':
            if not available():return dict(error='本机语音组件不可用。')
            if current and not current.done.is_set():return dict(error='另一处正在听写，请先停止。')
            current=Session()
            threading.Thread(target=current.run,daemon=True).start()
            return dict(token=current.token)
        rec=current
        if not rec or not secrets.compare_digest(rec.token,str(info.get('token',''))):return dict(error='听写已结束，请重试。')
        if action=='level':
            rec.seen=time.monotonic()
            end=len(rec.data)
            partial=rec.speech.accept(bytes(rec.data[rec.offset:end]))
            rec.offset=end
            return dict(text=partial,level=rec.level,device=rec.device,seconds=len(rec.data)//32000,done=rec.done.is_set(),error=rec.error)
        if action not in ('finish','cancel'):raise ValueError()
        rec.stop.set();current=None
    rec.done.wait(1.5)
    try:
        if action=='cancel':return dict(ok=True)
        if rec.error:return dict(error=rec.error)
        if not rec.done.is_set() or len(rec.data)<2000 or rec.peak<1:return dict(error='没有收到声音，请检查系统默认输入和耳机静音键。')
        text=rec.speech.accept(bytes(rec.data[rec.offset:]),True)
        return dict(text=text) if text else dict(error='收到声音，但没有听清。请靠近麦克风，或切换到浏览器听写。')
    except Exception:return dict(error='离线转写失败，请切换到浏览器听写。')
    finally:rec.data.clear();rec.speech.close()
