"""Bitmiş videoyu kare kare denetler: siyah, beyaz, donuk ve sıçrayan kare, ses yüksekliği, özet sayfa.
python kontrol.py video.mp4 sayfa.jpg"""
import sys, subprocess, re, json
import numpy as np
v = sys.argv[1]; W, H = 180, 320
ses = subprocess.Popen(["ffmpeg", "-hide_banner", "-nostats", "-i", v, "-vn", "-af", "ebur128=framelog=quiet:peak=true", "-f", "null", "-"], stderr=subprocess.PIPE, text=True)
say = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", "fps=2/3,scale=270:-2,tile=8x5", "-frames:v", "1", sys.argv[2]])
g = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-vf", f"scale={W}:{H}", "-pix_fmt", "gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout, np.uint8).reshape(-1, H, W).astype(np.float32)
o, f = g.mean((1, 2)), np.abs(np.diff(g, axis=0)).mean((1, 2)); don = f < .05; en = i = 0
for d in don: i = i + 1 if d else 0; en = max(en, i)
sic = [i for i in range(1, len(f) - 1) if f[i] > 20 and f[i + 1] > 20 and np.abs(g[i + 2] - g[i]).mean() < 6]  # tek karelik bozuk görüntü
say.wait(); e = ses.communicate()[1]; b = lambda k: float(re.findall(k + r":\s+(-?[\d.]+)", e)[-1])
p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,duration", "-of", "json", v], capture_output=True, text=True).stdout)["streams"]
print(json.dumps(dict(kare=len(g), siyah=int((o < 8).sum()), beyaz=int((o > 245).sum()), en_uzun_donuk_kare=int(en), sicrama=sic, ses_LUFS=b("I"), tepe_dB=b("Peak"), akis=p), indent=1))
