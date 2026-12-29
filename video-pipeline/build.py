#!/usr/bin/env python3
"""project.json + assets/ -> finished MP4.   build.py projects/NAME [--tts edge|files|espeak] [--draft]
narration -> timeline -> stems (narration/music/sfx with ducking) -> picture -> subtitles -> mp4"""
import argparse, asyncio, hashlib, json, math, os, pathlib, random, re, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, cv2, soundfile as sf, pyloudnorm, pysubs2
from scipy.signal import fftconvolve, butter, sosfilt
from PIL import Image, ImageDraw, ImageFont

W,H,FPS,SR=1920,1080,25,48000
VOICE_LUFS=-16.0
MUSIC_SPEECH,MUSIC_PAUSE=0.13,0.28      # share of narration loudness
LEAD,XF=1.5,0.5
FB="/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf"
FS="/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"
FL="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
GOLD=(232,190,110)
def run(*a): subprocess.run([str(x) for x in a],check=True)

# ---------- narration
async def edge(text,out,voice,rate):
    import edge_tts, ssl
    from edge_tts import communicate as c
    ca=os.environ.get("SSL_CERT_FILE")
    if ca and hasattr(c,"_SSL_CTX"): c._SSL_CTX.load_verify_locations(ca)
    proxy=os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    await edge_tts.Communicate(text,voice,rate=rate,proxy=proxy).save(str(out))
def narrate(P,proj,mode):
    d=P/"work/voice"; d.mkdir(parents=True,exist_ok=True); n=0
    for s in proj["scenes"]:
        for l in s["lines"]:
            n+=1; l["id"]=f"{n:03d}"
            key=hashlib.md5(f"{mode}{proj['voice']}{proj['rate']}{l['say']}".encode()).hexdigest()[:10]
            wav=d/f"{l['id']}_{key}.wav"
            if mode=="files":
                src=next(iter(sorted((P/"narration").glob(l["id"]+".*"))),None)
                if not src: sys.exit(f"narration/{l['id']}.* is missing")
            elif not wav.exists():
                src=d/f"{key}.raw"
                if mode=="edge":
                    for k in range(4):
                        try: asyncio.run(edge(l["say"],src,proj["voice"],proj["rate"])); break
                        except Exception as e:
                            if k==3: raise
                            print("retry",l["id"],e)
                else: run("espeak-ng","-v","ar","-s","150","-w",src,l["say"])
            if mode=="files" or not wav.exists():
                # trim silence at both ends, keep natural tails
                run("ffmpeg","-v","error","-y","-i",src,"-af","silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,highpass=f=70","-ar",SR,"-ac",1,wav)
            x,_=sf.read(wav); l["wav"]=str(wav); l["dur"]=len(x)/SR

def timeline(proj):
    t=LEAD; shots=[]
    for si,s in enumerate(proj["scenes"]):
        s["start"]=t-(LEAD if si==0 else .8)
        for l in s["lines"]:
            l["t"]=t; end=t+l["dur"]+l["pause"]; n=len(l["visual"])
            for i,v in enumerate(l["visual"]):
                a,b=t+(end-t)*i/n,t+(end-t)*(i+1)/n
                if shots and shots[-1]["v"]==v and shots[-1]["scene"]==si: shots[-1]["b"]=b
                else: shots.append(dict(v=v,a=a,b=b,scene=si))
            t=end
        t+=.8
    shots[0]["a"]=0; total=t+1.0; shots[-1]["b"]=total
    for i in range(len(shots)-1): shots[i]["b"]=shots[i+1]["a"]
    return shots,total

# ---------- audio
def lufs(x,target):
    return x*10**((target-pyloudnorm.Meter(SR).integrated_loudness(x))/20)
def reverb(x,sec,wet,seed=1):
    r=np.random.default_rng(seed); n=int(sec*SR); e=np.exp(-5*np.arange(n)/n)[:,None]
    ir=r.normal(size=(n,2))*e; ir=sosfilt(butter(2,3500,"low",fs=SR,output="sos"),ir,axis=0); ir/=np.sqrt((ir**2).sum(0))
    y=np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in (0,1)],1); return x*(1-wet)+y*wet
