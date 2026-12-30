"""Müziği ve efektleri kodla üretir, sesle karıştırır. Hazır ses dosyası yok. python muzik.py -> karisim.wav"""
import os, wave, subprocess
import numpy as np
B = os.path.dirname(os.path.abspath(__file__)); SR = 48000; SURE = 32.4; N = int(SR * SURE); rg = np.random.default_rng(7)
muz, efk = np.zeros((N, 2)), np.zeros((N, 2))
def koy(h, t, x, g=1., pan=0.):
    i = int(t * SR); x = x[:max(0, N - i)]
    if i >= 0 and len(x): h[i:i + len(x), 0] += x * g * np.sqrt((1 - pan) / 2); h[i:i + len(x), 1] += x * g * np.sqrt((1 + pan) / 2)
T = lambda s: np.arange(int(s * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def suz(x, alt=0, ust=24000):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(F * (1 / (1 + (alt / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / ust) ** 4)), len(x))
def tel(m, s=.9, sert=.5):  # Karplus-Strong: çekilen tel
    p = int(SR / hz(m)); b = suz(rg.uniform(-1, 1, p), 0, 2500 + 6000 * sert); n = int(s * SR); y = np.zeros(n + p); y[:p] = b
    for i in range(p, n, p): y[i:i + p] = .5 * (y[i - p:i] + np.roll(y[i - p:i], 1)) * .985
    return y[:n] * np.exp(-T(s) * 3 / s) * 1.4
def kalin(m, s=.4): t = T(s); f = hz(m); return (np.sin(6.283 * f * t) + .4 * np.sin(12.566 * f * t) + .15 * np.sin(18.85 * f * t)) * np.exp(-t * 5) * np.minimum(1, t * 200)
def flut(m, s): t = T(s); f = hz(m); v = .006 * np.sin(6.283 * 5.2 * t) * np.minimum(1, t * 3); return (np.sin(6.283 * f * t + v * f / 5) + .22 * np.sin(12.566 * f * t) + .02 * rg.normal(size=len(t))) * np.minimum(1, t * 28) * np.minimum(1, (s - t) * 18)
def davul(f=70, s=.35): t = T(s); return np.sin(6.283 * (f * t + 28 * (1 - np.exp(-t * 28)) / 28 * 2)) * np.exp(-t * 11)
def zil(s=.07): return suz(rg.normal(size=int(s * SR)), 6000) * np.exp(-T(s) * 60)
def yastik(ms, s): t = T(s); return sum(np.sin(6.283 * hz(m) * t * (1 + d)) for m in ms for d in (-.002, .0023)) / len(ms) * np.minimum(1, t * 1.5) * np.minimum(1, (s - t) * 1.5)
# ---- müzik: sakin başlayan, Dünya'da açılan sinema havası
v = 60 / 100; akor = [[45, 52, 57, 60, 64], [41, 48, 57, 60, 65], [48, 55, 60, 64, 67], [43, 50, 55, 59, 62]]; ol = 4 * v; i = 0
while i * ol < SURE:
    t = i * ol; k = akor[i % 4]; buyuk = 15.4 < t; koy(muz, t, yastik(k[1:], min(ol + .5, SURE - t)), .16 if not buyuk else .2); koy(muz, t, yastik([k[0] - 12, k[0]], min(ol + .3, SURE - t)), .15)
    for j in range(8):
        q = t + j * v / 2
        if q > SURE - 1.2: break
        koy(muz, q, tel(k[1 + (j * 2) % 4] + 12, .8, .25), .1 if not buyuk else .13, [-.4, .4][j % 2])
        if j % 2 == 0 and q > 4.8: koy(muz, q, kalin(k[0] - 12, .4), .24)
        if buyuk and j % 4 == 0 and q < 30: koy(muz, q, davul(55, .5), .34)
    i += 1
# ---- efektler
def huu(s=.45, a=500, b=3500): t = T(s); x = rg.normal(size=len(t)); return (suz(x, a, b)) * np.sin(np.pi * t / s) ** 2
def gum(s=.7): t = T(s); return davul(48, s) * 1.2 + suz(rg.normal(size=len(t)), 40, 500) * np.exp(-t * 9)
def gicir(s=.8): t = T(s); f = 95 + 60 * np.sin(6.283 * 1.1 * t) + 20 * rg.normal(size=len(t)).cumsum() / 400; return suz(np.sign(np.sin(6.283 * np.cumsum(f) / SR)) * (.4 + .6 * (rg.random(len(t)) > .4)), 300, 2600) * np.sin(np.pi * t / s) * .5
def pat(f=520, s=.16): t = T(s); return np.sin(6.283 * f * t * (1 + 2.2 * t)) * np.exp(-t * 22)
def cin(m=88, s=1.2): t = T(s); return sum(np.sin(6.283 * hz(m) * r * t) * np.exp(-t * d) * g for r, d, g in ((1, 4, 1), (2.76, 7, .5), (5.4, 11, .25)))
def dep(s): t = T(s); return suz(rg.normal(size=len(t)), 20, 130) * (1 + .6 * np.sin(6.283 * 7 * t)) * np.minimum(1, t * 6) * np.minimum(1, (s - t) * 1.2)
def yay(s=.35): t = T(s); return np.sin(6.283 * (190 * t + 6 * np.sin(6.283 * 9 * t))) * np.exp(-t * 8)
def dek(): x = np.zeros(int(.16 * SR)); n = suz(rg.normal(size=int(.03 * SR)), 1800) * np.exp(-T(.03) * 130); x[:len(n)] += n; k = int(.085 * SR); x[k:k + len(n)] += n * .8; return x
def tik(f=1700): t = T(.05); return (np.sin(6.283 * f * t) + .5 * rg.normal(size=len(t))) * np.exp(-t * 120)
for t in (4.84, 8.86, 15.5, 20.7, 30.0): koy(efk, t - .3, huu(.7, 250, 2600), .38, rg.uniform(-.3, .3))
koy(efk, 1.1, huu(1.0, 700, 5000), .22, .4); koy(efk, 2.25, gum(.5), .4); koy(efk, 2.3, huu(2.3, 300, 1800), .2)
koy(efk, 6.95, gum(), .55); koy(efk, 7.0, huu(1.7, 200, 1600), .28); koy(efk, 9.3, cin(81, 1.4), .12); koy(efk, 11.9, huu(1.4, 500, 4200), .2)
for j in range(4):
    for t0 in (9.6, 14.2): koy(efk, t0 + j * .82, davul(52, .3), .5); koy(efk, t0 + j * .82 + .22, davul(46, .26), .34)
koy(efk, 15.5, suz(rg.normal(size=int(5.2 * SR)), 150, 900) * np.minimum(1, T(5.2) * 1.2) * np.minimum(1, (5.2 - T(5.2)) * 2), .16)
koy(efk, 20.75, gum(1.4), .7)
for j, t in enumerate((22.6, 23.8, 24.6)): koy(efk, t, cin(76 + j * 3, 1.1), .12)
koy(efk, 25.1, huu(1.1, 300, 3000), .3); koy(efk, 26.95, gum(), .5); koy(efk, 28.6, cin(84, 1.6), .16); koy(efk, 30.35, cin(76, 1.6), .14); koy(efk, 30.4, davul(52, .3), .6); koy(efk, 30.62, davul(46, .26), .4); koy(efk, 31.2, davul(52, .3), .6); koy(efk, 31.42, davul(46, .26), .4)
# ---- karışım: konuşma varken müzik kısılır
with wave.open(B + "/ses.wav") as f: s = np.frombuffer(f.readframes(f.getnframes()), np.int16) / 32768
kon = np.zeros(N); kon[:min(N, len(s))] = s[:N]; w = int(.12 * SR); zarf = np.sqrt(np.convolve(kon ** 2, np.ones(w) / w, "same")); kis = 1 - .55 * np.clip(zarf / .06, 0, 1); q = int(.15 * SR); kis = np.convolve(kis, np.ones(q) / q, "same")
muz *= .8; efk = np.tanh(efk * .8); son = kon[:, None] * .82 + muz * kis[:, None] * .62 + efk * (.35 + .3 * kis[:, None]) * .62
son[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR))[:, None]; son /= max(1, np.abs(son).max() / .97)
with wave.open(B + "/ham.wav", "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((son * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", B + "/ham.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", B + "/karisim.wav"], check=True); os.remove(B + "/ham.wav")
r = lambda x: round(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9), 1); print("konuşma", r(kon * .82), "müzik", r(muz * kis[:, None] * .62), "efekt", r(efk * .4), "dB")
