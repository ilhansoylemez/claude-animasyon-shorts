"""Müziği ve efektleri kodla üretir, sesle karıştırır. Hazır ses dosyası yok. python muzik.py -> karisim.wav"""
import os, wave, subprocess
import numpy as np
B = os.path.dirname(os.path.abspath(__file__)); SR = 48000; SURE = 60.4; N = int(SR * SURE); rg = np.random.default_rng(7)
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
# ---- müzik: 116 vuruş/dk, re doryen
v = 60 / 116; akor = [[50, 57, 62, 65], [48, 55, 60, 64], [53, 57, 60, 65], [45, 52, 57, 60]]; ez = [74, 77, 76, 74, 72, 74, 69, 0, 72, 76, 74, 72, 69, 72, 67, 0, 77, 76, 77, 81, 79, 77, 76, 0, 76, 74, 72, 69, 72, 74, 74, 0]
i = 0
while i * v / 2 < SURE - 1:
    t = i * v / 2; k = akor[i // 8 % 4]; gece = 36 < t < 41.5 or 47 < t < 50.1; sessiz = 32.9 < t < 34.6 or 28.8 < t < 30 or 41 < t < 41.8 or 58.4 < t < 58.8
    if not sessiz:
        if i % 4 == 0: koy(muz, t, kalin(k[0] - 12 if not gece else k[0] - 12, .5), .34)
        if not gece:
            koy(muz, t, tel(k[1 + i % 3] + 12, .5), .16, -.35 if i % 2 else .3)
            if ez[i % 32] and (i // 32) % 2 == 0 and t > 3.8: koy(muz, t, flut(ez[i % 32], v * .47), .075, .15)
            if i % 4 == 2: koy(muz, t, zil(), .12, .3)
            if i % 8 == 0: koy(muz, t, davul(), .3)
        elif i % 2 == 0: koy(muz, t, tel([74, 81, 77, 86][i // 2 % 4], 1.4, .2), .09, [-.5, .5][i // 2 % 2])
    i += 1
for a, b in ((36, 41.2), (47, 50.2)): koy(muz, a, yastik([38, 45, 53, 57], b - a), .10)
koy(muz, 59.3, yastik([50, 57, 62, 66], 1.1), .16); [koy(muz, 58.8 + j * .11, tel(m, 1.2), .3) for j, m in enumerate((62, 66, 69, 74))]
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
from itertools import pairwise
for t in (3.8, 8.05, 9.95, 12.28, 15.78, 19.12, 21.45, 24.65, 30, 36.05, 38.95, 41.6, 47.05, 50.2, 53.45): koy(efk, t - .2, huu(), .22, rg.uniform(-.4, .4))
for t, g in ((2.62, .7), (12.0, .8), (22.25, .8), (29.65, .8), (33, 1), (33.4, 1), (33.8, 1), (34.15, 1.1), (39.6, .5), (40.1, .5), (41.05, 1.5), (41.25, .9)): koy(efk, t, gum(), .62 * g)
for t in (9.2, 11.35, 21.6, 28.95): koy(efk, t, gicir(), .24)
koy(efk, 32.9, dep(3), .9); koy(efk, 39, dep(2.6), .5); koy(efk, 47.05, dep(3.1), .55)
for j in range(22): koy(efk, 41.1 + rg.random() ** 2 * 1.0, suz(rg.normal(size=int(.09 * SR)), 300, 2600) * np.exp(-T(.09) * 40), .3, rg.uniform(-.7, .7))
for t in (4.6, 5.3, 6.1, 6.6, 7.2, 20.1, 20.5, 20.9): koy(efk, t, tik(1500 + rg.random() * 500), .35, rg.uniform(-.5, .5))
for j in range(9): koy(efk, 12.35 + j * .19, gum(.16), .16, -.6 + j * .15)
koy(efk, 18.2, cin(), .22); koy(efk, 23.25, pat(420), .4); koy(efk, 36.12, cin(81, .8), .14); koy(efk, 42.72, pat(260, .2), .5)
for j in range(9): koy(efk, 43.4 + j * .33, yay(), .16 if j < 8 else .1, (-1) ** j * .3)
for t in (59.1, 59.45, 59.8): koy(efk, t, dek(), .8, rg.uniform(-.5, .5))
koy(efk, 58.62, huu(.3, 900, 7000), .4)
# ---- karışım: konuşma varken müzik kısılır
with wave.open(B + "/ses.wav") as f: s = np.frombuffer(f.readframes(f.getnframes()), np.int16) / 32768
kon = np.zeros(N); kon[:min(N, len(s))] = s[:N]; w = int(.12 * SR); zarf = np.sqrt(np.convolve(kon ** 2, np.ones(w) / w, "same")); kis = 1 - .55 * np.clip(zarf / .06, 0, 1); q = int(.15 * SR); kis = np.convolve(kis, np.ones(q) / q, "same")
muz *= .8; efk = np.tanh(efk * .8); son = kon[:, None] * .82 + muz * kis[:, None] * .62 + efk * (.35 + .3 * kis[:, None]) * .62
son[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR))[:, None]; son /= max(1, np.abs(son).max() / .97)
with wave.open(B + "/ham.wav", "wb") as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((son * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", B + "/ham.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", B + "/karisim.wav"], check=True); os.remove(B + "/ham.wav")
r = lambda x: round(20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9), 1); print("konuşma", r(kon * .82), "müzik", r(muz * kis[:, None] * .62), "efekt", r(efk * .4), "dB")
