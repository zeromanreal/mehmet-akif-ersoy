# Mehmet Âkif Ersoy

Mehmet Âkif Ersoy'un hayatını, Safahat'ı ve İstiklâl Marşı'nın hikâyesini belgeleriyle anlatan site. GitHub Pages'te yayımlanır: <https://zeromanreal.github.io/mehmet-akif-ersoy/>

## Düzen

- `content/`: metinler, kaynaklar, görsel künyeleri ve açık sorular (JSON). Okunabilir özeti `content/KATALOG.md`.
- `tools/template.html`: sayfanın iskeleti. `styles.css` ve `script.js`: görünüm ve etkileşim.
- `index.html`: **üretilen dosya**, elle değiştirmeyin.

## Metin değiştirmek

`content/` içindeki JSON dosyasını düzenleyin, sonra:

```sh
python3 tools/build_catalog.py   # kaynakları denetler, KATALOG.md'yi yazar
python3 tools/build_site.py      # index.html'i yazar
```

## Açılış görselleri

`assets/portre-kesik.webp` arka planı saydam portredir. Bayrak görselleri `python3 tools/render_flag.py` ile üretilir; ay ve yıldız Türk Bayrağı Kanunu'ndaki ölçülerdedir.

## Haklar

Görseller Wikimedia Commons'tan yüklenir; yazar ve lisansları sayfanın altında listelenir. Yazı tipleri SIL Open Font License ile `assets/fonts/` içindedir. Harita verisi Natural Earth'tür (kamu malı).
