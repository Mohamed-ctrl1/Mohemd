#!/usr/bin/env python3
"""get_assets.py projects/NAME   Download the archive films/photos in sources.json and cut them into assets/."""
import json,pathlib,subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
P=pathlib.Path(sys.argv[1]); S=json.load(open(P/"sources.json")); A=P/"assets"; F=P/"work/films"; A.mkdir(exist_ok=True); F.mkdir(parents=True,exist_ok=True)
def fetch(u):
    o=F/u.rsplit("/",1)[1]
    if not o.exists():
        subprocess.run(["curl","-sSf","-A","documentary-pipeline/1.0","--retry","2","-m","600","-o",f"{o}.part",u.replace(" ","%20")],check=True); os.rename(f"{o}.part",o)
    return o
with ThreadPoolExecutor(3) as ex: list(ex.map(fetch,{x["url"] for g in ("clips","photos") for x in S[g].values()}))
def clip(kv):
    k,c=kv; y,h=c["crop"]; w=min(1,h*4/3)
    o=A/f"{k}.mp4"
    if o.exists(): return
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(c["start"]),"-t",str(c["seconds"]),"-i",str(fetch(c["url"])),"-an","-vf",f"yadif=deint=interlaced,crop=iw*{w}:ih*{h}:(iw-ow)/2:ih*{y},fps=25,hqdn3d=3:2:5:4,unsharp=5:5:0.7,scale=1920:1080:flags=lanczos,setsar=1","-c:v","libx264","-preset","veryfast","-crf","17","-g","25","-pix_fmt","yuv420p",str(o)+".part.mp4"],check=True); os.rename(str(o)+".part.mp4",o)
def photo(kv):
    import cv2; k,c=kv; im=cv2.imread(str(fetch(c["url"]))); H,W=im.shape[:2]; x,y,w,h=c["box"]; im=im[int(y*H):int((y+h)*H),int(x*W):int((x+w)*W)]
    s=min(1,2800/max(im.shape[:2])); cv2.imwrite(str(A/f"{k}.jpg"),cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA),[1,93])
with ThreadPoolExecutor(3) as ex: list(ex.map(clip,S["clips"].items()))
list(map(photo,S["photos"].items())); print("assets:",len(list(A.iterdir())))
