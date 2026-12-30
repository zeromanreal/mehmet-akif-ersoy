"""Validate content/*.json and write content/KATALOG.md. Run: python3 tools/build_catalog.py"""
import json
import pathlib
import sys

C = pathlib.Path(__file__).resolve().parent.parent / "content"
load = lambda n: json.loads((C / f"{n}.json").read_text("utf-8"))
src, media, tl, works, anthem, places, qs = map(
    load, ["sources", "media", "timeline", "works", "anthem", "places", "open-questions"])
sid, mid, errors = {s["id"] for s in src}, {m["id"] for m in media}, []


def check(where, item):
    if not item.get("sources"):
        errors.append(f"{where}: no source")
    errors.extend(f"{where}: unknown source {s}" for s in item.get("sources", []) if s not in sid)
    errors.extend(f"{where}: unknown media {m}" for m in item.get("media", []) if m not in mid)


for name, rows, key in [("timeline", tl, "title"), ("anthem", anthem["steps"], "date"),
                        ("places", places, "name"), ("questions", qs, "topic")]:
    for r in rows:
        check(f"{name}/{r[key]}", r)
for k in ("safahat", "prose_and_translations"):
    check(k, works[k])
if len(sid) != len(src) or len(mid) != len(media):
    errors.append("duplicate id")
if [t["date"] for t in tl] != sorted(t["date"] for t in tl):
    errors.append("timeline out of order")
s = works["safahat"]
for total, field in (("total_poems", "poems"), ("total_lines", "lines")):
    if s[total] != sum(b[field] for b in s["books"]):
        errors.append(f"safahat {total} does not match its books")
errors.extend(f"media/{m['id']}: missing licence or author" for m in media if not (m["license"] and m["author"]))
if errors:
    sys.exit("\n".join(errors))

refs = lambda r: ", ".join(r["sources"])
o = ["# Mehmet Akif Ersoy: Kaynak ve Görsel Kataloğu", "",
     "Bu dosya `tools/build_catalog.py` ile üretilir; değişiklikler JSON dosyalarında yapılır.", "",
     "## Görseller, belgeler ve sesler", "",
     "“kontrol”: kullanmadan önce hak veya künye bilgisi doğrulanmalı. CC BY ve CC BY-SA dosyalarında yazar ve lisans sitede gösterilmelidir.", "",
     "| Dosya | Kullanım | Tarih | Boyut | Yazar | Lisans | Durum |", "|---|---|---|---|---|---|---|"]
for m in media:
    st = m["rights"] + (f": {m['note']}" if m["note"] else "")
    o.append(f"| [{m['caption']}]({m['page']}) | {m['use']} | {m['date']} | {m['size']} | {m['author']} | {m['license']} | {st} |")
o += ["", "## Zaman çizelgesi", "", "| Tarih | Olay | Yer | Metin | Kaynak |", "|---|---|---|---|---|"]
o += [f"| {t['date']} | {t['title']} | {t['place']} | {t['text']} | {refs(t)} |" for t in tl]
o += ["", "## Safahat", "", "| No | Kitap | Yıl | Şiir | Mısra | İçerik |", "|---|---|---|---|---|---|"]
o += [f"| {b['no']} | {b['title']} | {b['year']} | {b['poems']} | {b['lines']} | {b['summary']} |" for b in s["books"]]
o += [f"| | **Toplam** | | {s['total_poems']} | {s['total_lines']} | |", "", f"Kaynak: {refs(s)}", "",
      "## İstiklâl Marşı'nın hikâyesi", "", "| Tarih | Olay | Kaynak |", "|---|---|---|"]
o += [f"| {t['date']} | {t['text']} | {refs(t)} |" for t in anthem["steps"]]
o += ["", "## Mekânlar", "", "| Yer | Şehir | Önemi | Kaynak |", "|---|---|---|---|"]
o += [f"| {p['name']} | {p['city']} | {p['text']} | {refs(p)} |" for p in places]
o += ["", "## Çelişkiler ve açık sorular", "", "| Konu | Bulgu | Karar | Kaynak |", "|---|---|---|---|"]
o += [f"| {q['topic']} | {q['finding']} | {q['decision']} | {refs(q)} |" for q in qs]
o += ["", "## Kaynaklar", ""] + [f"- `{x['id']}` ({x['type']}): [{x['title']}]({x['url']})" for x in src]
(C / "KATALOG.md").write_text("\n".join(o) + "\n", "utf-8")
print(f"OK: {len(media)} media, {len(tl)} events, {len(places)} places, {len(src)} sources")
