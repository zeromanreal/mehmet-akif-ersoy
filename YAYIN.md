# Özel alan adıyla yayın

Sırayı değiştirmeyin: DNS kaydını GitHub ayarından önce açmak, alan adınızda başkasının site yayımlamasına yol açabilir.

1. **Alan adını doğrulayın.** GitHub profil ayarları, Pages, Add a domain. Verilen `_github-pages-challenge-zeromanreal` TXT kaydını DNS'e ekleyin ve hiç silmeyin. Spaceship'te Host alanına yalnız `_github-pages-challenge-zeromanreal` yazın; `@` yazarsanız doğrulama başarısız olur.
2. **Pages'i açın.** Depoda Settings, Pages, Source: GitHub Actions.
3. **Adres.** `content/site.json` içindeki `url` değeri `https://mehmetakifersoy.org/` olmalı (sonda eğik çizgi).
4. **Custom domain** alanına alan adını yazıp kaydedin. `CNAME` dosyası gerekmez.
5. **DNS kayıtlarını ekleyin.** Kök alan için A: `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`. AAAA: `2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`, `2606:50c0:8003::153`. `www` için CNAME: `zeromanreal.github.io`. Joker (`*`) kayıt açmayın.
6. **Enforce HTTPS** kutusunu işaretleyin. Sertifikanın hazırlanması 24 saati bulabilir.

## Alan adı hesabı

- Kayıt firmasında iki adımlı doğrulama, transfer kilidi ve otomatik yenileme açık olsun.
- Destekliyorsa DNSSEC'i açın.
- CAA kaydı kullanacaksanız `letsencrypt.org` için izin verin; yoksa sertifika yenilenmez.
- `mehmetakifersoy.org` Spaceship e-posta yönlendirmesi kullanıyor. MX kayıtlarını ve `v=spf1` ile başlayan TXT kaydını silmeyin.

## İsteğe bağlı: HTTP başlıkları

Cloudflare gibi bir CDN kullanırsanız şu başlıkları ekleyin:

```
Strict-Transport-Security: max-age=31536000
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
Content-Security-Policy: frame-ancestors 'none'
Referrer-Policy: strict-origin-when-cross-origin
Permissions-Policy: camera=(), microphone=(), geolocation=()
```

Siteyi kapatırsanız önce DNS kayıtlarını silin, sonra Pages'i kapatın.

## Google'a tanıtma

1. [Search Console](https://search.google.com/search-console) → **Mülk ekle** → **Alan adı** → `mehmetakifersoy.org`.
2. Verilen `google-site-verification=…` değerini Spaceship'te yeni bir TXT kaydı olarak ekleyin (ana makine `@`). Mevcut `v=spf1` ve `_github-pages-challenge-…` kayıtlarını silmeyin.
   DNS'e dokunmadan: **URL öneki** ile `https://mehmetakifersoy.org/` ekleyin, **HTML etiketi** yöntemini seçin ve `content="…"` içindeki kodu `content/site.json` dosyasındaki `google_dogrulama` alanına yazın. Kod sitede kaldığı sürece doğrulama geçerlidir.
3. **Site Haritaları** bölümüne `https://mehmetakifersoy.org/sitemap.xml` yazıp gönderin.
4. **URL denetleme** ile önce ana sayfa ve `istiklal-marsi.html` için dizine ekleme isteyin.

Başlıklar, açıklamalar ve hedef aramalar `content/seo.json` içindedir. `hedef` yalnızca bizim için not; sayfalara yazılmaz. `tools/check_site.py` başlık ve açıklama uzunluklarını, tekrarları ve site haritasını denetler.
