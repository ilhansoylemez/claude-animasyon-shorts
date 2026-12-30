"""Klasördeki videoların konuşmasını çözer, senaryo kalıbını sayar. python metin_coz.py KLASOR CIKTI.json"""
import sys, glob, json, os, subprocess
import numpy as np
from faster_whisper import WhisperModel, BatchedInferencePipeline
try:
    m = WhisperModel("small", device="cuda", compute_type="float16"); list(m.transcribe(np.zeros(16000, np.float32), language="en")[0])
except Exception as e:
    print("cpu:", str(e)[:80]); m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=8)
m = BatchedInferencePipeline(m); s = []
for y in sorted(glob.glob(os.path.join(sys.argv[1], "*.mp4"))):
    ses = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", y, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
    p, b = m.transcribe(ses, batch_size=8); p = list(p); t = " ".join(x.text.strip() for x in p)
    s.append(dict(ad=os.path.basename(y)[:-4], dil=b.language, kelime_sn=round(len(t.split()) / b.duration, 2), you_see=("you see," in t.lower()), ilk=t[:140], metin=t))
json.dump(s, open(sys.argv[2], "w", encoding="utf8"), ensure_ascii=False, indent=1)
print("you see:", sum(x["you_see"] for x in s), "/", len(s), "| ort kelime/sn", round(sum(x["kelime_sn"] for x in s) / len(s), 2))
for x in s: print(x["dil"], x["kelime_sn"], x["you_see"], x["ilk"])
