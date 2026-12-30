"""Dikey videoları kare kare ölçer: kesme, kamera hareketi, ışık, renk.
Kullanım: python olc.py KLASOR CIKTI.json [--sayfa SAYFA_KLASORU]"""
import sys, json, glob, os, subprocess
import numpy as np
from concurrent.futures import ProcessPoolExecutor
W, H = 180, 320

def kareler(yol):
    ham = subprocess.run(["ffmpeg", "-v", "error", "-i", yol, "-vf", f"fps=30,scale={W}:{H}",
                          "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(ham, np.uint8).reshape(-1, H, W, 3)

def kayma(a, b, pencere):
    """Faz korelasyonu, alt piksel: iki kare arasında görüntü kaç piksel kaydı."""
    F = np.fft.rfft2(a * pencere) * np.conj(np.fft.rfft2(b * pencere))
    r = np.fft.irfft2(F / (np.abs(F) + 1e-6), s=a.shape)
    y, x = np.unravel_index(r.argmax(), r.shape)
    def alt(sol, orta, sag):
        p = sol - 2 * orta + sag
        return 0 if abs(p) < 1e-9 else np.clip(0.5 * (sol - sag) / p, -.5, .5)
    dy = y + alt(r[y - 1, x], r[y, x], r[(y + 1) % r.shape[0], x])
    dx = x + alt(r[y, x - 1], r[y, x], r[y, (x + 1) % r.shape[1]])
    if dy > a.shape[0] / 2: dy -= a.shape[0]
    if dx > a.shape[1] / 2: dx -= a.shape[1]
    return float(np.hypot(dx, dy))

def olc(yol):
    k = kareler(yol)
    g = (k @ np.array([.2126, .7152, .0722], np.float32)).astype(np.float32) / 255
    pencere = np.outer(np.hanning(H), np.hanning(W)).astype(np.float32)
    fark = np.abs(np.diff(g, axis=0)).mean((1, 2))
    # sert kesme: hem büyük hem de komşularına göre ani sıçrama
    kesme = [i + 1 for i in range(1, len(fark) - 1)
             if fark[i] > .11 and fark[i] > 3 * max(fark[i - 1], fark[i + 1])]
    har = np.array([kayma(g[i], g[i + 1], pencere) for i in range(len(g) - 1)])
    # 10 karelik aralık: tek karede görünmeyen çok yavaş hareketi yakalar
    yav = np.array([np.abs(g[i + 10] - g[i]).mean() for i in range(0, len(g) - 10, 5)])
    ornek = k[::5].reshape(-1, 3).astype(np.float32) / 255
    mx, mn = ornek.max(1), ornek.min(1)
    return dict(ad=os.path.splitext(os.path.basename(yol))[0], kare=len(k), sure=round(len(k) / 30, 2),
                kesme=len(kesme), kesme_sn=[round(c / 30, 2) for c in kesme],
                tek_karede_sabit=round(float((har < .25).mean()), 3),
                on_karede_sabit=round(float((yav < .006).mean()), 3),
                parlaklik=round(float(g.mean()), 3), kontrast=round(float(g.std(axis=(1, 2)).mean()), 3),
                en_koyu_p2=round(float(np.percentile(g[::5], 2)), 3),
                doygunluk=round(float(((mx - mn) / (mx + 1e-6)).mean()), 3))

def sayfa(is_):
    yol, cikti = is_
    ad = os.path.splitext(os.path.basename(yol))[0]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", yol, "-vf", "fps=30,scale=108:-2,tile=10x6",
                    "-q:v", "4", os.path.join(cikti, ad + "_%03d.jpg")], check=True)

if __name__ == "__main__":
    dosyalar = sorted(glob.glob(os.path.join(sys.argv[1], "*.mp4")))
    with ProcessPoolExecutor(6) as h:
        s = list(h.map(olc, dosyalar))
        if "--sayfa" in sys.argv:
            c = sys.argv[sys.argv.index("--sayfa") + 1]; os.makedirs(c, exist_ok=True)
            list(h.map(sayfa, [(d, c) for d in dosyalar]))
            print("sayfa:", len(glob.glob(os.path.join(c, "*.jpg"))))
    med = lambda a: round(float(np.median([x[a] for x in s])), 3)
    ozet = {a: med(a) for a in ("sure", "kesme", "tek_karede_sabit", "on_karede_sabit", "parlaklik", "kontrast", "en_koyu_p2", "doygunluk")}
    ozet.update(video=len(s), toplam_kare=sum(x["kare"] for x in s), toplam_dk=round(sum(x["sure"] for x in s) / 60, 1),
                en_fazla_bir_kesme=sum(x["kesme"] <= 1 for x in s))
    json.dump(dict(ozet=ozet, videolar=s), open(sys.argv[2], "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print(json.dumps(ozet, ensure_ascii=False, indent=1))
