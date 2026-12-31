"""Build the site into _site/. Run: python3 tools/build_site.py

Only the files listed in STATIC and the generated pages are published. Links in content/
must be https, and media may only come from MEDIA_HOSTS.
"""
import html
import json
import math
import pathlib
import re
import shutil
from urllib.parse import quote, urlsplit

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
load = lambda n: json.loads((ROOT / "content" / f"{n}.json").read_text("utf-8"))
e = html.escape
STATIC = ["favicon.ico", "favicon.svg", "assets/simge-180.png", "ortak.js", "script.js", "safahat.js", "basla.js", "assets/bayrak.webp", "assets/bayrak-dik.webp",
          "assets/portre-kesik.webp", "assets/paylasim.jpg"]
MEDIA_HOSTS = {"thumb.wikimedia.org", "upload.wikimedia.org"}


def dogrula(x, yer="content"):
    """Reject unsafe links and identifiers before they reach a page."""
    if isinstance(x, list):
        for n, y in enumerate(x):
            dogrula(y, f"{yer}[{n}]")
    elif isinstance(x, dict):
        for k, y in x.items():
            if k in ("url", "u", "page", "web", "source") and isinstance(y, str):
                p = urlsplit(y)
                if p.scheme != "https" or not p.hostname or p.username or p.password or re.search(r"[\s<>\"\\\\]", y):
                    raise ValueError(f"{yer}.{k}: unsafe link {y!r}")
                if k == "web" and p.hostname not in MEDIA_HOSTS:
                    raise ValueError(f"{yer}.{k}: media host not allowed: {p.hostname}")
            elif k in ("id", "slug") and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", str(y)):
                raise ValueError(f"{yer}.{k}: unsafe identifier {y!r}")
            else:
                dogrula(y, f"{yer}.{k}")


for dosya in sorted((ROOT / "content").rglob("*.json")):
    dogrula(json.loads(dosya.read_text("utf-8")), dosya.name)
site = load("site")
SITE = site["url"]
if not SITE.endswith("/"):
    raise ValueError("site.json: url must end with /")
EPOSTA = site["email"]
if not re.fullmatch(r"[a-z0-9.-]+@[a-z0-9-]+(\.[a-z0-9-]+)+", EPOSTA):
    raise ValueError("site.json: email is not valid")
GOOGLE = site["google_dogrulama"]
if not re.fullmatch(r"[A-Za-z0-9_-]*", GOOGLE):
    raise ValueError("site.json: google_dogrulama must be only the code inside content=\"...\"")
if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir()
for s in STATIC + [str(p.relative_to(ROOT)) for p in sorted((ROOT / "assets/fonts").iterdir()) if p.suffix in (".woff2", ".txt")]:
    (OUT / s).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / s, OUT / s)
media = {m["id"]: m for m in load("media")}
sources = {s["id"]: s for s in load("sources")}
timeline, chapters, anthem, works, journey = map(load, ["timeline", "chapters", "anthem", "works", "journey"])
used = []
AYLAR = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()


def tarih(d):
    p = d.split("-")
    out = [p[0]]
    if len(p) > 1:
        out.insert(0, AYLAR[int(p[1]) - 1])
    if len(p) > 2:
        out.insert(0, str(int(p[2])))
    return " ".join(out)


sayi = lambda n: f"{n:,}".replace(",", ".")


def figure(mid, cls=""):
    m = media[mid]
    if mid not in used:
        used.append(mid)
    kind = "doc" if m["height"] > m["width"] * 1.2 and mid not in ("misir-apartmani", "kabir") else "photo"
    return (f'<figure class="fig {kind} {cls}"><a href="{e(m["page"])}" data-zoom="{e(m["web"])}">'
            f'<img src="{e(m["web"])}" width="{m["width"]}" height="{m["height"]}" loading="lazy" alt="{e(m["alt"])}"></a>'
            f'<figcaption>{e(m["caption"])}</figcaption></figure>')


KITALAR = [
    ["Korkma, sönmez bu şafaklarda yüzen al sancak;", "Sönmeden yurdumun üstünde tüten en son ocak.",
     "O benim milletimin yıldızıdır, parlayacak;", "O benimdir, o benim milletimindir ancak."],
    ["Çatma, kurban olayım, çehreni ey nazlı hilâl!", "Kahraman ırkıma bir gül! Ne bu şiddet, bu celâl?",
     "Sana olmaz dökülen kanlarımız sonra helâl;", "Hakkıdır, Hakk'a tapan, milletimin istiklâl!"],
]
verse = "".join("<p>" + "".join(f"<span>{e(d)}</span>" for d in k) + "</p>" for k in KITALAR)
# Hayat
life, SHOW = "", {"mucadele": ["kastamonu-vaazi"], "son": []}
for c in chapters:
    ev = "".join(
        f'<li data-year="{t["date"][:4]}"><time datetime="{t["date"]}">{tarih(t["date"])}</time>'
        f'<div><h4>{e(t["title"])}</h4><p>{e(t["text"])}</p></div></li>'
        for t in timeline if t["period"] == c["id"])
    figs = "".join(figure(m) for m in SHOW.get(c["id"], []))
    life += (f'<section class="bolum" id="{c["id"]}" data-year="{c["years"][:4]}"><h3>{e(c["title"])}</h3>'
             f'<p class="yillar">{c["years"]}</p>' + "".join(f"<p class='metin'>{e(p)}</p>" for p in c["text"])
             + f'<ol class="olaylar">{ev}</ol>{figs}</section>')
