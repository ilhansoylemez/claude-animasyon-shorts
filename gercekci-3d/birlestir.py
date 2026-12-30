# kareleri, geçişleri, altyazıyı ve sayıları birleştirir -> cikti.mp4
import json, subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F=30; N=972; W,H=1080,1920; k=json.load(open("ses/zaman.json",encoding="utf8"))
metin=open("ses/metin.txt",encoding="utf8").read().split()
assert len(metin)==len(k),(len(metin),len(k))
gr=[]; g=[]
for w,m in zip(k,metin):
    g.append((m,w["a"],w["b"])); L=sum(len(x[0]) for x in g)
    if m[-1] in ".?!,:" or len(g)>=4 or L>=19: gr.append(g); g=[]
if g: gr.append(g)
def f(b,ad="Bold"): x=ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf",b); x.set_variation_by_name(ad); return x
FA,FB,FC=f(74),f(150),f(50); OZ={"yüz":1,"bin":1,"kilometre":1,"on":1,"dokuz":1,"iki":1,"buçuk":1,"tur.":1,"bin.":1}
ara=lambda t,a,b: (lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a))))
def yaz(im,xy,s,fn,renk,al=1,cap="mm"):
    k_=Image.new("RGBA",im.size,(0,0,0,0)); d=ImageDraw.Draw(k_); d.text((xy[0],xy[1]+5),s,font=fn,fill=(0,0,0,int(150*al)),anchor=cap,stroke_width=8,stroke_fill=(0,0,0,int(110*al))); b=(0,max(0,int(xy[1]-140)),W,int(xy[1]+140)); im.paste(k_.crop(b).filter(ImageFilter.GaussianBlur(7)),b[:2],k_.crop(b).filter(ImageFilter.GaussianBlur(7)))
    k_=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(k_).text(xy,s,font=fn,fill=(*renk,int(255*al)),anchor=cap,stroke_width=3,stroke_fill=(10,14,20,int(255*al))); im.paste(k_.crop(b),b[:2],k_.crop(b))
def ac(ad,i): return Image.open(f"kare1080/{ad}_{i:04d}.jpg").convert("RGB")
def kare(i):
    t=i/F
    ad="stad" if t<4.84-.01 else "saha" if i<266 else "beden" if i<465 else "sehir" if i<621 else "dunya" if i<900 else "son"
    if i<145: ad="stad"
    elif i<266: ad="saha"
    if ad=="beden" and i<300:
        x=ara(t,9.2,9.85); im=ac("giysi",i) if x<=0 else Image.blend(ac("giysi",i),ac("beden",i),x)
    elif ad=="son":
        x=ara(t,30.3,30.9); im=ac("son",i) if x<=0 else Image.blend(ac("son",i),ac("sonic",i),x*.8)
    else: im=ac(ad,i)
    if ad=="sehir" and i>=615: im=Image.blend(im,Image.new("RGB",im.size,(225,240,255)),ara(t,20.5,20.7)*.9)
    if ad=="dunya" and i<628: im=Image.blend(im,Image.new("RGB",im.size,(225,240,255)),(1-ara(t,20.7,20.93))*.9)
    if 21.2<=t<25.2:
        a=ara(t,21.2,21.5)*(1-ara(t,24.95,25.2)); x=ara(t,21.2,24.3); yaz(im,(W/2,300),f"{int(round(x*100000,-2)):,}".replace(",",".")+" km",FB,(255,255,255),a)
        if t>22.7: yaz(im,(W/2,420),"2,5 tur",FC,(255,205,90),ara(t,24.0,24.3)*(1-ara(t,24.95,25.2)))
    if 26.1<=t<30: yaz(im,(W/2,300),f"{int(round(ara(t,26.1,27.4)*19000,-2)):,}".replace(",",".")+" km",FB,(255,92,84),ara(t,26.1,26.4)); (t>28.4 and yaz(im,(W/2,420),"yeni hesapla en fazla",FC,(255,255,255),ara(t,28.4,28.7)))
    if i<0: pass
    for q,g in enumerate(gr):
        son=gr[q+1][0][1] if q+1<len(gr) else g[-1][2]+.35
        if g[0][1]-.04<=t<min(son-.04,g[-1][2]+.5):
            s=[x[0].strip(",:.") if x[0][-1] in ",:." else x[0] for x in g]; bos=FA.getlength(" "); L=[FA.getlength(x) for x in s]; x=W/2-(sum(L)+bos*(len(s)-1))/2
            for w,l,(m,a,b) in zip(s,L,g): yaz(im,(x,1440),w,FA,(255,214,80) if a-.03<=t<b+.06 else (255,255,255),1,"lm"); x+=l+bos
    return im
if __name__=="__main__":
    if len(sys.argv)>1:
        for i in map(int,sys.argv[1].split(",")): kare(i).save(f"onizle/b_{i:04d}.jpg")
        sys.exit()
    p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(F),"-i","-","-i","ses/karisim.wav","-c:v","libx264","-preset","medium","-crf","16","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","256k","-t",str(N/F),"-movflags","+faststart","cikti.mp4"],stdin=subprocess.PIPE)
    with ThreadPoolExecutor(6) as h:
        for a in range(0,N,48):
            for im in h.map(kare,range(a,min(N,a+48))): p.stdin.write(im.tobytes())
    p.stdin.close(); print("cikis",p.wait())
