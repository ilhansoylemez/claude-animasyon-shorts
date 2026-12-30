# saha, bulut ve cephe dokuları (hepsi kodla)
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image, ImageDraw, ImageFilter
rs=np.random.default_rng(3); K="indir/doku/"
S=20; W,H=170,120                       # metre başına 20 piksel
im=Image.new("RGB",(W*S,H*S),(58,96,40)); d=ImageDraw.Draw(im); cx,cy=W/2,H/2
R=lambda a,b,c,e:[int((cx+a)*S),int((cy+b)*S),int((cx+c)*S),int((cy+e)*S)]
d.rounded_rectangle(R(-70,-46,70,46),radius=40*S,fill=(150,62,44))
for i in range(1,6): d.rounded_rectangle(R(-70+i*1.5,-46+i*1.5,70-i*1.5,46-i*1.5),radius=int((40-i*1.5)*S),outline=(225,215,205),width=2)
d.rounded_rectangle(R(-60,-37,60,37),radius=28*S,fill=(62,112,42))
for i in range(12): d.rectangle(R(-52.5+i*8.75,-34,-52.5+(i+1)*8.75,34),fill=(66,122,42) if i%2 else (50,102,34))
b=(238,240,236); w=3
d.rectangle(R(-52.5,-34,52.5,34),outline=b,width=w); d.line([int(cx*S),int((cy-34)*S),int(cx*S),int((cy+34)*S)],fill=b,width=w); d.ellipse(R(-9.15,-9.15,9.15,9.15),outline=b,width=w)
for s in(-1,1):
    for x,y in((16.5,20.16),(5.5,9.16)): d.rectangle(R(*(sorted((s*52.5,s*(52.5-x)))[0:1]+[-y]+sorted((s*52.5,s*(52.5-x)))[1:]+[y])),outline=b,width=w)
a=np.array(im).astype(float); n=rs.normal(0,1,a.shape[:2]); n=gaussian_filter(n,1)*2.2; m=np.array(Image.fromarray(rs.normal(0,1,(60,85)).astype(np.float32)).resize((W*S,H*S),3))
Image.fromarray(np.clip(a*(1+.09*n+.05*m)[...,None],0,255).astype(np.uint8)).save(K+"saha.jpg",quality=93)
def fbm(N,t):
    r=np.random.default_rng(t); o=np.zeros((N,N))
    for k in range(2,8): o+=np.array(Image.fromarray(r.normal(0,1,(2**k,2**k)).astype(np.float32)).resize((N,N),3))/1.75**k*3
    return o
y,x=np.mgrid[-1:1:512j,-1:1:512j]
for i in range(4):
    f=fbm(512,40+i); al=np.clip((1-np.hypot(x*1.05,y*1.7)*1.35)*1.9+f*.55-.25,0,1)*np.clip((1-np.maximum(abs(x),abs(y)))*6,0,1); al=al**1.2
    isik=np.clip(.86-y*.22+f*.07,.55,1); Image.fromarray((np.dstack([isik*.985,isik*.99,isik,al])*255).astype(np.uint8),"RGBA").save(K+f"bulut{i}.png")
for i,(c,p) in enumerate((((176,160,138),(62,78,92)),((120,128,138),(38,56,74)),((198,190,178),(70,84,96)),((142,96,78),(58,66,76)))):
    N=512; a=np.ones((N,N,3))*c; q=64; r=np.random.default_rng(i)
    for u in range(N//q):
        for v in range(N//q): k=r.uniform(.6,1.35); a[u*q+14:u*q+52,v*q+10:v*q+54]=np.array(p)*k; a[u*q+52:u*q+56,v*q+8:v*q+56]=np.array(c)*1.15
    a*=1+r.normal(0,.025,(N,N,1)); Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(K+f"cephe{i}.jpg",quality=92)
