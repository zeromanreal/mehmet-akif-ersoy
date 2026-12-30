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

## Portre eklemek

Hakları açık bir portreyi tam olarak `assets/portre.jpg` adıyla yükleyin. Açılış ekranında kendiliğinden görünür; başka bir işlem gerekmez. Dosya yoksa sayfa portresiz düzeni kullanır.

## Haklar

Görseller Wikimedia Commons'tan yüklenir; yazar ve lisansları sayfanın altında listelenir. Yazı tipleri SIL Open Font License ile `assets/fonts/` içindedir. Harita verisi Natural Earth'tür (kamu malı).
