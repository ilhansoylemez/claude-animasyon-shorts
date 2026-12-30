import json, os, urllib.request as u
from concurrent.futures import ThreadPoolExecutor
K = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "indir", "doku"); os.makedirs(K, exist_ok=True)
def al(a):
    return u.urlopen(u.Request(a, headers={"User-Agent": "Mozilla/5.0"}), timeout=100)
def js(t): return json.load(al("https://api.polyhaven.com/files/" + t))
is_ = []
d = js("stadium_01")["hdri"]; is_.append((d["8k"]["hdr"]["url"], "stadyum.hdr"))
d = js("kloofendal_48d_partly_cloudy_puresky")["hdri"]; is_.append((d["4k"]["hdr"]["url"], "gok.hdr"))
for t in ("leafy_grass", "asphalt_02", "aerial_grass_rock"):
    d = js(t); print(t, list(d))
    for k in ("Diffuse", "nor_gl"):
        if k in d: is_.append((d[k]["2k"]["jpg"]["url"], f"{t}_{k}.jpg"))
def indir(x):
    y = os.path.join(K, x[1])
    if not os.path.exists(y):
        b = al(x[0]).read(); open(y, "wb").write(b)
    return x[1], os.path.getsize(y)
with ThreadPoolExecutor(6) as h:
    for r in h.map(indir, is_): print(r)
