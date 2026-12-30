# Gerçekçi 3D: "Damar"

32 saniyelik dikey video. Blender (Cycles) çizer, sahnelerin tamamı Python ile kurulur.
Bu klasör Yamuk Kule skill'inden ayrıdır; tek komutluk bir kurulum değil, çalışmanın kodudur.

| Dosya | İş |
|---|---|
| `indir.py` | Poly Haven'dan stadyum, gökyüzü ve zemin dokularını indirir |
| `insan.py` | MakeHuman (MPFB) ile giyimli, iskeletli karakter |
| `tisort.py` | Tişörte ad yazar |
| `damar.py` | Bedenin içinde atardamar ve toplardamar ağacı büyütür, iskelete bağlar |
| `doku.py` | Saha, bulut ve bina dokularını boyar |
| `sahne.py` | Stadyum, saha, saydam beden, şehir, Dünya sahneleri |
| `muzik.py` | Müzik ve efektler |
| `yapim.py` | Aşağıdaki yapım görseli |
| `birlestir.py` | Geçiş, altyazı, sayı ve sesi birleştirir |

![Yapım](damar-yapim.jpg)
![Kareler](damar-kareler.jpg)

## Gerekenler
Blender 5.2, [MPFB](https://extensions.blender.org/add-ons/mpfb/) eklentisi, MakeHuman system assets (CC0) paketi, Python (numpy, scipy, Pillow), ffmpeg.
Betikler `kod/` klasöründe durur ve bir üst klasörde `indir/`, `ses/`, `br/` (Blender kullanıcı klasörü) bekler.
Ses için depodaki `ses/seslendir.py` ve `ses/bosluk.py` kullanılır.

## Damar ağacı nasıl büyüyor
1. Ana damarlar iskelet kemikleri boyunca çekilir.
2. Bedenin içine binlerce hedef nokta serpilir.
3. Her nokta en yakın dala, bedenin dışına çıkmadan bağlanır.
4. Kalınlık Murray kuralıyla hesaplanır: ana dalın kalınlığı, çocuklarının toplamından gelir.

Görsel bir benzetmedir, anatomik model değildir.

## Kaynaklar
Karakter: MakeHuman (CC0) · Stadyum, gökyüzü, zemin: Poly Haven (CC0) · Dünya, yıldızlar: [Solar System Scope](https://www.solarsystemscope.com/textures/) (CC BY 4.0)
Uzunluk: "100 bin km" August Krogh'un eski kılcal damar tahmini. "9-19 bin km" [Kurzgesagt'ın aktardığı](https://www.youtube.com/watch?v=bgo7rm5Maqg) yeni hesap; asıl makale tarafımızdan okunmadı.