life_nav = "".join(f'<li><a href="#{c["id"]}">{e(c["title"])}</a></li>' for c in chapters)

# Marş
steps = "".join(
    f'<li class="adim"><h3><button type="button" aria-expanded="true" aria-controls="adim{i}">'
    f'{tarih(s["date"])}</button></h3><div class="panel" id="adim{i}"><p>{e(s["text"])}</p>'
    + "".join(figure(m) for m in s["media"] if "width" in media[m]) + "</div></li>"
    for i, s in enumerate(anthem["steps"], 1))
used.append("ses-ungor")

# Safahat
saf = works["safahat"]
kitaplar = {int(p.name[0]): json.loads(p.read_text("utf-8")) for p in sorted((ROOT / "content/safahat").glob("*.json"))}
SLUG = {n: k["slug"] for n, k in kitaplar.items()}
books = "".join(
    f'<li><button type="button" class="sirt s{b["no"]}" aria-pressed="{"true" if b["no"] == 1 else "false"}" '
    f'data-t="{e(b["title"])}" data-y="{b["year"]}" data-p="{b["poems"]}" data-l="{sayi(b["lines"])}" data-s="{e(b["summary"])}" data-h="safahat/{SLUG[b["no"]]}.html">'
    f'<span>{e(b["title"])}</span><small>{b["year"]}</small></button></li>' for b in saf["books"])
b1 = saf["books"][0]
prose = "".join(f'<li><b>{e(p["title"])}</b>, {e(p.get("author", ""))}{", " if p.get("author") else ""}{p["kind"]}</li>'
                for p in works["prose_and_translations"]["items"] if "check" not in p)

# Yolculuk: tools/map-land.txt ile aynı Mercator ölçeği
S, L0, T = 1000 / math.radians(57), -2, 56
merc = lambda d: math.log(math.tan(math.pi / 4 + math.radians(d) / 2))
xy = lambda j: (S * math.radians(j["lon"] - L0), S * (merc(T) - merc(j["lat"])))
pts = [xy(j) for j in journey]
arcs = ""
for i, ((x1, y1), (x2, y2)) in enumerate(zip(pts, pts[1:]), 1):
    bend = 0.18
    arcs += (f'<path class="yol" data-i="{i}" pathLength="1" d="M{x1:.0f} {y1:.0f}Q{(x1 + x2) / 2 + (y2 - y1) * bend:.0f} '
             f'{(y1 + y2) / 2 - (x2 - x1) * bend:.0f} {x2:.0f} {y2:.0f}"/>')
dots = ""
for i, (j, (x, y)) in enumerate(zip(journey, pts)):
    if i == len(journey) - 1:
        continue
    dx, dy, anchor = j["label"]
    dots += (f'<g class="nokta" data-place="{e(j["place"])}"><circle cx="{x:.0f}" cy="{y:.0f}" r="7"/>'
             f'<text x="{x + dx:.0f}" y="{y + dy:.0f}" text-anchor="{anchor}">{e(j["place"])}</text></g>')
land = (ROOT / "tools/map-land.txt").read_text()
stops = "".join(
    f'<li><button type="button" data-i="{i}" data-place="{e(j["place"])}" aria-expanded="{"true" if i == 0 else "false"}">'
    f'<b>{e(j["place"])}</b><span>{j["date"]}</span></button><div class="panel"><p>{e(j["text"])}</p>'
    + "".join(figure(m) for m in j["media"]) + "</div></li>" for i, j in enumerate(journey))

fields = dict(
    verse=verse, life=life, life_nav=life_nav, steps=steps,
    fig_oda=figure("birinci-meclis"), fig_cagatay=figure("beste-cagatay"), fig_ungor=figure("beste-ungor"),
    audio=e(media["ses-ungor"]["web"]), books=books, b_title=b1["title"], b_year=b1["year"], b_poems=b1["poems"],
    b_lines=sayi(b1["lines"]), b_text=b1["summary"], total_lines=sayi(saf["total_lines"]), total_poems=saf["total_poems"],
    prose=prose, fig_canakkale=figure("canakkale"), fig_bulbul=figure("bulbul"), land=land, arcs=arcs, dots=dots, stops=stops,
    fig_ev=figure("misir-apartmani"), fig_ankara=figure("ankara-ev"), fig_kabir=figure("kabir"))
