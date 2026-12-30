"""Cümle arası boşlukları kısaltır; ses.wav ve zaman.json üretir. python bosluk.py [en_uzun_bosluk_sn]"""
import json, os, subprocess, sys, wave
import numpy as np
B = os.path.dirname(os.path.abspath(__file__)); SR = 48000; EN = float(sys.argv[1]) if len(sys.argv) > 1 else .30
ham = subprocess.run(["ffmpeg", "-v", "error", "-i", B + "/ses.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
x = np.frombuffer(ham, np.float32); k = json.load(open(B + "/kelimeler.json", encoding="utf8"))
n = SR // 100; e = np.array([np.sqrt((x[i:i + n] ** 2).mean()) for i in range(0, len(x) - n, n)])
sessiz = e < .006; tut = np.ones(len(e), bool); i = 0
while i < len(e):
    if sessiz[i]:
        j = i
        while j < len(e) and sessiz[j]: j += 1
        fazla = (j - i) - int(EN * 100)
        if fazla > 0: s = i + int(EN * 50); tut[s:s + fazla] = False
        i = j
    else: i += 1
yer = np.cumsum(tut) / 100
parca = []; i = 0
while i < len(e):
    if tut[i]:
        j = i
        while j < len(e) and tut[j]: j += 1
        parca.append(x[i * n:j * n]); i = j
    else: i += 1
y = np.concatenate(parca); y = y / np.abs(y).max() * .89
for w in k:
    w["a"] = round(float(yer[min(int(w["a"] * 100), len(yer) - 1)]), 3); w["b"] = round(float(yer[min(int(w["b"] * 100), len(yer) - 1)]), 3)
json.dump(k, open(B + "/zaman.json", "w", encoding="utf8"), ensure_ascii=False)
with wave.open(B + "/ses.wav", "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((y * 32767).astype(np.int16).tobytes())
print("sure", round(len(y) / SR, 2))
