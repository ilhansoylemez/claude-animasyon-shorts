# Tişörte yazı basar. python tisort.py "AD" "SOYAD"
import sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np
D="br/extensions/.user/user_default/mpfb/data/clothes/male_casualsuit06/male_casualsuit06_diffuse.png"
a=np.array(Image.open("onizle/clothes/male_casualsuit06/male_casualsuit06_diffuse.png").convert("RGB")).astype(float)
u=a[:860]; s=u.max(2)-u.min(2); g=u.mean(2)
k=(s>14)|(g<172)                       # logo ve koyu dikiş artıkları
from scipy.ndimage import binary_dilation
k=binary_dilation(k,iterations=5); g[k]=206
u[:]=np.clip(g/207,0,1.05)[...,None]*np.array([24,92,104])
im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); d=ImageDraw.Draw(im); f=ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf",70); f.set_variation_by_name("Bold")
for y,t in ((265,sys.argv[1]),(342,sys.argv[2])): d.text((366,y),t,font=f,fill=(240,240,236),anchor="mm")
im.save(D)
