# Güvenlik

Bir güvenlik açığı bulduysanız herkese açık kayıt açmayın. [Özel bildirim formunu](https://github.com/zeromanreal/mehmet-akif-ersoy/security/advisories/new) kullanın ve açığı nasıl yeniden oluşturabileceğimizi yazın.

## Alınan önlemler

- **Saldırı yüzeyi:** Site statiktir. Sunucu kodu, veritabanı, üyelik, çerez ve üçüncü taraf betik yoktur.
- **Tarayıcı:** İçerik güvenliği politikası (CSP) yalnız sitenin kendi betik ve stillerine izin verir. Satır içi kod ve HTML'e metin yazan işlevler kapalıdır (Trusted Types).
- **İçerik:** `tools/build_site.py`, `content/` içindeki bağlantı ve kimlikleri denetler; https olmayan bağlantıyı ve izinsiz görsel kaynağını reddeder.
- **Yayın:** Yalnız `_site/` yayımlanır. `tools/check_site.py` her değişiklikte CSP'yi, satır içi kodu, dış kaynakları ve bağlantıları denetler; hata varsa yayın durur.
- **Tedarik zinciri:** GitHub Actions eylemleri tam sürüm kimliğine sabitlenmiştir, Dependabot günceller. Her iş yalnız gereken izni alır. CodeQL haftalık çalışır.

GitHub Pages özel HTTP başlığı göndermediği için `X-Frame-Options` ve benzeri başlıklar yalnız araya bir CDN konursa eklenebilir. Ayrıntı: `YAYIN.md`.