RENK = {1: "#b9261b", 2: "#28535c", 3: "#10262e", 4: "#f3a98b", 5: "#7c2a2b", 6: "#3d7078", 7: "#10262e"}
# Menüde koyu zemin üstünde görünmesi için iki kitabın rengi açılır
MENU_RENK = {**RENK, 2: "#5f98a3", 3: "#dfe8e7", 7: "#9fbcc0", 5: "#b5565a"}

IKON = dict(
    ana='<path d="M4 11l8-7 8 7v9h-5v-6H9v6H4z"/>', hayat='<circle cx="12" cy="8" r="4"/><path d="M4 21c0-5 4-7 8-7s8 2 8 7"/>',
    mars='<path d="M5 22V3h14l-4 5 4 5H5"/>', yol='<circle cx="6" cy="19" r="2"/><circle cx="18" cy="5" r="2"/><path d="M8 19h7a3.5 3.5 0 000-7H9a3.5 3.5 0 010-7h7"/>',
    yer='<path d="M12 22s7-7 7-12a7 7 0 00-14 0c0 5 7 12 7 12z"/><circle cx="12" cy="10" r="2.5"/>',
    kitap='<path d="M12 6c-2-2-5-2-9-2v14c4 0 7 0 9 2 2-2 5-2 9-2V4c-4 0-7 0-9 2zM12 6v14"/>',
    siir='<path d="M6 3h12v18H6zM9 8h6M9 12h6M9 16h3"/>', kalem='<path d="M4 20l1-5L16 4l4 4L9 19zM13 7l4 4"/>',
    kursu='<path d="M5 9h14l-2 6H7zM12 15v6M8 21h8M12 9V5M10 3h4"/>', mektup='<path d="M3 6h18v13H3zM3 7l9 7 9-7"/>',
    foto='<path d="M3 7h4l2-3h6l2 3h4v13H3z"/><circle cx="12" cy="13" r="4"/>', belge='<path d="M6 3h8l4 4v14H6zM14 3v5h4M9 13h6M9 17h6"/>',
    ses='<path d="M4 9v6h4l6 5V4L8 9zM17 9c1.500 2 1.500 4 0 6M19.500 6.500c3 3.500 3 7.500 0 11"/>',
    yazi='<path d="M4 4h16v12H10l-5 5v-5H4zM8 8h8M8 12h5"/>', takvim='<path d="M4 6h16v15H4zM4 11h16M8 3v5M16 3v5"/>',
    kaynak='<path d="M5 3v18M10 3v18M14 4l5 17"/>', ileti='<path d="M21 3L3 11l7 3 3 7zM10 14l5-5"/>')
sayfalar = {p["id"]: p for p in load("pages")}
# (ikon, ad, adres, ana sayfadaki bölüm)
KATALOG = [
    ("Tanıyın", [("ana", "Ana sayfa", "index.html", ""), ("hayat", "Hayatı", "index.html#hayat", "hayat"),
                 ("mars", "Marşın hikâyesi", "index.html#mars", "mars"), ("yol", "Yolculukları", "index.html#yolculuklar", "yolculuklar"),
                 ("yer", "Ziyaret yerleri", "index.html#ziyaret", "ziyaret")]),
    ("Eserleri", [("kitap", "Safahat", "safahat/index.html", "safahat"), ("siir", "İstiklâl Marşı", "istiklal-marsi.html", None),
                  ("kalem", "Düzyazıları", "duzyazilar.html", None), ("kursu", "Vaazları", "vaazlar.html", None),
                  ("mektup", "Mektupları", "mektuplar.html", None)]),
    ("Arşiv", [("belge", "Belgeler", "belgeler.html", None), ("foto", "Fotoğraflar", "fotograflar.html", None),
               ("ses", "Ses ve video", "ses-video.html", None), ("yazi", "Hakkında yazılanlar", "hakkinda-yazilanlar.html", None)]),
    ("Site", [("takvim", "Etkinlikler", "etkinlikler.html", None), ("kaynak", "Kaynakça", "kaynakca.html", None),
              ("ileti", "İletişim", "iletisim.html", None)]),
]


def sidebar(root, here):
    out = (f'<nav class="katalog" id="katalog" aria-label="Site kataloğu"><a class="kimlik" href="{root}index.html"><span></span>'
           '<b>Mehmet Âkif Ersoy</b><small>1873–1936</small></a>')
    for baslik, ogeler in KATALOG:
        out += f"<h2>{baslik}</h2><ul>"
        for ikon, ad, adres, bolum in ogeler:
            yakinda = (p := sayfalar.get(adres[:-5])) and not p["body"]
            attr = ' aria-current="page"' if adres == here else ""
            attr += " data-ana" if bolum == "" else f' data-bolum="{bolum}"' if bolum else ""
            a = (f'<a class="dugme" href="{root}{adres}"{attr}><svg viewBox="0 0 24 24" aria-hidden="true">{IKON[ikon]}</svg>'
                 f'{ad}{"<em>Yakında</em>" if yakinda else ""}</a>')
            if ikon == "kitap":
                acik = here.startswith("safahat/")
                alt = "".join(
                    f'<li><a href="{root}safahat/{SLUG[b["no"]]}.html" class="m{b["no"]}"'
                    f'{" aria-current=page" if here == f"safahat/{SLUG[b["no"]]}.html" else ""}>{e(b["title"])}</a></li>' for b in saf["books"])
                a = (f'<div class="safahat-ac">{a}<button type="button" class="ok" aria-expanded="{str(acik).lower()}" '
                     f'aria-label="Safahat\'ın yedi kitabı"></button></div><ul class="kitaplar"{"" if acik else " hidden"}>{alt}</ul>')
            out += f"<li>{a}</li>"
        out += "</ul>"
    return out + '<div class="katalog-son"></div></nav>'


