"""Yedi başlıklı karşılaştırmanın kare ölçüleri: çizgi, renk, siyah, doku, bulanıklık, gölge.
Kesme ve kamera için olc.py kullanılır.
Kullanım: python fark.py ORNEK_KLASORU BIZIM.mp4 CIKTI.json"""
import sys,glob,subprocess,json,os
import numpy as np
from concurrent.futures import ProcessPoolExecutor
W,H=360,640
def oku(y,vf):
    r=subprocess.run(["ffmpeg","-v","error","-i",y,"-vf",vf+f"scale={W}:{H}","-pix_fmt","rgb24","-f","rawvideo","-"],capture_output=True,check=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,H,W,3).astype(np.float32)/255
def kay(f,a,n,ax):
    return f([np.roll(a,s,ax) for s in range(-n,n+1)],axis=0)
def bir(y):
    k=oku(y,"" if y.endswith("jpg") else "fps=1,")
    o=[]
    for f in k:
        f=f[:int(H*.70)]            # altyazı bölgesi dışarıda
        g=f@np.array([.2126,.7152,.0722],np.float32)
        kap=kay(np.min,kay(np.min,kay(np.max,kay(np.max,g,3,0),3,1),3,0),3,1)
        ink=((kap-g)>.15)&(g<.22)   # ince koyu çizgi
        gy,gx=np.gradient(g); e=np.hypot(gx,gy); ken=e>.08
        yak=kay(np.max,kay(np.max,ink.astype(np.uint8),2,0),2,1)>0
        lap=np.abs(4*g-np.roll(g,1,0)-np.roll(g,-1,0)-np.roll(g,1,1)-np.roll(g,-1,1))
        ic=~(kay(np.max,kay(np.max,ken.astype(np.uint8),2,0),2,1)>0)
        mx,mn=f.max(2),f.min(2)
        koyu=g<np.percentile(g,20); ac=g>np.percentile(g,80)
        # bulanık kare payı: 40x40 blokta hiç keskin kenar yok
        b=e[:440,:360].reshape(11,40,9,40).max((1,3))
        o.append([yak[ken].mean() if ken.any() else 0,ink.mean(),(mx-mn).mean(),((mx-mn)/(mx+1e-6)).mean(),np.percentile(g,1),g.mean(),g.std(),lap[ic].mean()*100 if ic.any() else 0,(b<.08).mean(),(f[koyu][:,2]-f[koyu][:,0]).mean(),(f[ac][:,0]-f[ac][:,2]).mean()])
    return os.path.basename(y),np.median(o,0).tolist()
ad="cizgili_kenar cizgi_alan renk_gucu doygunluk en_koyu parlaklik kontrast doku bulanik_blok golge_mavi aydinlik_sicak".split()
if __name__ == "__main__":
    v = sorted(glob.glob(os.path.join(sys.argv[1], "*.mp4")))
    with ProcessPoolExecutor(6) as h: s = list(h.map(bir, v + [sys.argv[2]]))
    A = np.array([x[1] for x in s])
    o = {a: dict(ornek=round(float(np.median(A[:-1, i])), 3), bizim=round(float(A[-1, i]), 3)) for i, a in enumerate(ad)}
    json.dump(o, open(sys.argv[3], "w", encoding="utf8"), ensure_ascii=False, indent=1); print(json.dumps(o, indent=1))
