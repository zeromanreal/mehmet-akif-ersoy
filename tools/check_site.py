"""Security and link checks on the built site. Run after build_site.py: python3 tools/check_site.py"""
import datetime
import json
import pathlib
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

OUT = pathlib.Path(__file__).resolve().parent.parent / "_site"
MEDIA_HOSTS = {"thumb.wikimedia.org", "upload.wikimedia.org"}
EMAIL = json.loads((OUT.parent / "content/site.json").read_text("utf-8"))["email"]
SUFFIXES = {".html", ".css", ".js", ".json", ".webp", ".jpg", ".woff2", ".txt", ".xml", ".svg", ".png", ".ico"}
CSP_REQUIRED = {"default-src 'none'", "script-src 'self'", "style-src 'self'", "base-uri 'none'", "form-action 'self'",
                "require-trusted-types-for 'script'"}
SINKS = re.compile(r"innerHTML|outerHTML|insertAdjacentHTML|document\.write|\beval\(|new Function|javascript:")
errors, pages = [], {}


class Page(HTMLParser):
    def __init__(self, name):
        super().__init__()
        self.name, self.ids, self.links, self.csp, self.inline, self.seen = name, [], [], None, False, False
        self.data, self.title, self.desc, self.canonical, self.h1, self.tag = None, "", "", "", 0, ""

    def err(self, msg):
        errors.append(f"{self.name}:{self.getpos()[0]}: {msg}")

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tag = tag
        if tag == "h1":
            self.h1 += 1
        if tag == "meta" and a.get("name") == "description":
            self.desc = a["content"]
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical = a["href"]
        if tag == "script" and a == {"type": "application/ld+json"}:
            self.data = ""  # data block: browsers do not run it
            return
        if tag == "meta" and a.get("http-equiv", "").lower() == "content-security-policy":
            self.csp = a["content"]
            if self.seen:
                self.err("CSP must come before scripts and styles")
        if tag in ("script", "link"):
            self.seen = True
        if tag in ("iframe", "object", "embed", "base", "style"):
            self.err(f"<{tag}> is not allowed")
        for k in a:
            if k.startswith("on") or k in ("style", "srcdoc"):
                self.err(f"inline {k} attribute")
        if tag == "script":
            self.inline = True
            if not a.get("src") or urlsplit(a["src"]).netloc:
                self.err("scripts must be local files")
        if tag == "link" and a.get("rel") == "stylesheet" and urlsplit(a["href"]).netloc:
            self.err("stylesheets must be local files")
        if tag == "a" and a.get("target") == "_blank" and "noopener" not in (a.get("rel") or ""):
            self.err("target=_blank without noopener")
        if a.get("id"):
            self.ids.append(a["id"])
        for k in ("href", "src", "srcset", "data-zoom", "data-h", "action"):
            if a.get(k):
                u = urlsplit(a[k])
                if u.scheme == "mailto" and tag == "a" and u.path == EMAIL and re.fullmatch(r"(subject=[^&]+)?", u.query):
                    continue
                if u.scheme or u.netloc:
                    if u.scheme != "https":
                        self.err(f"link is not https: {a[k][:80]}")
                    if (k in ("src", "srcset", "data-zoom")) and u.hostname not in MEDIA_HOSTS:
                        self.err(f"resource host not allowed: {u.hostname}")
                else:
                    self.links.append(a[k])

    def handle_endtag(self, tag):
        self.tag = ""
        if tag == "script":
            self.inline = False
            if self.data is not None:
                try:
                    json.loads(self.data)
                except ValueError as x:
                    self.err(f"structured data is not valid JSON: {x}")
                self.data = None

    def handle_data(self, data):
        if self.data is not None:
            self.data += data
        if self.tag == "title":
            self.title += data
        if self.inline and data.strip():
            self.err("inline script")


for f in sorted(p for p in OUT.rglob("*") if p.is_file()):
    rel = f.relative_to(OUT).as_posix()
    if f.is_symlink() or f.suffix not in SUFFIXES or (rel.startswith(".") and rel != ".well-known/security.txt"):
        errors.append(f"unexpected file: {rel}")
    if f.suffix == ".js" and SINKS.search(f.read_text("utf-8")):
        errors.append(f"{rel}: unsafe DOM or code sink")
    if f.suffix == ".css" and re.search(r"@import|url\((?!assets/)", f.read_text("utf-8")):
        errors.append(f"{rel}: external resource in stylesheet")
    if f.suffix == ".html":
        pages[rel] = p = Page(rel)
        p.feed(f.read_text("utf-8"))
        if not p.csp or not CSP_REQUIRED <= {d.strip() for d in p.csp.split(";")} or "unsafe" in p.csp:
            errors.append(f"{rel}: CSP missing or weakened")
        if len(p.ids) != len(set(p.ids)):
            errors.append(f"{rel}: duplicate id")
if "index.html" not in pages:
    errors.append("index.html is missing")
for rel, p in pages.items():
    if rel == "404.html":
        continue  # its links start at the site address
    for link in p.links:
        path, _, anchor = link.partition("#")
        target = (OUT / rel).parent / unquote(path) if path else OUT / rel
        target = target.resolve()
        if path.endswith("/"):
            target /= "index.html"
        if not target.is_relative_to(OUT) or not target.is_file():
            errors.append(f"{rel}: broken link {link}")
        elif anchor and unquote(anchor) not in pages[target.relative_to(OUT).as_posix()].ids:
            errors.append(f"{rel}: broken anchor {link}")
seen = {}
sitemap = (OUT / "sitemap.xml").read_text("utf-8")
for rel, p in pages.items():
    if rel == "404.html":
        continue
    if not 15 <= len(p.title) <= 65 or not 70 <= len(p.desc) <= 165:
        errors.append(f"{rel}: title ({len(p.title)}) or description ({len(p.desc)}) length")
    if p.h1 != 1:
        errors.append(f"{rel}: {p.h1} h1 headings")
    if f"<loc>{p.canonical}</loc>" not in sitemap:
        errors.append(f"{rel}: canonical address is not in the sitemap")
    for text in (p.title, p.desc):
        if text in seen:
            errors.append(f"{rel}: same title or description as {seen[text]}")
        seen[text] = rel
expires = re.search(r"^Expires: (\S+)$", (OUT / ".well-known/security.txt").read_text("utf-8"), re.M)
if datetime.datetime.fromisoformat(expires[1].replace("Z", "+00:00")) < datetime.datetime.now(datetime.timezone.utc):
    errors.append("security.txt has expired: update security_txt_expires in content/site.json")
if errors:
    sys.exit("\n".join(errors[:60]) + f"\n{len(errors)} problem(s)")
print(f"OK: {len(pages)} pages, {sum(len(p.links) for p in pages.values())} internal links")
