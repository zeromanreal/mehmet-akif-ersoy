# Mehmet Âkif Ersoy

Mehmet Âkif Ersoy'un hayatını, Safahat'ı ve İstiklâl Marşı'nın hikâyesini belgeleriyle anlatan site. GitHub Pages'te yayımlanır: <https://zeromanreal.github.io/mehmet-akif-ersoy/>

## Düzen

- `content/`: metinler, kaynaklar ve görsel künyeleri (JSON). Okunabilir özeti `content/KATALOG.md`.
- `content/safahat/`: Safahat'ın kitapları ve İstiklâl Marşı.
- `content/vaazlar.json`: Kastamonu ve Balıkesir vaazlarının tam metni.
- `content/pages.json`: arşiv ve eser bölümleri. `body` içinde paragraf (düz yazı), `h` (başlık) ve `kayit` (liste) kullanılır; `sources` kaynak kimlikleridir.
- `tools/layout.html`: bütün sayfaların çerçevesi. `tools/home.html`: ana sayfa. Soldaki menü `tools/build_site.py` içindeki `KATALOG` listesidir.
- Kökteki ve `safahat/` içindeki `.html` dosyaları ile `safahat/dizin.json` **üretilir**, elle değiştirmeyin.

## İçerik değiştirmek

`content/` içindeki JSON dosyasını düzenleyin, sonra:

```sh
python3 tools/build_catalog.py   # kaynakları denetler, KATALOG.md'yi yazar
python3 tools/build_site.py      # bütün sayfaları yazar
```

**Boş bir bölümü doldurmak:** `content/pages.json` içinde bölümün `body` listesine paragrafları ekleyin. "Yakında" etiketi kendiliğinden kalkar.

## Açılış görselleri

`assets/portre-kesik.webp` arka planı saydam portredir. Bayrak görselleri `python3 tools/render_flag.py` ile üretilir; ay ve yıldız Türk Bayrağı Kanunu'ndaki ölçülerdedir.

## Haklar

Safahat metinleri Diyanet İşleri Başkanlığı'nın [Dijital Safahat](https://safahat.diyanet.gov.tr/) sitesinden alınmıştır. Gölgeler'in 1929'dan önce yayımlandığını bildiğimiz on şiiri tam metindir; diğerleri Diyanet'e bağlanır. Görseller Wikimedia Commons'tan yüklenir; yazar ve lisansları sayfanın altında listelenir. Yazı tipleri SIL Open Font License ile `assets/fonts/` içindedir. Harita verisi Natural Earth'tür (kamu malı).