def synth_music(total):
    """Original slow score: string pad, low drone and sparse plucked notes, D minor."""
    n=int(total*SR); out=np.zeros((n,2)); r=random.Random(7)
    ch=[(38,[50,57,62,65]),(34,[50,53,58,62]),(31,[50,55,58,62]),(33,[49,52,57,64]),(38,[50,57,62,69]),(36,[52,55,60,64]),(34,[50,53,58,65]),(33,[49,57,61,64])]
    f=lambda m:440*2**((m-69)/12); bar=8.0; k=0; t=0
    def tone(fr,ln,harm,det):
        x=np.arange(int(ln*SR))/SR; v=1+.0025*np.sin(2*np.pi*4.6*x)
        ph=2*np.pi*np.cumsum(fr*det*v)/SR
        return sum(np.sin(h*ph)*a for h,a in harm)
    while t<total:
        bass,notes=ch[k%len(ch)]; ln=bar+3
        x=np.arange(int(ln*SR))/SR; env=np.clip(x/2.5,0,1)*np.clip((ln-x)/3,0,1); i=int(t*SR); m=min(len(x),n-i)
        dens=.75+.25*math.sin(t/37)
        for j,nn in enumerate([bass+12]+notes):
            harm=[(1,1),(2,.45),(3,.22),(4,.1),(5,.05)]
            for c,d in ((0,.9985),(1,1.0015)):
                out[i:i+m,c]+=(tone(f(nn),ln,harm,d)*env)[:m]*(.05 if j else .10)*dens
        if k%8>=1:
            for b in range(4):
                if r.random()<.6:
                    st=int((t+b*2+r.choice([0,1]))*SR); pl=3.0; y=np.arange(int(pl*SR))/SR; fr=f(r.choice(notes)+12)
                    s=sum(np.sin(2*np.pi*fr*h*y)*np.exp(-y*(1.3+h*.9))/h for h in range(1,7))*np.clip(y/.004,0,1)
                    q=min(len(s),n-st); p=r.uniform(.35,.65)
                    if q>0: out[st:st+q,0]+=s[:q]*.11*(1-p)*2; out[st:st+q,1]+=s[:q]*.11*p*2
        t+=bar; k+=1
    return reverb(sosfilt(butter(2,4200,"low",fs=SR,output="sos"),out,axis=0),3.5,.45)
def sfx_sound(kind):
    r=np.random.default_rng(3)
    if kind=="boom":
        x=np.arange(int(3*SR))/SR; m=np.sin(2*np.pi*(42*x+9*(1-np.exp(-x*9))))*np.exp(-x*1.7)*np.clip(x/.01,0,1); g=.5
    elif kind=="whoosh":
        x=np.arange(int(1.3*SR))/SR; m=sosfilt(butter(2,[250,1800],"band",fs=SR,output="sos"),r.normal(size=len(x)))*np.sin(np.pi*x/1.3)**3; g=.35
    else:
        x=np.arange(int(1.1*SR))/SR; m=sosfilt(butter(2,[1800,7000],"band",fs=SR,output="sos"),r.normal(size=len(x)))
        e=np.zeros(len(x)); 
        for a in (.05,.18,.27,.45,.62,.8): e+=np.exp(-((x-a)/.035)**2)*r.uniform(.4,1)
        m=m*e; g=.16
    m=m/np.abs(m).max()*g; return reverb(np.stack([m,m],1),1.2,.25)
def load_any(p,ch=2):
    raw=subprocess.run(["ffmpeg","-v","error","-i",str(p),"-f","f32le","-ac",str(ch),"-ar",str(SR),"-"],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,ch).astype(np.float64)
