# Özel alan adıyla yayın

Sırayı değiştirmeyin: DNS kaydını GitHub ayarından önce açmak, alan adınızda başkasının site yayımlamasına yol açabilir.

1. **Alan adını doğrulayın.** GitHub profil ayarları, Pages, Add a domain. Verilen `_github-pages-challenge-zeromanreal` TXT kaydını DNS'e ekleyin ve hiç silmeyin.
2. **Pages'i açın.** Depoda Settings, Pages, Source: GitHub Actions.
3. **Adresi yazın.** `content/site.json` içindeki `url` değerini yeni adres yapın (`https://ornek.org/`, sonda eğik çizgi). Bir çekme isteğiyle `main` dalına alın.
4. **Custom domain** alanına alan adını yazıp kaydedin. `CNAME` dosyası gerekmez.
5. **DNS kayıtlarını ekleyin.** Kök alan için A: `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`. AAAA: `2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`, `2606:50c0:8003::153`. `www` için CNAME: `zeromanreal.github.io`. Joker (`*`) kayıt açmayın.
6. **Enforce HTTPS** kutusunu işaretleyin. Sertifikanın hazırlanması 24 saati bulabilir.

## Alan adı hesabı

- Kayıt firmasında iki adımlı doğrulama, transfer kilidi ve otomatik yenileme açık olsun.
- Destekliyorsa DNSSEC'i açın.
- CAA kaydı kullanacaksanız `letsencrypt.org` için izin verin; yoksa sertifika yenilenmez.
- Alan adından e-posta göndermeyecekseniz sahte postayı engelleyin: `TXT @ "v=spf1 -all"`, `TXT _dmarc "v=DMARC1; p=reject"`, `MX 0 .`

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