layout = (ROOT / "tools/layout.html").read_text("utf-8")
yazilan = []


# Arama motorları: başlık ve açıklamalar content/seo.json, yapısal veri aşağıda
seo = load("seo")
adres = lambda p: SITE + (p[:-10] if p.endswith("index.html") else p)
KISI = {"@type": "Person", "@id": SITE + "#mehmet-akif-ersoy", "name": "Mehmet Âkif Ersoy",
        "alternateName": ["Mehmet Akif Ersoy", "Mehmed Âkif", "Mehmed Ragîf"], "birthDate": "1873-12", "deathDate": "1936-12-27",
        "birthPlace": "Fatih, İstanbul", "deathPlace": "Beyoğlu, İstanbul", "jobTitle": ["Şair", "Veteriner hekim", "Öğretmen", "Milletvekili"],
        "description": "İstiklâl Marşı ve Safahat şairi", "image": SITE + "assets/paylasim.jpg", "url": SITE,
        "sameAs": ["https://tr.wikipedia.org/wiki/Mehmet_%C3%82kif_Ersoy", "https://islamansiklopedisi.org.tr/mehmed-akif-ersoy"]}
YAZAR = {"@id": KISI["@id"], "@type": "Person", "name": KISI["name"], "url": SITE}


def yapisal(path, ad, ek):
    """JSON-LD: site and poet on the home page, breadcrumbs elsewhere, plus the work on text pages."""
    if path == "404.html":
        return ""
    if path == "index.html":
        g = [{"@type": "WebSite", "@id": SITE + "#site", "url": SITE, "name": "Mehmet Âkif Ersoy",
              "alternateName": ["Mehmet Akif Ersoy", "mehmetakifersoy.org"], "inLanguage": "tr"}, KISI]
    else:
        yol = [("Ana sayfa", SITE)]
        if path.startswith("safahat/") and path != "safahat/index.html":
            yol.append(("Safahat", SITE + "safahat/"))
        if path.startswith("vaazlar/"):
            yol.append(("Vaazları", SITE + "vaazlar.html"))
        yol.append((ad, adres(path)))
        g = [{"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": a, "item": u} for i, (a, u) in enumerate(yol, 1)]}]
        if ek:
            g.append({"name": ad, "author": YAZAR, "inLanguage": "tr", "url": adres(path), **ek})
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False).replace("<", "\\u003c") + "</script>\n"


def yaz(path, title, description, body, scripts=(), root=None, ek=None):
    ad = title
    if path != "404.html":
        title, description = seo[path]["title"], seo[path]["description"]
    root = "../" * path.count("/") if root is None else root
    page = layout
    for k, v in dict(sidebar=sidebar(root, path), body=body, title=e(title), description=e(description),
                     scripts="".join(f'<script src="{root}{s}" defer></script>' for s in scripts), root=root,
                     canonical=e(adres(path)), site=e(SITE),
                     og="website" if path == "index.html" else "article", veri=(f'<meta name="google-site-verification" content="{GOOGLE}">\n' if GOOGLE and path == "index.html" else "") + yapisal(path, ad, ek)).items():
        page = page.replace("{{" + k + "}}", v)
    page = re.sub(r'href="((?:/|(?:\.\./)+)?(?:safahat/)?)index\.html', lambda m: f'href="{m[1] or "./"}', page)
    if "{{" in page:
        raise ValueError(f"unfilled field in {path}")
    (OUT / path).parent.mkdir(exist_ok=True)
    (OUT / path).write_text(page, "utf-8")
    yazilan.append(path)


def ic(baslik, giris, icerik=""):
    return f'<main class="ic"><h1>{e(baslik)}</h1><p class="on">{giris}</p>{icerik}</main>'


# Ana sayfa
home = (ROOT / "tools/home.html").read_text("utf-8")
for k, v in fields.items():
    home = home.replace("{{" + k + "}}", str(v))
yaz("index.html", "Mehmet Âkif Ersoy", "", home, ["script.js"])


# Safahat
def blok(b):
    def satir(l):
        t, n = l if isinstance(l, list) else (l, 0)
        cls = f' class="ic{1 if n < 12 else 2 if n < 30 else 3}"' if n > 2 else ""
        return f"<span{cls}>{e(t, quote=False)}</span>"
    if b["k"] == "ayrac":
        return '<div class="ayrac"></div>'
    if b["k"] in ("not", "tarih"):
        return f'<p class="{b["k"]}">' + "<br>".join(e(l if isinstance(l, str) else l[0], quote=False) for l in b["l"]) + "</p>"
    return f'<p class="dize{" epigraf" if b["k"] == "epigraf" else ""}">' + "".join(map(satir, b["l"])) + "</p>"