def audio(P,proj,total):
    n=int(total*SR); voice=np.zeros(n); sx=np.zeros((n,2)); talk=np.zeros(n,bool)
    lines=[l for s in proj["scenes"] for l in s["lines"]]
    for l in lines:
        x,_=sf.read(l["wav"]); x=x/ (np.sqrt((x[np.abs(x)>.01]**2).mean())+1e-9)*.1
        k=int(.012*SR); x[:k]*=np.linspace(0,1,k); x[-k:]*=np.linspace(1,0,k)
        i=int(l["t"]*SR); voice[i:i+len(x)]+=x[:n-i]; talk[i:i+len(x)]=True
        if l.get("sfx"):
            y=sfx_sound(l["sfx"]); a=max(0,int((l["t"]-(.7 if l["sfx"]!="boom" else .25))*SR)); m=min(len(y),n-a); sx[a:a+m]+=y[:m]
    v=np.stack([voice,voice],1); v=lufs(v,VOICE_LUFS)
    f=next(iter(sorted(P.glob("assets/music.*"))),None)
    if f:
        x=load_any(f); fd=2*SR; ramp=np.linspace(0,1,fd)[:,None]; mu=x
        while len(mu)<n: mu=np.concatenate([mu[:-fd],mu[-fd:]*np.sqrt(1-ramp)+x[:fd]*np.sqrt(ramp),x[fd:]])
        mu=mu[:n]
    else: mu=synth_music(total)
    mu=lufs(mu,VOICE_LUFS)
    # ducking: starts 0.25s before speech, 0.35s attack / 0.6s release, dips shorter than 0.6s are ignored
    step=SR//100; tk=talk[::step].copy(); g=np.where(tk)[0]
    for a,b in zip(g[:-1],g[1:]):
        if 1<b-a<60: tk[a:b]=True
    tk2=tk.copy(); tk2[:-25]|=tk[25:]
    cur=MUSIC_PAUSE; e=np.empty(len(tk2)); up=(MUSIC_PAUSE-MUSIC_SPEECH)/60; dn=(MUSIC_PAUSE-MUSIC_SPEECH)/35
    for i,s in enumerate(tk2): cur=max(MUSIC_SPEECH,cur-dn) if s else min(MUSIC_PAUSE,cur+up); e[i]=cur
    env=np.interp(np.arange(n)/step,np.arange(len(e)),e)
    fi=int(2.5*SR); fo=int(4*SR); env[:fi]*=np.linspace(0,1,fi)**2; env[-fo:]*=np.linspace(1,0,fo)**2
    mu=mu*env[:,None]
    A=P/"output/stems"; A.mkdir(parents=True,exist_ok=True)
    for k,x in dict(narration=v,music=mu,sfx=sx).items(): sf.write(A/f"{k}.wav",np.clip(x,-1,1),SR,subtype="PCM_24")
    run("ffmpeg","-v","error","-y",*sum((["-i",A/f"{k}.wav"] for k in ("narration","music","sfx")),[]),"-filter_complex","amix=inputs=3:normalize=0,alimiter=limit=0.84:level=0,aresample=48000","-c:a","pcm_s24le",P/"output/stems/mix.wav")
    ts=e[tk2]; ps=e[~tk2]
    print(f"audio: music gain {ts.min():.2f} under speech, {ps.max():.2f} in pauses")

# ---------- picture
IMG=(".jpg",".jpeg",".png",".webp",".tif"); VID=(".mp4",".webm",".ogv",".mov",".mpg")
def find(P,v,draft):
    for e in IMG+VID:
        f=P/"assets"/(v+e)
        if f.exists(): return str(f)
    if not draft: sys.exit(f"assets/{v}.* is missing")
    return None
_c={}
def grade(im,lv=None):
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); lo,hi=lv or np.percentile(g,(1,99))
    v=np.clip((np.arange(256)-lo)/(hi-lo+1),0,1); v=v*v*(3-2*v)*.55+v*.45           # warm silver print, as a lookup table
    c=np.stack([v*205+14,v*226+9,v*243+7],1)*.93
    return cv2.LUT(cv2.cvtColor(g,cv2.COLOR_GRAY2BGR),np.clip(c,0,255).astype(np.uint8)[None])
def cover(im,w,h):
    s=max(w/im.shape[1],h/im.shape[0])
    if s==1: return im
    im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
    return im
