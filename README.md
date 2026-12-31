# Mehmet Âkif Ersoy

Mehmet Âkif Ersoy'un hayatını, Safahat'ı ve İstiklâl Marşı'nın hikâyesini belgeleriyle anlatan site. GitHub Pages'te yayımlanır: <https://mehmetakifersoy.org/>

## Düzen

- `content/`: metinler, kaynaklar ve görsel künyeleri (JSON). Okunabilir özeti `content/KATALOG.md`.
- `content/safahat/`: Safahat'ın kitapları ve İstiklâl Marşı.
- `content/vaazlar.json`: Kastamonu ve Balıkesir vaazlarının tam metni.
- `content/seo.json`: her sayfanın arama başlığı, açıklaması ve hedef aramaları.
- `content/pages.json`: arşiv ve eser bölümleri. `body` içinde paragraf (düz yazı), `h` (başlık) ve `kayit` (liste) kullanılır; `foto` (fotoğraf kümesi; kayıt numarası, yer ve açıklama `media.json` içindeki `foto` alanından gelir) ve `eposta` (`content/site.json` içindeki adres) da vardır; kayıttaki `konu`, o konu satırıyla e-posta bağlantısı ekler; `sources` kaynak kimlikleridir.
- `tools/layout.html`: bütün sayfaların çerçevesi. `tools/home.html`: ana sayfa. Soldaki menü `tools/build_site.py` içindeki `KATALOG` listesidir.
- `_site/`: yayımlanan sayfalar. Depoya konmaz, her yayında yeniden üretilir.
- `content/site.json`: sitenin adresi. `YAYIN.md`: özel alan adı adımları. `SECURITY.md`: güvenlik önlemleri.

## İçerik değiştirmek

`content/` içindeki JSON dosyasını düzenleyin, sonra:

```sh
python3 tools/build_catalog.py   # kaynakları denetler, KATALOG.md'yi yazar
python3 tools/build_site.py      # sayfaları _site/ içine yazar
python3 tools/check_site.py      # güvenlik ve bağlantı denetimi
python3 -m http.server -d _site  # http://localhost:8000 adresinde önizleme
```

**Boş bir bölümü doldurmak:** `content/pages.json` içinde bölümün `body` listesine paragrafları ekleyin. "Yakında" etiketi kendiliğinden kalkar.

## Açılış görselleri

`assets/portre-kesik.webp` arka planı saydam portredir. Bayrak görselleri `python3 tools/render_flag.py` ile üretilir; ay ve yıldız Türk Bayrağı Kanunu'ndaki ölçülerdedir.

## Haklar

Safahat metinleri Diyanet İşleri Başkanlığı'nın [Dijital Safahat](https://safahat.diyanet.gov.tr/) sitesinden alınmıştır. Gölgeler'in 1929'dan önce yayımlandığını bildiğimiz on şiiri tam metindir; diğerleri Diyanet'e bağlanır. Görseller Wikimedia Commons'tan yüklenir; yazar ve lisansları sayfanın altında listelenir. Yazı tipleri SIL Open Font License ile `assets/fonts/` içindedir. Harita verisi Natural Earth'tür (kamu malı).
