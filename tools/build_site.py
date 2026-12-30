"""Build index.html from content/*.json. Run: python3 tools/build_site.py

The opening shows assets/portre.jpg (or .png/.webp). Without the file, the page uses a layout with no portrait.
"""
import html
import json
import math
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
load = lambda n: json.loads((ROOT / "content" / f"{n}.json").read_text("utf-8"))
e = html.escape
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
# Dosya yoksa sayfa portresiz düzene geçer; böylece assets/portre.jpg sonradan eklenebilir.
portre = next((p.name for x in ("jpg", "png", "webp") if (p := ROOT / f"assets/portre.{x}").exists()), None)
portrait = (f'<img class="portre" src="assets/{portre or "portre.jpg"}" alt="Mehmet Âkif Ersoy\'un portresi" '
            "onerror=\"this.closest('header').classList.add('portresiz');this.remove()\">")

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
books = "".join(
    f'<li style="--w:{b["lines"]}"><button type="button" class="sirt s{b["no"]}" aria-pressed="{"true" if b["no"] == 1 else "false"}" '
    f'data-t="{e(b["title"])}" data-y="{b["year"]}" data-p="{b["poems"]}" data-l="{sayi(b["lines"])}" data-s="{e(b["summary"])}">'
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
    verse=verse, portrait=portrait, life=life, life_nav=life_nav, steps=steps,
    fig_oda=figure("birinci-meclis"), fig_cagatay=figure("beste-cagatay"), fig_ungor=figure("beste-ungor"),
    audio=e(media["ses-ungor"]["web"]), books=books, b_title=b1["title"], b_year=b1["year"], b_poems=b1["poems"],
    b_lines=sayi(b1["lines"]), b_text=b1["summary"], total_lines=sayi(saf["total_lines"]), total_poems=saf["total_poems"],
    prose=prose, fig_canakkale=figure("canakkale"), fig_bulbul=figure("bulbul"), land=land, arcs=arcs, dots=dots, stops=stops,
    fig_ev=figure("misir-apartmani"), fig_ankara=figure("ankara-ev"), fig_kabir=figure("kabir"))
fields["sources"] = "".join(f'<li><a href="{e(s["url"])}">{e(s["title"])}</a></li>' for s in sources.values())
fields["credits"] = "".join(
    f'<li><a href="{e(media[i]["page"])}">{e(media[i]["caption"])}</a>. {e(media[i]["author"])}, {e(media[i]["license"])}</li>'
    for i in used)
page = (ROOT / "tools/template.html").read_text("utf-8")
for k, v in fields.items():
    page = page.replace("{{" + k + "}}", str(v))
assert "{{" not in page, "unfilled field in template"
(ROOT / "index.html").write_text(page, "utf-8")
print(f"OK: index.html, {len(page) // 1024} KB, {len(used)} media, portrait: {'yes' if portre else 'no'}")
