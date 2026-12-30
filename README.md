# Claude Animasyon Shorts

Claude Code için ücretsiz skill: **iki boyutlu karakterler, üç boyutlu dünya**, Türkçe hikâye Shorts'ları.
Her kare kodla çiziliyor. Yapay zekâ video aracı, hazır model ya da hazır doku yok.

![Yamuk Kule](ornekler/kapak.jpg)

Örnek video: [`ornekler/yamuk-kule-720p.mp4`](ornekler/yamuk-kule-720p.mp4) (Pisa Kulesi'ni yamuk yapan şey onu nasıl kurtardı?)

## İçinde ne var?
| Yol | Ne işe yarar |
|---|---|
| `SKILL.md` | Claude'un izlediği iş akışı, görünüm değerleri, düştüğümüz tuzaklar |
| `motor/` | Dünya, kule, karakterler, ışık, mürekkep çizgisi, bulanıklık, kamera |
| `ses/` | Seslendirme, boşluk kısaltma, kodla üretilen müzik ve efektler |
| `araclar/` | Tarz ölçümü, konuşma çözümü, kare kare denetim |
| `olcumler/` | 20 dikey videonun ölçüm özeti ve bizim videonun değerleri |
| `ornekler/` | Yamuk Kule'nin 1.812 karesinin tamamı (31 sayfa), 23 büyük kare, önce/sonra |

## Kurulum
```bash
git clone https://github.com/ilhansoylemez/claude-animasyon-shorts ~/.claude/skills/claude-animasyon-shorts
cd ~/.claude/skills/claude-animasyon-shorts
npm install
pip install edge-tts numpy faster-whisper
```
Ayrıca [ffmpeg](https://ffmpeg.org), Google Chrome, Node 20+ ve Python 3.10+ gerekir.

Sonra Claude Code'a yaz: *"claude-animasyon-shorts skill'ini kullan, … hakkında bir Shorts yap."*

## Örneği kendin çiz
```bash
python ses/seslendir.py && python ses/bosluk.py 0.3 && python ses/muzik.py
npm run video
ffmpeg -i cikti/goruntu.mp4 -i ses/karisim.wav -map 0:v -map 1:a -c:v copy -c:a aac -shortest cikti/yamuk-kule.mp4
```
RTX 5060 ekran kartlı dizüstünde 60 saniyelik görüntü yaklaşık bir dakikada çizildi. Ekran kartın yoksa çok daha uzun sürer.

## Bilmen gerekenler
- `seslendir.py`, metni Microsoft Edge'in çevrimiçi ses hizmetine gönderir. İstersen kendi sesini kullan.
- Ölçümde kullanılan videolar depoda yok; görsellerin hepsi bu projenin kendi çıktısı.
- Hikâyenin kaynakları: [`KAYNAKLAR.md`](KAYNAKLAR.md).
- İş akışı fikri [mromidev/claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts) projesinden (MIT). Kod, karakterler ve hikâye baştan yazıldı.

## Lisans
MIT

## Ek: gerçekçi 3D
Blender ile yapılan 32 saniyelik "Damar" videosunun kodu: [`gercekci-3d/`](gercekci-3d/README.md)
