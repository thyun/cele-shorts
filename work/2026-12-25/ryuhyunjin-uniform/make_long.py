"""long.mp4 = hook (1.68 s) padded to 2 s + src.mp4 with the fan's face blurred (src time + 2).
The fan is a private person. faces.txt: macOS Vision face boxes per frame (cx, cy, w, h as fractions)."""
import re,subprocess
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
H=Path(__file__).parent; F=30; W,Ht=1920,1080
det={}
for l in open(H/"faces.txt"):
    t=float(l.split()[0]); det.setdefault(round(t*F),[tuple(map(float,m.split(","))) for m in re.findall(r"\(([^)]+)\)",l)])
# range, which detected face is the fan, hand-placed positions where detection fails
R=[(41.8,43.8,None,{41.8:(.385,.38,.05,.09),43.8:(.383,.36,.05,.09)}),
(32.3,34,lambda b:b[0]<.45,{}),
(51.7,55.1,lambda b:b[0]<.5 and b[2]>.035,{54.8:(.475,.385,.09,.16),55.1:(.45,.40,.09,.16)}),
(58.8,62,lambda b:b[2]>.05 and b[1]>.38,{58.8:(.44,.42,.08,.14)}),
(65.3,66.9,None,{65.4:(.64,.485,.05,.09),65.5:(.645,.49,.05,.09),65.8:(.612,.435,.05,.09),66.1:(.57,.395,.05,.09),66.4:(.527,.365,.05,.09),66.8:(.49,.33,.05,.09)}),
(67.8,69.95,lambda b:b[2]>.06,{67.8:(.565,.50,.08,.14),68.3:(.555,.54,.08,.14)}),
(78.5,84.9,lambda b:b[2]>.1,{}),
(84.9,90.95,lambda b:b[0]<.35,{}),
(90.97,93.63,lambda b:.35<b[0]<.6 and b[2]>.08,{})]
box={}
for a,b,ok,man in R:
    ks={round(t*F):v for t,v in man.items()}
    if ok:
        for i in range(round(a*F),round(b*F)+1):
            c=[x for x in det.get(i,[]) if ok(x)]
            if c: ks[i]=max(c,key=lambda x:x[2])
    i=np.arange(round(a*F),round(b*F)+1); k=sorted(ks)
    v=np.stack([np.interp(i,k,[ks[x][d] for x in k]) for d in range(4)],1)
    p=np.pad(v,((2,2),(0,0)),"edge"); v=sum(p[j:j+len(v)] for j in range(5))/5
    for n,x in zip(i,v): box[int(n)]=x
size=W*Ht*3
def blur(raw,b):
    im=Image.frombuffer("RGB",(W,Ht),raw); x,y=b[0]*W,b[1]*Ht; rx,ry=b[2]*W*.72,b[3]*Ht*.78
    q=[int(max(0,x-rx-20)),int(max(0,y-ry-20)),int(min(W,x+rx+20)),int(min(Ht,y+ry+20))]
    c=im.crop(q); m=Image.new("L",c.size); ImageDraw.Draw(m).ellipse((x-rx-q[0],y-ry-q[1],x+rx-q[0],y+ry-q[1]),fill=255)
    im=im.copy(); im.paste(c.filter(ImageFilter.GaussianBlur(float(max(10,rx*.32)))),q[:2],m.filter(ImageFilter.GaussianBlur(6))); return im.tobytes()
s=str(H/"src.mp4")
dec=subprocess.Popen(["ffmpeg","-v","error","-i",s,"-an","-vf","fps=30,tpad=stop_mode=clone:stop_duration=1","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
def enc(out): return subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","15","-pix_fmt","yuv420p",str(out)],stdin=subprocess.PIPE)
body=enc(H/"body.mp4"); hook=enc(H/"hook.mp4"); h0=round(41.95*F)
for n in range(95*F):
    raw=dec.stdout.read(size)
    if len(raw)<size: break
    if n in box: raw=blur(raw,box[n])
    body.stdin.write(raw)
    if h0<=n<h0+60: hook.stdin.write(raw)
dec.kill()
for e in(body,hook): e.stdin.close(); e.wait()
(H/"list.txt").write_text("file hook.mp4\nfile body.mp4\n")
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-i",str(H/"list.txt"),"-i",s,"-filter_complex","[1:a]asplit[a][b];[a]atrim=29.72:31.4,asetpts=PTS-STARTPTS,volume=6dB,apad,atrim=duration=2[h];[b]atrim=duration=95,asetpts=PTS-STARTPTS[c];[h][c]concat=n=2:v=0:a=1[o]","-map","0:v","-map","[o]","-c:v","copy","-c:a","aac","-b:a","192k",str(H/"long.mp4")],check=True)