def still(path,name):
    if path in _c: return _c[path]
    if path is None: 
        r=np.random.default_rng(abs(hash(name))%999); im=cv2.resize(r.integers(20,200,(5,8,3),np.uint8),(1920,1080),interpolation=cv2.INTER_CUBIC)
    else: im=cv2.imread(path)
    if im is None: raise SystemExit(f"cannot read {path}")
    flat=name.startswith(('doc_','map_')); im=im if flat else grade(im); ar=im.shape[1]/im.shape[0]
    if ar>1.25: r=("wide",cover(im,int(W*1.25),int(H*1.25)))
    else:
        bg=cv2.GaussianBlur(cv2.resize(cover(im,W//4,H//4),None,fx=1,fy=1),(0,0),14); bg=cv2.resize(bg,None,fx=5,fy=5)
        s=min(H*1.12/im.shape[0],W*.62/im.shape[1])
        r=("tall",(bg*.38).astype(np.uint8),cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC))
    if len(_c)>14: _c.clear()
    _c[path]=r; return r
def cam(im,cx,cy,z):
    """z=1 shows the largest 16:9 window; cx,cy in 0..1 travel inside the picture."""
    h,w=im.shape[:2]; k=max(W/w,H/h)*z; fw,fh=W/k,H/k
    x=(w-fw)*cx; y=(h-fh)*cy
    return cv2.warpAffine(im,np.float32([[k,0,-x*k],[0,k,-y*k]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
MOV=[(.5,.45,1.0,.5,.4,1.16),(.1,.5,1.12,.9,.45,1.12),(.5,.4,1.2,.5,.5,1.02),(.9,.4,1.12,.15,.5,1.14),(.3,.8,1.12,.6,.15,1.16)]
class Clip:
    def __init__(s,path,start,dur):
        s.c=cv2.VideoCapture(path); s.f=s.c.get(5) or 25; n=s.c.get(7); s.len=n/s.f if n>0 else 0
        s.off=max(0,min(start,s.len-dur-.2)); s.pos=-1; s.im=None; q=[]
        for k in range(6):                                      # one exposure per shot: no flicker
            s.c.set(1,int((s.off+dur*k/6)*s.f)); ok,x=s.c.read()
            if ok: q.append(np.percentile(cv2.cvtColor(x[::4,::4],cv2.COLOR_BGR2GRAY),(1,99.3)))
        s.lv=tuple(np.median(q,0)) if q else None
    def at(s,t):
        t=(t+s.off)%s.len if s.len else t; w=int(t*s.f)
        if s.pos<0 or w<s.pos or w>s.pos+90: s.c.set(1,w); s.pos=w-1
        while s.pos<w:
            ok,im=s.c.read(); s.pos+=1
            if ok: s.im=im
            else: break
        im=grade(cover(s.im,W,H),s.lv); y=(im.shape[0]-H)//2; x=(im.shape[1]-W)//2; return im[y:y+H,x:x+W]
def shot_frame(sh,t,clips):
    p=sh["path"]; a=sh["a"]-XF; d=sh["b"]-sh["a"]+2*XF; u=min(1,max(0,(t-a)/d)); 
    if p and p.lower().endswith(VID):
        if sh["i"] not in clips: clips[sh["i"]]=Clip(p,sh["off"],d)
        return clips[sh["i"]].at(t-a)
    m=MOV[sh["i"]%len(MOV)]; m=(.5,.5,1.0,.5,.45,1.07) if sh['v'].startswith('map_') else (.35,.3,1.0,.38,.35,1.14) if sh['v'].startswith('doc_') else m; r=still(p,sh["v"]); q=[m[j]+(m[j+3]-m[j])*u for j in range(3)]
    if r[0]=="wide": return cam(r[1],*q)
    f=cam(r[1],1-q[0],q[1],q[2]).copy(); fg=r[2]; h,w=fg.shape[:2]; z=.90+.09*u
    side=.5+(.03*(u-.5) if sh["i"]%2 else -.03*(u-.5))
    M=np.float32([[z,0,W*side-w*z/2],[0,z,(H-h*z)*.5]])
    x=cv2.warpAffine(fg,M,(W,H),flags=cv2.INTER_LINEAR); k=cv2.warpAffine(np.full((h,w),255,np.uint8),M,(W,H)); 
    sh_=cv2.resize(cv2.GaussianBlur(cv2.resize(k,(W//8,H//8)),(0,0),5),(W,H)).astype(np.float32)/255
    f=(f*(1-.6*sh_[...,None])).astype(np.uint8); f[k>127]=x[k>127]; return f
def fnt(p,s): return ImageFont.truetype(p,s,layout_engine=ImageFont.Layout.RAQM)
def txt(d,xy,s,f,fill,anchor="mm"):
    s=s.replace(" (","، ").replace(")","")                      # this font has no brackets or dash
    x,y=xy; ar=any("\u0600"<=c<="\u06ff" for c in s); kw=dict(direction="rtl",language="ar") if ar else {}
    d.text((x+3,y+4),s,font=f,fill=(0,0,0,200),anchor=anchor,**kw); d.text((x,y),s,font=f,fill=fill,anchor=anchor,**kw)
def wrap(s,f,w):
    out=[""]; 
    for x in s.split():
        if f.getlength((out[-1]+" "+x).strip())>w and out[-1]: out.append(x)
        else: out[-1]=(out[-1]+" "+x).strip()
    return out
def card_img(c):
    im=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(im); k=c["kind"]; white=(250,245,235,255); gold=GOLD+(255,)
    def shade(x0,y0,x1,y1,a=165):
        s=Image.new("L",(W//8,H//8)); ImageDraw.Draw(s).rectangle((x0//8,y0//8,x1//8,y1//8),fill=a)
        m=np.asarray(s).copy(); m=cv2.resize(cv2.GaussianBlur(m,(0,0),9),(W,H)); b=np.zeros((H,W,4),np.uint8); b[...,3]=m; im.alpha_composite(Image.fromarray(b))
    if k=="title":
        shade(200,330,1720,740,150); f=fnt(FB,118); 
        while f.getlength(c["text"])>1500: f=fnt(FB,f.size-6)
        txt(d,(W/2,480),c["text"],f,white); d.rectangle((W/2-170,590,W/2+170,594),fill=gold); txt(d,(W/2,660),c["sub"],fnt(FS,50),gold)
    elif k=="year":
        shade(480,300,1440,760,190); txt(d,(W/2,470),c["text"],fnt(FL.replace("Sans","Serif").replace(".ttf","-Bold.ttf"),230),white); d.rectangle((W/2-150,610,W/2+150,614),fill=gold); txt(d,(W/2,685),c["sub"],fnt(FB,72),gold)
    elif k=="quote":
        f=fnt(FB,66); ls=wrap(c["text"],f,1250); h=len(ls)*105; y=460-h/2; shade(260,int(y-120),1660,int(y+h+140),205)
        txt(d,(W/2,y-60),"«",fnt(FB,110),gold)
        for i,s in enumerate(ls): txt(d,(W/2,y+50+i*105),s,f,white)
        txt(d,(W/2,y+h+70),c["sub"],fnt(FS,38),gold)
    elif k=="list":
        n=len(c["items"]); y=190; shade(1130,y-70,1870,y+110+n*88,235); txt(d,(1800,y),c["text"],fnt(FB,58),gold,"rm"); d.rectangle((1500,y+52,1800,y+56),fill=gold)
        for i,s in enumerate(c["items"]):
            f=fnt(FS,42); 
            while f.getlength(s)>600: f=fnt(FS,f.size-2)
            yy=y+125+i*88; d.ellipse((1784,yy-8,1800,yy+8),fill=gold); txt(d,(1760,yy),s,f,white,"rm")
    else:
        f=fnt(FB,72); g=fnt(FS,40); w=max(f.getlength(c["text"]),g.getlength(c["sub"])); shade(int(1780-w),610,1880,830,235)
        d.rectangle((1808,640,1815,808),fill=gold); txt(d,(1785,685),c["text"],f,white,"rm"); txt(d,(1785,775),c["sub"],g,gold,"rm")
    a=np.asarray(im).astype(np.float32); y,x=np.where(a[...,3]>0); b=np.s_[y.min():y.max()+1,x.min():x.max()+1]; a=a[b]; return a[...,2::-1].copy(),a[...,3:]/255,b
def cap_img(t):
    im=Image.new("RGBA",(960,70)); d=ImageDraw.Draw(im); f=fnt(FS,30); w=f.getlength(t); d.rectangle((0,8,w+34,60),fill=(0,0,0,175)); d.rectangle((0,8,5,60),fill=GOLD+(255,))
    d.text((20,34),t,font=f,fill=(238,230,214,255),anchor="lm",direction="rtl"); a=np.asarray(im).astype(np.float32); return a[...,2::-1].copy(),a[...,3:]/255
def render(job):
    P,shots,cards,cuts,total,f0,f1,out,subs=job; cv2.setNumThreads(1); ci={}
    r=np.random.default_rng(5); grain=[cv2.resize(r.normal(0,1,(H//2,W//2)).astype(np.float32),(W,H))[...,None].repeat(3,2)*5.5 for _ in range(7)]
    yy,xx=np.mgrid[0:H,0:W]; vig=np.clip(1.12-.62*(((xx/W-.5)*1.25)**2+((yy/H-.5)*1.35)**2)*1.5,0,1).astype(np.float32)[...,None]
    vig=vig*(1-.62*np.clip((yy/H-.80)/.09,0,1)**1.5).astype(np.float32)[...,None]       # darker strip behind subtitles
    vig=vig.repeat(3,2)
    dust=[(r.uniform(0,W),r.uniform(0,H),r.uniform(6,26),r.uniform(-14,4),r.uniform(1.2,4),r.uniform(0,6.3)) for _ in range(55)]
    ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","16","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
    clips={}
    for n in range(f0,f1):
        t=n/FPS; i=next((k for k,s in enumerate(shots) if t<s["b"]),len(shots)-1); s=shots[i]
        f=shot_frame(s,t,clips).astype(np.float32)
        for j,edge in ((i-1,s["a"]),(i+1,s["b"])):
            if 0<=j<len(shots) and abs(t-edge)<XF/2 and shots[j]["scene"]==s["scene"]:
                w=.5-abs(t-edge)/XF; f=f*(1-w)+shot_frame(shots[j],t,clips).astype(np.float32)*w
        f*=vig; f*=1+.018*math.sin(t*23)+.012*math.sin(t*41+1)
        lay=np.zeros((H//2,W//2),np.uint8)
        for x,y,vx,vy,z,ph in dust:
            X=(x+vx*t)%W; Y=(y+vy*t)%H; cv2.circle(lay,(int(X*8),int(Y*8)),int(z*8),int(60+45*math.sin(t*1.3+ph)),-1,cv2.LINE_AA,4)
        f+=cv2.resize(cv2.GaussianBlur(lay,(0,0),1.6),(W,H))[...,None].repeat(3,2)*np.float32(.55)+grain[n%7]
        dip=min([1]+[abs(t-c)/.55 for c in cuts]+[t/1.2,(total-t)/2.0]); f*=max(0,dip)
        for k,(a,b,c) in enumerate(cards):
            if a<=t<b:
                if k not in ci: ci[k]=card_img(c)
                col,al,bx=ci[k]; o=min(1,(t-a)/.5,(b-t)/.4); o=o*o*(3-2*o); al=al*np.float32(o); f[bx]=f[bx]*(1-al)+col*al
        cp=s.get("cap")
        if cp:
            if cp not in ci: ci[cp]=cap_img(cp)
            col,al=ci[cp]; o=max(0,min(1,(t-s["a"]-.2)/.4,(s["b"]-t)/.3)); f[40:110,40:1000]=f[40:110,40:1000]*(1-al*o)+col*al*o
        ff.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes())
    ff.stdin.close(); 
    if ff.wait(): raise SystemExit("ffmpeg failed")
    return out

def subtitles(P,lines):
    s=pysubs2.SSAFile(); s.info.update(PlayResX=str(W),PlayResY=str(H),WrapStyle="0"); y=s.styles["Default"]
    y.fontname="Noto Sans Arabic"; y.fontsize=72; y.bold=True; y.outline=4; y.shadow=2; y.marginv=62; y.marginl=y.marginr=200; y.alignment=pysubs2.Alignment.BOTTOM_CENTER
    for l in lines:
        ws=re.sub("[\u064b-\u0652]","",l.get("sub") or l["say"]).split(); parts=[[]]
        for w in ws:
            parts[-1].append(w); n=sum(map(len,parts[-1]))+len(parts[-1])
            if (n>=24 and w[-1] in ".،:؟") or n>=52: parts.append([])
        if not parts[-1]: parts.pop()
        if len(parts)>1 and len(parts[-1])<3: last=parts.pop(); parts[-1]+=last
        tot=sum(len("".join(p)) for p in parts); t=l["t"]
        for p in parts:
            d=l["dur"]*len("".join(p))/tot; s.append(pysubs2.SSAEvent(int(t*1000),int((t+d)*1000+(150 if p is parts[-1] else 0)),text="\u202b"+" ".join(p)+"\u202c")); t+=d
    s.save(str(P/"work/subs.ass")); s.save(str(P/"output/subtitles.ar.srt"))

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("--tts",default="edge",choices=["edge","files","espeak"]); ap.add_argument("--draft",action="store_true",help="placeholders for missing pictures"); ap.add_argument("--frames",help="quick check: save only these seconds as JPG, e.g. 5,30,60"); ap.add_argument("--seconds",type=float,help="render only the first N seconds"); a=ap.parse_args()
    P=pathlib.Path(a.project).resolve(); (P/"output").mkdir(exist_ok=True); proj=json.load(open(P/"project.json"))
    narrate(P,proj,a.tts); shots,total=timeline(proj); lines=[l for s in proj["scenes"] for l in s["lines"]]
    print(f"{len(lines)} lines, {len(shots)} shots, {total/60:.1f} min")
    use={}; sf_=P/'sources.json'; S=json.load(open(sf_)) if sf_.exists() else {}; caps={k:x['caption'] for g in('clips','photos') for k,x in S.get(g,{}).items()}|S.get('captions',{})
    for i,s in enumerate(shots): s["i"]=i; s["cap"]=caps.get(s["v"]); s["path"]=find(P,s["v"],a.draft); s["off"]=use.get(s["v"],0.); use[s["v"]]=s["off"]+s["b"]-s["a"]+1
    subtitles(P,lines)
    if not a.frames: audio(P,proj,total)
    cards=[]
    for i,l in enumerate(lines):
        c=l.get("card")
        if c: 
            nx=lines[i+1]["t"]-.05 if i+1<len(lines) else total
            e=min(nx,l["t"]+max(3.4,l["dur"]+l["pause"]*.8)); 
            if c["kind"] in("year","title"): e=min(e,l["t"]+4.6)
            cards.append((l["t"]+.15,e,c))
    cuts=[s["start"] for s in proj["scenes"][1:]]
    if a.frames:
        d=P/"work/check"; d.mkdir(exist_ok=True); fr=[int(float(x)*FPS) for x in a.frames.split(",")]
        with ProcessPoolExecutor(os.cpu_count()) as ex: vs=list(ex.map(render,[(P,shots,cards,cuts,total,n,n+1,str(d/f"{n:06d}.mp4"),None) for n in fr]))
        for n,v in zip(fr,vs): run("ffmpeg","-v","error","-y","-i",v,"-vf",f"setpts=PTS+{n/FPS}/TB,ass={P/'work/subs.ass'}","-frames:v",1,v[:-3]+"jpg"); os.remove(v)
        return print("frames in",d)
    N=int((min(total,a.seconds) if a.seconds else total)*FPS); w=os.cpu_count() or 4; k=w*3
    jobs=[(P,shots,cards,cuts,total,N*i//k,N*(i+1)//k,str(P/f"work/part{i:02d}.mp4"),None) for i in range(k)]
    with ProcessPoolExecutor(w) as ex: parts=list(ex.map(render,jobs))
    (P/"work/parts.txt").write_text("".join(f"file '{p}'\n" for p in parts)); A=P/"output/stems"
    run("ffmpeg","-v","error","-y","-f","concat","-safe",0,"-i",P/"work/parts.txt","-i",A/"mix.wav","-vf",f"ass={P/'work/subs.ass'}","-map","0:v","-map","1:a","-c:v","libx264","-preset","fast","-crf",21,"-maxrate","5M","-bufsize","10M","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",P/"output/documentary.mp4")
    run("ffmpeg","-v","error","-y","-i",P/"output/documentary.mp4",*sum((["-i",A/f"{x}.wav"] for x in("narration","music","sfx")),[]),"-map","0:v","-map","0:a","-map",1,"-map",2,"-map",3,"-c:v","copy","-c:a","aac","-b:a","192k","-shortest","-disposition:a","0","-disposition:a:0","default",*sum(([f"-metadata:s:a:{i}",f"title={x}"] for i,x in enumerate(["Mix","Narration","Music","SFX"])),[]),P/"output/documentary_multitrack.mp4")
    print("done:",P/"output/documentary.mp4")
if __name__=="__main__": main()
