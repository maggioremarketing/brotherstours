#!/usr/bin/env python3
"""SEO tecnico aditivo e idempotente sobre public_html/.

1. Titulos >60 caracteres: quita el sufijo " | Brothers Tours" (la marca sigue en og:site_name).
2. <meta name="robots"> con max-image-preview:large en las paginas indexables.
3. alt vacio/ausente en la imagen de portada de los articulos de Bodegas RE.
4. sitemap.xml: <lastmod> real (fecha del ultimo commit que toco cada pagina) e <image:image>
   de las paginas de tour (imagenes de su JSON-LD TouristTrip).
Ejecutar DESPUES de generar-blog-traducido.py (que reescribe el sitemap).
"""
import glob, json, re, subprocess, sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
PUB = ROOT / "public_html"
SITE = "https://brotherstours.cl"
ROBOTS = '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">'
cambios = {"titulos": 0, "robots": 0, "alt": 0}

def leer(p): return p.read_text(encoding="utf8")
def escribir(p, t):
    if leer(p) != t: p.write_text(t, encoding="utf8")

# ---------- 1-3. paginas ----------
for f in sorted(PUB.glob("**/index.html")) + [PUB / "index.html"]:
    h = leer(f); o = h
    m = re.search(r"<title>(.*?)</title>", h, re.S)
    if m and len(m.group(1)) > 60:
        t = m.group(1)
        nuevo = re.sub(r"\s*[|·]\s*Brothers Tours$", "", t)
        if t == "Tours desde Santiago de Chile | Agencia de Turismo Brothers Tours":
            nuevo = "Tours desde Santiago de Chile | Brothers Tours"
        if nuevo != t and len(nuevo) >= 30:
            h = h.replace(f"<title>{t}</title>", f"<title>{nuevo}</title>", 1); cambios["titulos"] += 1
    if 'name="robots"' not in h and 'rel="canonical"' in h:
        h = h.replace('<link rel="canonical"', ROBOTS + '\n<link rel="canonical"', 1); cambios["robots"] += 1
    if "bodegas-re" in str(f) or "bodegas-re" in str(f.parent):
        h2 = re.sub(r"<img(?![^>]*\balt=)([^>]*)>", r'<img alt="Bodegas RE, Valle de Casablanca"\1>', h)
        if h2 != h: h = h2; cambios["alt"] += 1
    if h != o: escribir(f, h)

# ---------- 4. sitemap ----------
sm = PUB / "sitemap.xml"
x = leer(sm)
if "xmlns:image" not in x:
    x = x.replace('xmlns:xhtml="http://www.w3.org/1999/xhtml"',
                  'xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1"', 1)

def ruta_archivo(loc):
    p = loc.replace(SITE, "").strip("/")
    return PUB / p / "index.html" if p else PUB / "index.html"

def fecha_git(archivo):
    r = subprocess.run(["git", "log", "-1", "--format=%cs", "--", str(archivo)], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip() or "2026-12-22"

def imagenes(archivo):
    if not archivo.exists(): return []
    for blob in re.findall(r'<script type="application/ld\+json">(.*?)</script>', leer(archivo), re.S):
        try: j = json.loads(blob)
        except Exception: continue
        for it in (j.get("@graph", [j]) if isinstance(j, dict) else j):
            if it.get("@type") == "TouristTrip":
                im = it.get("image", [])
                return [im] if isinstance(im, str) else list(im)
    return []

def rehacer(m):
    bloque = m.group(0)
    loc = re.search(r"<loc>(.*?)</loc>", bloque).group(1)
    arch = ruta_archivo(loc)
    bloque = re.sub(r"<lastmod>.*?</lastmod>", f"<lastmod>{fecha_git(arch)}</lastmod>", bloque)
    bloque = re.sub(r"<image:image>.*?</image:image>", "", bloque)
    imgs = "".join(f"<image:image><image:loc>{escape(i)}</image:loc></image:image>" for i in imagenes(arch) if i.endswith((".webp", ".jpg", ".png")) and "/video/" not in i)
    return bloque.replace("</url>", imgs + "</url>")

x2 = re.sub(r"<url>.*?</url>", rehacer, x, flags=re.S)
escribir(sm, x2)
print("aplicar-seo:", cambios, "| sitemap URLs:", x2.count("<url>"), "| con imagen:", x2.count("<image:image>"))