def siir(p, h="h2"):
    grup = f'<p class="grup">{e(p["group"])}</p>' if p.get("group") else ""
    return f'<article class="siir" id="{p["id"]}"><{h}>{e(p["title"])}</{h}>{grup}' + "".join(map(blok, p["blocks"])) + "</article>"


BOY = ('<div class="boy" role="group" aria-label="Yazı boyutu">Yazı boyutu <button type="button" data-boy="-0.1" aria-label="Küçült">−</button>'
       '<button type="button" data-boy="0.1" aria-label="Büyüt">+</button></div>')
raf, dizin = "", []
for n, b in enumerate(saf["books"], 1):
    k = kitaplar[n]
    dosya = f"{k['slug']}.html"
    dis = k.get("external", [])
    onceki, sonraki = saf["books"][n - 2] if n > 1 else None, saf["books"][n] if n < 7 else None
    icindekiler = "".join(f'<li><a href="#{p["id"]}">{e(p["title"])}</a></li>' for p in k["poems"])
    if dis:
        icindekiler += '<li><a href="#diger-siirler">Kitabın diğer şiirleri</a></li>'
    metin = "".join(map(siir, k["poems"]))
    if dis:
        metin += ('<section class="siir" id="diger-siirler"><h2>Kitabın diğer şiirleri</h2><p>Bu şiirler ilk kez 1933 baskısında veya '
                  'belirleyemediğimiz bir tarihte yayımlandı. Metinlerini Diyanet İşleri Başkanlığı\'nın Dijital Safahat sitesinde okuyabilirsiniz.</p><ul class="kayit">'
                  + "".join(f'<li><a href="{e(x["url"])}">{e(x["title"])}</a></li>' for x in dis) + "</ul></section>")
    gecis = (f'<a href="{SLUG[n - 1]}.html">Önceki: {e(onceki["title"])}</a>' if onceki else "<span></span>") + \
            (f'<a href="{SLUG[n + 1]}.html">Sonraki: {e(sonraki["title"])}</a>' if sonraki else '<a href="index.html">Safahat kataloğu</a>')
    yaz(f"safahat/{dosya}", b["title"], b["summary"],
        f'<main><header class="kitap-bas r{n}"><h1>{e(b["title"])}</h1><p>{e(b["summary"])}</p>'
        f'<p>Safahat\'ın {n}. kitabı. {b["year"]}, {b["poems"]} şiir, {sayi(b["lines"])} mısra.</p></header>'
        f'<div class="okuma"><details class="icindekiler" open><summary>İçindekiler</summary><ol>{icindekiler}</ol></details>'
        f'<div>{BOY}{metin}<nav class="sayfala" aria-label="Kitaplar arasında">{gecis}</nav>'
        f'<p class="kaynak-not">Metin: <a href="{e(k["source"])}">Dijital Safahat, Diyanet İşleri Başkanlığı</a></p></div></div></main>', ["safahat.js"],
        ek={"@type": "Book", "datePublished": str(b["year"]), "isPartOf": {"@type": "BookSeries", "name": "Safahat", "url": SITE + "safahat/"}})
    raf += (f'<section class="r{n}"><h2><a href="{dosya}">{e(b["title"])}</a></h2><p>{b["year"]}. {e(b["summary"])}</p><ol>'
            + "".join(f'<li><a href="{dosya}#{p["id"]}">{e(p["title"])}</a></li>' for p in k["poems"])
            + (f'<li><a href="{dosya}#diger-siirler">{len(dis)} şiir daha</a></li>' if dis else "") + "</ol></section>")
    dizin += [[b["title"], f'{dosya}#{p["id"]}', p["title"],
               [l if isinstance(l, str) else l[0] for z in p["blocks"] if z["k"] in ("kita", "epigraf") for l in z["l"]]]
              for p in k["poems"] if p["id"] != "canakkale-sehitlerine"]
yaz("safahat/index.html", "Safahat", "Mehmet Âkif Ersoy'un Safahat'ı: yedi kitabın kataloğu ve dizelerde arama.",
    ic("Safahat", "Yedi kitabın şiirleri, yayımlanış sırasıyla. Bir şiir seçin ya da dizelerde kelime arayın.",
       '<form class="ara" role="search"><label class="gizli" for="soru">Dizelerde ara</label><input id="soru" type="search" placeholder="Örneğin: ümid" autocomplete="off">'
       f'<button>Ara</button></form><p id="ara-durum" role="status"></p><ol class="sonuclar"></ol><p>En çok arananlar: <a href="canakkale-sehitlerine.html">Çanakkale Şehitlerine</a>, <a href="bulbul.html">Bülbül</a>, <a href="../istiklal-marsi.html">İstiklâl Marşı</a></p><div class="kitaplik">{raf}</div>'
       '<p class="kaynak-not">Metinlerin kaynağı: <a href="https://safahat.diyanet.gov.tr/">Dijital Safahat, Diyanet İşleri Başkanlığı</a></p>'), ["safahat.js"])
