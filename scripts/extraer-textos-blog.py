#!/usr/bin/env python3
"""Extrae del español los textos a traducir (13 artículos, 2 políticas) a traducciones/origen/*.json.
Solo lee public_html; no modifica nada. Uso: /usr/bin/python3 scripts/extraer-textos-blog.py"""
import glob, html, json, os, re

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PUB = os.path.join(BASE, "public_html")
OUT = os.path.join(BASE, "traducciones", "origen")
os.makedirs(OUT, exist_ok=True)


def meta(s, name):
    m = re.search(rf'<meta name="{name}" content="([^"]*)"', s)
    return html.unescape(m.group(1)) if m else ""


for f in sorted(glob.glob(f"{PUB}/blog/*/index.html")):
    slug = f.split("/")[-2]
    s = open(f, encoding="utf-8").read()
    d = {
        "tipo": "articulo",
        "slug": slug,
        "title": html.unescape(re.search(r"<title>([^<]*)", s).group(1)),
        "description": meta(s, "description"),
        "h1": html.unescape(re.search(r'<h1 class="display" lang="es">(.*?)</h1>', s, re.S).group(1)),
        "fecha": re.search(r'<time datetime="([^"]+)"', s).group(1),
        "categoria": re.search(r'<p class="eyebrow" data-i18n="blog\.cat\.([^"]+)"', s).group(1),
        "article_html": re.search(r'<article class="prose" lang="es">(.*?)</article>', s, re.S).group(1).strip(),
    }
    json.dump(d, open(f"{OUT}/{slug}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

for slug, carpeta in (("politica-de-privacidad", "politica-de-privacidad"), ("politicas-de-viaje", "politicas-de-viaje")):
    s = open(f"{PUB}/{carpeta}/index.html", encoding="utf-8").read()
    toc = re.search(r'<nav class="toc".*?</nav>', s, re.S).group(0)
    labels = re.findall(r'<a href="(#[^"]+)" lang="es">([^<]*)</a>', toc)
    doc = re.search(r'<div class="doc">(.*)</div></div></section></main>', s, re.S).group(1)
    doc = re.sub(r'<p class="note" data-i18n="legal\.esOnly"></p>', "", doc)
    d = {
        "tipo": "politica",
        "slug": slug,
        "title": html.unescape(re.search(r"<title>([^<]*)", s).group(1)),
        "description": meta(s, "description"),
        "toc": [[a, html.unescape(b)] for a, b in labels],
        "doc_html": doc.strip(),
    }
    json.dump(d, open(f"{OUT}/{slug}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(glob.glob(f"{OUT}/*.json")), "archivos en", OUT)
