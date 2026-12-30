---
name: claude-animasyon-shorts
description: Türkçe dikey animasyon Shorts yapar - iki boyutlu çizgi karakterler, üç boyutlu boyalı dünya, siyah mürekkep çizgisi, kelime kelime altyazı, kodla üretilen müzik ve efekt. "Animasyon shorts yap", "Yamuk Kule gibi video", "2D karakter 3D dünya" denince ya da şaşırtıcı bir tarih/bilim hikâyesi kısa videoya çevrilecekse kullan.
---

# Claude Animasyon Shorts

55-65 saniyelik, 1080x1920, 30 kare/sn hikâye. Görüntüyü three.js çizer, Chrome kare kare verir, ffmpeg birleştirir. Yapay zekâ video aracı yok.
Çalışan örnek: **Yamuk Kule** (Pisa Kulesi). Önce `ornekler/yamuk-kule-720p.mp4` ile `ornekler/kareler/` klasörüne bak.

## Kurulum
`npm install` · `pip install edge-tts numpy faster-whisper` · ffmpeg ve Google Chrome kurulu olmalı. Chrome başka yerdeyse `CHROME` ortam değişkenine yolunu yaz.

## Sıra
1. **Hikâye.** Gerçek, şaşırtıcı ve gözle görülür bir neden-sonuç seç. Her bilgiyi en az bir güvenilir kaynaktan doğrula; doğrulanmayanı yazma. Kaynakları `KAYNAKLAR.md` dosyasına ekle.
2. **Senaryo** (`ses/metin.txt`, 150 kelime civarı). Kalıp:
   çelişki (ilk cümle) → yer ve yıl → 3-4 basamak büyüyen olay → "ama işin tuhafı şu" → **"Bak şimdi"** ile açıklama → günlük hayattan benzetme → tek cümle sonuç → ters köşe.
   Sayıları yazıyla yaz. Ekranda rakam görünsün istersen `motor.js` içindeki `SAYI` listesine ekle.
3. **Ses.** `python ses/seslendir.py` kelime zamanlarını da verir. Sonra `python ses/bosluk.py 0.3` cümle arası boşlukları kısaltır, `zaman.json` üretir. Kendi sesin olacaksa `ses.wav` koy, zamanları faster-whisper ile çıkar.
4. **Çekimler** (`motor/hikaye.js`). `C` listesi: `[başlangıç, bitiş, fonksiyon]`. Bütün zamanlar `zaman.json` kelimelerine kilitli; tepki, kelimesinden 0-3 kare önce gelir. Her şey `t`nin fonksiyonu olmalı, rastgelelik için tohumlu `rast()` kullan. Parçalar aynı anda çizildiği için bu şart.
5. **Dünya ve karakter.** Yeni bina/dekor `dunyaKur` içine, yeni doku `boya.js` → `D`, yeni karakter `K` kadrosuna. Karakter seçenekleri: `kiyafet, ten, sapka, sac, kel, biyik, sakal, gozluk, yuz, kol, prop, adim`.
6. **Önce tek kare.** `W=540 node ciz.mjs kare 20,150,345 cikti/k_`. Her çekimden en az iki kare çiz, tek sayfada yan yana koy, gözle bak.
7. **Müzik ve efekt.** `python ses/muzik.py`. Olay zamanlarını bu dosyanın efekt bölümünde güncelle.
8. **Video.** `node ciz.mjs video cikti/goruntu.mp4 3`, sonra
   `ffmpeg -i cikti/goruntu.mp4 -i ses/karisim.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest cikti/video.mp4`
9. **Denetim.** `python araclar/kontrol.py cikti/video.mp4 cikti/kontrol.jpg`. Siyah 0, donuk 0, ses -14 LUFS civarı olmalı. `sicrama` listesindeki her kareye gözle bak; bilerek yapılan sarsıntı da listeye girer.

## Bir tarzı öğrenirken
- Claude'a "nasıl görünüyor" diye sorma, ölçtür: `python araclar/olc.py KLASOR sonuc.json --sayfa SAYFALAR`.
- Tek kare farkına güvenme. 20 örnekte bu ölçü kameraya zamanın %74'ünde "duruyor" dedi; 10 karelik aralıkla bakınca duran an çıkmadı. İki ölçüyü birlikte oku.
- Örnekler yalnız ölçüm içindir. Başkasının karakterini, senaryosunu, çekimini kopyalama; görüntüsünü yayımlama.

- Bitince farkı da ölç: `python araclar/fark.py ORNEKLER bizim.mp4 sonuc.json` (kesme ve kamera `olc.py`'de).

### Yamuk Kule'nin örneklerden farkı (sonraki sürümün listesi)
| Başlık | 20 örnek (ortanca) | Yamuk Kule |
|---|---|---|
| Koyu çizgili kenar | %55 | %43 |
| En koyu yer (0-1) | 0,034 | 0,121 |
| İnce doku | 1,13 | 0,60 |
| Bulanık alan | %21 | %30 |
| Koyu yerlerin maviliği | 0,016 (neredeyse nötr) | 0,200 (çok mavi) |
| Sert kesme | 5,5 | 15 |
| On kare arayla duran an | %0 | %1,1 |

**Düzeltme:** Aşağıdaki "gölge mavi" değeri bizim tercihimiz; ölçümde örneklerin gölgesi neredeyse nötr çıktı. Örneklere yaklaşmak için maviyi azalt, koyuları derinleştir.

## Görünüm değerleri
| Şey | Değer |
|---|---|
| Gündüz | güneş (-.55,.72,.62), aydınlık (1.12,1.06,.95), gölge **mavi** (.52,.58,.84) |
| Akşam | aydınlık (1.28,.98,.66), gölge **mor** (.47,.38,.72); kahverengi gölge yok |
| Gece | aydınlık (.86,.98,1.34), gölge (.27,.32,.68); açıklama bölümü burada |
| Mürekkep | dünya çizgisi `kal` 2.1, uzakta %56'sına iner; karakterin kendi mor-siyah çizgisi `#241726` |
| Bulanıklık | yakın çekimde 7-13 piksel, geniş çekimde 0 |
| Siyah | tam siyah yok, en koyu yer hafif mor |
| Kamera | yumuşak kalkış ve duruş; her çekimde sürekli çok yavaş yaklaşma |

## Düştüğümüz tuzaklar
- **Mürekkep bulanıklıktan önce, ayrı geçişte.** Aynı geçişte bulanıklık çizgiyi siler.
- **Dikey kadraj dardır.** Genişlik, yüksekliğin %56'sı. Oyuncular yana dizilince kadrajdan çıkar; kamerayı geri al, oyuncuyu öne koy.
- **Eğilen yapıya basan karakter havada kalır.** Yapının yarıçapını ve eğimden gelen yana kaymayı hesaba kat.
- **Toz küçük olursa top gibi görünür.** Boyunu sahnenin genişliğine bağla.
- **Sütun kemerin ortasına değil, iki kemerin arasına gelir.**
- Kafasının arkası beyaz saçlı karakter başörtülü gibi okunuyor; yaşlı erkekte `kel` kullan.
- Altyazı yakın çekimde yüzün altında, geniş çekimde ayakların üstünde kalmalı: yükseklik %76.