(OUT / "safahat/dizin.json").write_text(json.dumps(dizin, ensure_ascii=False, separators=(",", ":")), "utf-8")

# Tek başına aranan şiirler
def bul(no, kimlik):
    return next(p for p in kitaplar[no]["poems"] if p["id"] == kimlik)


for no, kimlik, gorsel, yil, giris in (
        (6, "canakkale-sehitlerine", "canakkale", "1924", "Âkif'in Çanakkale'de savaşanlar için yazdığı dizeler. Bağımsız bir şiir değil, Safahat'ın altıncı kitabı Âsım'ın bir bölümü; "
         "zamanla bu adla anılır oldu."),
        (7, "bulbul", "bulbul", "1921", "Millî Mücadele yıllarında yazılan şiir 1921'de Sebîlürreşâd'da yayımlandı, sonra Safahat'ın yedinci kitabı Gölgeler'e girdi.")):
    p = bul(no, kimlik)
    kitap = saf["books"][no - 1]
    yaz(f"safahat/{kimlik}.html", p["title"], giris,
        f'<main class="ic"><h1>{e(p["title"])}</h1><p class="on">{e(giris, quote=False)}</p>{BOY}<article class="siir tek">' + "".join(map(blok, p["blocks"]))
        + f'</article><h2>Dergideki ilk hâli</h2>{figure(gorsel, "vaaz-belge")}<p><a href="{SLUG[no]}.html">{e(kitap["title"])} kitabının tamamını okuyun</a></p>'
        f'<p class="kaynak-not">Metin: <a href="{e(p["source"])}">Dijital Safahat, Diyanet İşleri Başkanlığı</a></p></main>', ["safahat.js"],
        ek={"@type": "CreativeWork", "genre": "Şiir", "datePublished": yil, "isPartOf": {"@type": "Book", "name": kitap["title"], "url": f"{SITE}safahat/{SLUG[no]}.html"}})

m = kitaplar[0]["poems"][0]
satirlar = lambda r: '<dl class="dizi">' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in r) + "</dl>"
yaz("istiklal-marsi.html", "İstiklâl Marşı", "",
    '<main class="ic">' + BOY + siir(m, "h1")
    + '<h2 id="bilgi">İstiklâl Marşı\'nı kim, ne zaman yazdı?</h2>'
    + satirlar([("Şairi", '<a href="index.html">Mehmet Âkif Ersoy</a>'), ("Yazılışı", "Şubat 1921, Ankara"), ("İlk yayımı", "17 Şubat 1921, Sebîlürreşâd ve Hâkimiyet-i Milliye"),
                ("Kabulü", "12 Mart 1921, Türkiye Büyük Millet Meclisi"), ("Bestesi", "Osman Zeki Üngör, 1930'dan beri"),
                ("Uzunluğu", f'{anthem["facts"]["stanzas"]} kıta, {anthem["facts"]["lines"]} mısra'), ("Ölçüsü", "Aruz"), ("İthafı", "Kahraman Ordumuza")])
    + '<p class="metin">Âkif marşı kendisine değil millete ait gördüğü için Safahat\'a almadı.</p>'
    + '<h2 id="tarihce">İstiklâl Marşı\'nın tarihçesi</h2>' + satirlar([(tarih(s["date"]), e(s["text"], quote=False)) for s in anthem["steps"]])
    + '<p><a href="belgeler.html">Dönemin gazetelerini ve Meclis tutanağını görün</a></p><p><a href="ses-video.html">Marşı enstrümantal dinleyin</a></p>'
    + f'<p class="kaynak-not">Metin: <a href="{e(m["source"])}">Dijital Safahat, Diyanet İşleri Başkanlığı</a>. Bilgiler: ' + ", ".join(
        f'<a href="{e(sources[k]["url"])}">{e(sources[k]["title"], quote=False)}</a>' for k in anthem["sources"]) + "</p></main>", ["safahat.js"],
    ek={"@type": "CreativeWork", "genre": "Millî marş", "datePublished": "1921-02-17", "alternateName": "İstiklal Marşı"})

# Arşiv ve kaynakça
belgeler = [i for i, x in media.items() if x.get("web") and "width" in x and x["height"] > x["width"] * 1.2 and "foto" not in x]
yaz("belgeler.html", "Belgeler", "Mehmet Âkif Ersoy ve İstiklâl Marşı ile ilgili dönem belgeleri.",
    ic("Belgeler", "Dönemin gazete ve dergi sayfaları, Meclis tutanağı ve nota kapakları. Büyütmek için bir belgeye dokunun.",
       '<h2>Koleksiyon</h2><div class="galeri">' + "".join(map(figure, belgeler)) + "</div>"))
