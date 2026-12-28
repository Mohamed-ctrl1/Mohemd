"""Draws the documents (re-creations of public texts) and the approximate maps into assets/."""
import json,math,pathlib,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
H=pathlib.Path(__file__).parent; A=H/"assets"; A.mkdir(exist_ok=True); r=np.random.default_rng(4)
FN="/usr/share/fonts/truetype/"; mono=lambda s:ImageFont.truetype(FN+"freefont/FreeMonoBold.ttf",s); serif=lambda s:ImageFont.truetype(FN+"freefont/FreeSerifBold.ttf",s)
ar=lambda s:ImageFont.truetype(FN+"noto/NotoNaskhArabic-Bold.ttf",s,layout_engine=ImageFont.Layout.RAQM)
def paper(w,h,base=(232,219,190)):
    n=sum(cv2.resize(r.normal(0,1,(max(2,h//k),max(2,w//k))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)*a for k,a in((1,2.5),(6,3),(60,5),(400,8)))
    yy,xx=np.mgrid[0:h,0:w]; e=np.minimum(np.minimum(xx,w-xx),np.minimum(yy,h-yy)); edge=np.exp(-e/70.)*38
    return Image.fromarray(np.clip(np.array(base)[None,None]+n[...,None]-edge[...,None]*np.array([.7,1,1.3]),0,255).astype(np.uint8))
def desk(p,name,ang,scale,cx=.4,cy=.5):
    W,HH=2880,1620; d=cv2.resize(r.normal(0,1,(HH,30)).astype(np.float32),(W,HH)); d=cv2.GaussianBlur(d,(0,0),2); b=np.clip(np.array([52,34,22])[None,None]+d[...,None]*9,0,255).astype(np.uint8)
    im=Image.fromarray(b); p=p.resize((int(p.width*scale),int(p.height*scale)),Image.LANCZOS).convert("RGBA").rotate(ang,expand=True,resample=Image.BICUBIC)
    x,y=int(W*cx-p.width/2),int(HH*cy-p.height/2); sh=Image.new("RGBA",im.size); sh.paste((0,0,0,190),(x+22,y+30),p.split()[3]); im=Image.alpha_composite(im.convert("RGBA"),sh.filter(ImageFilter.GaussianBlur(24))); im.paste(p,(x,y),p)
    a=np.asarray(im.convert("RGB")).astype(np.float32); yy,xx=np.mgrid[0:HH,0:W]; l=1.1-.75*(((xx/W-.5))**2+((yy/HH-.45))**2)*1.6
    Image.fromarray(np.clip(a*l[...,None],0,255).astype(np.uint8)).save(A/name,quality=93)
p=paper(1700,2150); d=ImageDraw.Draw(p); ink=(38,34,40)
d.text((1500,150),"Foreign Office,",font=mono(46),fill=ink,anchor="ra"); d.text((1500,215),"November 2nd, 1917.",font=mono(46),fill=ink,anchor="ra")
y=370
for s in """Dear Lord Rothschild,

     I have much pleasure in conveying to you, on
behalf of His Majesty's Government, the following
declaration of sympathy with Jewish Zionist
aspirations which has been submitted to, and
approved by, the Cabinet.

     "His Majesty's Government view with favour the
establishment in Palestine of a national home for the
Jewish people, and will use their best endeavours to
facilitate the achievement of this object, it being
clearly understood that nothing shall be done which
may prejudice the civil and religious rights of
existing non-Jewish communities in Palestine, or the
rights and political status enjoyed by Jews in any
other country."

     I should be grateful if you would bring this
declaration to the knowledge of the Zionist
Federation.""".split("\n"): d.text((150+r.integers(-1,2),y+r.integers(-1,2)),s,font=mono(44),fill=ink); y+=68
d.text((1150,y+60),"Arthur James Balfour",font=mono(44),fill=ink,anchor="ma")
desk(p,"doc_letter.jpg",-2.5,1.0,.33,.76); desk(p,"doc_letter2.jpg",3,.72,.29)
def cover(lines,name,ang):
    p=paper(1500,1950,(222,212,188)); d=ImageDraw.Draw(p); d.rectangle((90,90,1410,1860),outline=ink,width=4); d.rectangle((106,106,1394,1844),outline=ink,width=2); y=230
    for s,z,g in lines: d.text((750,y),s,font=serif(z),fill=ink,anchor="ma"); y+=z+g
    desk(p,name,ang,1.05,.32,.6)
cover([("LEAGUE OF NATIONS",92,80),("—————",50,60),("MANDATE",150,30),("FOR",60,30),("PALESTINE",150,90),("together with a Note by the",50,16),("Secretary-General relating to its",50,16),("application to the territory",50,16),("known as Trans-Jordan",50,120),("1922",90,20)],"doc_mandate.jpg",2)
cover([("UNITED NATIONS",96,20),("GENERAL ASSEMBLY",66,70),("—————",50,50),("RESOLUTION 181 (II)",104,60),("FUTURE GOVERNMENT",82,20),("OF PALESTINE",82,80),("Plan of Partition",64,16),("with Economic Union",64,110),("29 November 1947",74,20)],"doc_181.jpg",-2)
# ---- maps
G=json.load(open(H/"geo.json"))
def fit(poly):  # Jordan valley / Sea of Galilee line on the north-east side
    return [(min(x,35.64) if y>32.72 else x,y) for x,y in poly]
class Map:
    def __init__(s,lon,lat,k,cx=1000):
        s.p=(lon,lat,k,cx); s.im=paper(2880,1620,(120,146,150)).convert("RGBA"); 
    def xy(s,q): lon,lat,k,cx=s.p; return [(cx+(x-lon)*k*math.cos(math.radians(31.5)),810-(y-lat)*k) for x,y in q]
    def poly(s,polys,col,al=255,line=(60,46,34),w=4,clip=None):
        m=Image.new("L",s.im.size); dm=ImageDraw.Draw(m)
        for q in polys: dm.polygon(s.xy(q),fill=255)
        if clip is not None: m=Image.fromarray(np.minimum(np.asarray(m),np.asarray(clip)))
        t=paper(2880,1620,col).convert("RGBA"); t.putalpha(m.point(lambda v:v*al//255)); s.im.alpha_composite(t)
        if w:
            e=cv2.morphologyEx(np.asarray(m),cv2.MORPH_GRADIENT,np.ones((w,w),np.uint8)); t=Image.new("RGBA",s.im.size,line+(0,)); t.putalpha(Image.fromarray(e)); s.im.alpha_composite(t)
        return m
    def label(s,q,t,z,col=(30,24,20),anchor="mm",dot=0,dx=0,dy=0):
        d=ImageDraw.Draw(s.im); x,y=s.xy([q])[0]
        if dot: d.ellipse((x-dot,y-dot,x+dot,y+dot),fill=(150,30,24),outline=(255,245,225),width=3)
        d.text((x+dx,y+dy),t,font=ar(z),fill=col,anchor=anchor,direction="rtl",stroke_width=5,stroke_fill=(240,230,205))
    def save(s,n): s.im.convert("RGB").save(A/n,quality=93)
land=(214,200,168); base=["Egypt","Jordan","Saudi Arabia","Lebanon","Syria","Iraq"]
pal=[fit(G["Israel"][0])]+G["Palestine"]
def region(m,skip=()):
    m.poly([[(35.55,32.65),(35.55,33.3),(35.95,33.35),(35.95,32.65)]],land,w=0)
    for c in base:
        if c not in skip: m.poly(G[c],land)
def deadsea(m): m.poly([[(35.47,31.75),(35.56,31.74),(35.58,31.5),(35.55,31.3),(35.47,31.1),(35.40,31.1),(35.42,31.3),(35.40,31.5)],[(35.53,32.89),(35.63,32.87),(35.64,32.75),(35.58,32.71),(35.53,32.78)]],(120,146,150),w=2)
m=Map(36.4,31.55,300,1250); region(m,("Jordan",)); m.poly(G["Jordan"],(204,164,104)); m.poly(pal,(222,140,82)); deadsea(m)
riv=[(35.60,32.70),(35.56,32.5),(35.57,32.3),(35.53,32.1),(35.55,31.9),(35.54,31.76)]; ImageDraw.Draw(m.im).line(m.xy(riv),fill=(30,80,120),width=9)
m.label((34.95,31.35),"فلسطين",74); m.label((36.6,31.2),"شرق الأردن",84); m.label((36.0,32.25),"نهر الأردن",48,(20,60,100)); m.save("map_mandate.jpg")
jew,arab=(110,140,176),(214,158,74)
def part(m):
    c=m.poly(pal,jew)
    a=[[(34.95,32.905),(35.08,32.90),(35.13,32.80),(35.15,32.70),(35.30,32.62),(35.42,32.70),(35.42,32.80),(35.42,32.95),(35.50,33.02),(35.50,33.2),(34.9,33.2)],
       [(35.30,32.61),(35.40,32.50),(35.47,32.42),(35.70,32.39),(35.70,31.42),(35.40,31.42),(35.2,31.30),(35.08,31.28),(34.88,31.35),(34.76,31.52),(34.73,31.70),(34.87,31.80),(34.86,31.97),(34.95,32.05),(34.97,32.25),(34.99,32.40),(35.05,32.53),(35.2,32.57)],
       [(34.4,31.84),(34.67,31.82),(34.73,31.70),(34.62,31.55),(34.50,31.40),(34.52,31.27),(34.80,31.28),(34.80,31.20),(34.62,31.12),(34.56,30.95),(34.60,30.70),(34.55,30.42),(34.2,30.42),(34.0,31.3)],
       [(34.70,32.07),(34.765,32.07),(34.765,32.03),(34.70,32.03)]]
    m.poly(a,arab,clip=c); t=np.linspace(0,6.28,40); m.poly([[(35.215+.085*math.cos(x),31.755+.075*math.sin(x)) for x in t]],(245,240,228),w=4); deadsea(m)
m=Map(35.05,31.32,395,1000); region(m); part(m)
m.label((35.215,31.755),"القدس وبيت لحم: إشراف دولي",46,anchor="lm",dx=330,dy=0,dot=0); d=ImageDraw.Draw(m.im); x,y=m.xy([(35.30,31.755)])[0]; d.line((x,y,x+285,y),fill=(150,30,24),width=5)
for i,(c,t) in enumerate(((arab,"الدولة العربية"),(jew,"الدولة اليهودية"),((245,240,228),"إشراف دولي"))):
    y=1150+i*100; d.rectangle((210,y,270,y+60),fill=c,outline=(50,40,30),width=4); d.text((300,y+30),t,font=ar(56),fill=(30,24,20),anchor="lm",direction="rtl",stroke_width=5,stroke_fill=(240,230,205))
m.save("map_partition.jpg")
m=Map(35.25,31.80,1500,1300); region(m); part(m); m.label((35.23,31.778),"القدس",86,dot=15,dx=130); m.label((35.20,31.704),"بيت لحم",76,dot=15,dx=145); m.save("map_jerusalem.jpg"); print("graphics ok")