sayfa_foto = [i for p in sayfalar.values() for x in p["body"] if isinstance(x, dict) for i in x.get("foto", [])]
used += [i for i in sayfa_foto if i not in used]
TUR = [("ansiklopedi", "Ansiklopedi maddeleri"), ("resmî yayın", "Resmî yayınlar"), ("akademik", "Akademik makaleler"),
       ("kitap", "Kitaplar"), ("görsel arşivi", "Görsel arşivi"), ("ikincil", "Diğer")]
if not {s["type"] for s in sources.values()} <= {t for t, _ in TUR}:
    raise ValueError("sources.json: unknown type")
yaz("kaynakca.html", "Kaynakça", "Bu sitede kullanılan kaynaklar ve görsel künyeleri.",
    ic("Kaynakça", "Sitedeki bilgilerin dayandığı kaynaklar ve görsellerin künyeleri.",
       "".join(f'<h2>{ad}</h2><ul class="kayit">' + "".join(f'<li><a href="{e(s["url"])}">{e(s["title"])}</a></li>' for s in sources.values() if s["type"] == t) + "</ul>" for t, ad in TUR)
       + '<h2 id="kunyeler">Görsel ve ses künyeleri</h2><ul class="kayit">'
       + "".join(f'<li><a href="{e(media[i]["page"])}">{e(media[i]["caption"])}</a>. {e(media[i]["author"])}, {e(media[i]["license"])}</li>' for i in used)
       + "<li>Açılıştaki portre: Mehmet Âkif Ersoy, arka planı kaldırılmıştır</li><li>Harita: Natural Earth, kamu malı</li>"
         "<li>Yazı tipleri: Brygada 1918 ve Instrument Sans, SIL Open Font License</li></ul>"))

# Vaazlar: tam metinler
vaazlar = load("vaazlar")
for v in vaazlar:
    metin, icindekiler = "", ""
    for n, z in enumerate(v["blocks"]):
        if z.get("ad"):
            icindekiler += f'<li><a href="#p{n}">{e(z["ad"], quote=False)}</a></li>'
            metin += f'<div class="siir" id="p{n}">' if "siir" not in metin else f'</div><div class="siir" id="p{n}">'
        metin += blok(z) if z["k"] == "kita" else f'<p class="duz">{e(z["l"][0], quote=False)}</p>'
    yaz(f"vaazlar/{v['id']}.html", v["title"], v["lead"],
        f'<main><header class="kitap-bas r2"><h1>{e(v["title"])}</h1><p>{e(v["lead"], quote=False)}</p><p>{e(v["place"])}, {tarih(v["date"])}</p></header>'
        f'<div class="okuma"><details class="icindekiler" open><summary>Bu metinde</summary><ol>{icindekiler}</ol></details>'
        f'<div>{BOY}<p class="uyari">{e(v["note"], quote=False)}</p><div class="siir-ust">{metin}</div></div>{figure(v["media"], "vaaz-belge")}'
        f'<p class="kaynak-not">Metin: <a href="{e(v["source"])}">Vikikaynak</a>. Dayanağı, TBMM Basımevi\'nin 2021 tarihli belge kitabındaki Sebîlürreşâd sayfalarıdır. {e(v["check"], quote=False)} '
        '“Bu metinde” listesindeki başlıklar bize aittir.</p><p><a href="../vaazlar.html">Bütün vaazlar</a></p></div></div></main>', ["safahat.js"])


LISANS = {"CC BY 2.0": "https://creativecommons.org/licenses/by/2.0/", "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0/",
          "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/", "CC0": "https://creativecommons.org/publicdomain/zero/1.0/",
          "Public domain": None}


def foto(mid):
    m, f = media[mid], media[mid]["foto"]
    lisans = LISANS[m["license"]]
    ad = m["license"] if lisans else "Kamu malı"
    satir = [("Kayıt no", e(f["no"])), ("Tarih", tarih(m["date"]) if m["date"][0].isdigit() else "Kayıtta yok"), ("Yer", e(f["yer"], quote=False)),
             ("Yayın" if mid in ("sirat-baslik", "sebil-baslik") else "Fotoğraf", e(m["author"], quote=False)),
             ("Hak", f'<a href="{lisans}">{ad}</a>' if lisans else ad), ("Kaynak", f'<a href="{e(m["page"])}">Wikimedia Commons</a>')]
    return (f'<figure class="fig" id="{f["no"].lower()}"><a href="{e(m["page"])}" data-zoom="{e(m["web"])}"><img src="{e(m["web"])}" width="{m["width"]}" height="{m["height"]}"'
            f' loading="lazy" alt="{e(m["alt"])}"></a><figcaption><h3>{e(m["caption"], quote=False)}</h3><p>{e(f["metin"], quote=False)}</p><details><summary>Künye</summary><dl>'
            + "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in satir) + "</dl></details></figcaption></figure>")


# content/pages.json: "body" doldurulunca "Yakında" etiketi kalkar
def parca(x):
    if isinstance(x, str):
        return f'<p class="metin">{e(x, quote=False)}</p>'
    if "h" in x:
        return f'<h2>{e(x["h"], quote=False)}</h2>'
    if "atla" in x:
        return ""
    if "foto" in x:
        return f'<h2 id="{x["id"]}">{e(x["ad"], quote=False)}</h2>' + (f'<div class="album{" dort" if len(x["foto"]) == 4 else ""}">' + "".join(map(foto, x["foto"])) + "</div>" if x["foto"] else "")
    if "eposta" in x:
        return f'<p class="eposta"><a href="mailto:{e(EPOSTA)}">{e(EPOSTA).replace("@", "<wbr>@")}</a></p>'
    if "vaaz" in x:
        return '<div class="vaaz-kart">' + "".join(
            f'<a href="vaazlar/{v["id"]}.html"><b>{e(v["title"])}</b><span>{e(v["place"])}, {tarih(v["date"])}</span><span>{e(v["lead"], quote=False)}</span></a>' for v in vaazlar) + "</div>"
    if "eserler" in x:
        x = {"kayit": [dict(b=p["title"], t=(p.get("author", "") + ", " if p.get("author") else "") + p["kind"] + f". Eski takvimle {p['year_as_printed']}")
                       for p in works["prose_and_translations"]["items"] if "check" not in p]}
    if "ses" in x:
        return f'<audio controls preload="none" src="{e(media["ses-ungor"]["web"])}" aria-label="İstiklâl Marşı, enstrümantal"></audio>'
    return '<dl class="dizi">' + "".join(
        f'<div><dt>{e(r["b"], quote=False)}</dt><dd>' + (f'<a href="{e(r["u"])}">{e(r["t"], quote=False)}</a>' if r.get("u") else e(r["t"], quote=False))
        + (f' <a class="yazin" href="mailto:{e(EPOSTA)}?subject={quote(r["konu"])}" aria-label="{e(r["b"])} için e-posta yazın">E-posta yazın</a>' if r.get("konu") else "") + "</dd></div>"
        for r in x["kayit"]) + "</dl>"


for p in sayfalar.values():
    if p["body"]:
        icerik = "".join(map(parca, p["body"]))
        if {"atla": True} in p["body"]:
            icerik = '<nav class="alt-menu" aria-label="Fotoğraf bölümleri"><ul>' + "".join(
                f'<li><a href="#{x["id"]}">{e(x["ad"], quote=False)}</a></li>' for x in p["body"] if isinstance(x, dict) and "foto" in x) + "</ul></nav>" + icerik
        if p["sources"]:
            icerik += '<h2>Kaynaklar</h2><ul class="kayit">' + "".join(
            f'<li><a href="{e(sources[s]["url"])}">{e(sources[s]["title"])}</a></li>' for s in p["sources"]) + "</ul>"
    else:
        icerik = ('<div class="hazir"><h3>Bu bölüm hazırlanıyor</h3><ul>' + "".join(f"<li>{e(x)}</li>" for x in p["plan"])
                  + '</ul><a href="safahat/index.html">Bu arada Safahat\'ı okuyun</a></div>')
    yaz(f"{p['id']}.html", p["title"], p["intro"], ic(p["title"], e(p["intro"], quote=False), icerik))
yaz("404.html", "Sayfa bulunamadı | Mehmet Âkif Ersoy", "Aradığınız sayfa bulunamadı.",
    ic("Sayfa bulunamadı", "Adres değişmiş ya da yanlış yazılmış olabilir. Soldaki menüden devam edebilirsiniz."), root=urlsplit(SITE).path)

# Kitap renkleri ve kalınlıkları: satır içi stil kullanmamak için stil dosyasına yazılır
css = (ROOT / "styles.css").read_text("utf-8") + "\n/* build_site.py */\n"
for s in saf["books"]:
    n = s["no"]
    css += (f".raf li:nth-child({n}){{--w:{int(s['lines'])}}}.r{n}{{--r:{RENK[n]}{';--y:#10262e' if n == 4 else ''}}}"
            f".kitaplar .m{n}{{--r:{MENU_RENK[n]}}}\n")
(OUT / "styles.css").write_text(css, "utf-8")

if set(seo) != set(yazilan) - {"404.html"}:
    raise ValueError(f"seo.json does not match the pages: {set(seo) ^ (set(yazilan) - {'404.html'})}")
acik = [p for p in yazilan if p != "404.html"]
(OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n", "utf-8")
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                 + "".join(f"<url><loc>{e(adres(p))}</loc></url>" for p in acik) + "</urlset>\n", "utf-8")
(OUT / ".well-known").mkdir()
(OUT / ".well-known/security.txt").write_text(
    "Contact: https://github.com/zeromanreal/mehmet-akif-ersoy/security/advisories/new\n"
    f"Expires: {site['security_txt_expires']}\nPreferred-Languages: tr, en\nCanonical: {SITE}.well-known/security.txt\n", "utf-8")
print(f"OK: {len(yazilan)} pages, {sum(len(k['poems']) for k in kitaplar.values())} poems, {len(vaazlar)} sermons, {len(used)} media")
