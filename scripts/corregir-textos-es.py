#!/usr/bin/env python3
"""Correcciones de errores evidentes en los textos del blog (es) y su traducción. Se puede volver a correr.

1. Termas de Colina: el texto nombraba a "Viva Pacífico" (otro operador) en vez de Brothers Tours.
2. "chunchungos" -> "chungungos" (artículo de Zapallar) y "Brotherstours" -> "Brothers Tours" (artículo 2026).
3. Artículo de la flora: el cuerpo en español traía pegadas una versión en inglés y otra en portugués
   (ahora hay páginas propias en cada idioma) y su meta description era un párrafo cortado a mitad de frase.
4. Índice del blog en español: los extractos estaban cortados a mitad de palabra; pasan a ser la meta description del artículo.
No toca cifras ni afirmaciones: lo no verificable se informa aparte.
Uso: /usr/bin/python3 scripts/corregir-textos-es.py  (luego extraer-textos-blog.py y generar-blog-traducido.py)
"""
import glob, html, json, os, re

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PUB = os.path.join(BASE, "public_html")


def editar(path, fn):
    s = open(path, encoding="utf-8").read()
    n = fn(s)
    if n != s:
        open(path, "w", encoding="utf-8").write(n)
        return 1
    return 0


cambios = 0
# 1. Viva Pacífico (es, en, pt)
def viva(s):
    s = s.replace("Vive la experiencia Viva Pacífico", "Vive la experiencia Brothers Tours")
    s = s.replace("Live the Viva Pacífico experience", "Live the Brothers Tours experience")
    s = s.replace("Viva a experiência Viva Pacífico", "Viva a experiência Brothers Tours")
    return s.replace("Viva Pacífico", "Brothers Tours")
cambios += editar(f"{PUB}/blog/tour-termas-de-colina-cajon-del-maipo/index.html", viva)
for l in ("en", "pt"):
    cambios += editar(f"{BASE}/traducciones/{l}/tour-termas-de-colina-cajon-del-maipo.json", viva)
    for p in glob.glob(f"{PUB}/{l}/blog/*/index.html"):
        cambios += editar(p, viva)

# 2. ortografía
cambios += editar(f"{PUB}/blog/tour-zapallar-papudo-pinguinos-cabalgata/index.html", lambda s: s.replace("chunchungos", "chungungos"))
cambios += editar(f"{PUB}/blog/turismo-chile-2026-experiencias-unicas/index.html", lambda s: s.replace("Brotherstours", "Brothers Tours"))

# 3. artículo de la flora
FLORA = "mas-alla-del-mar-los-colores-y-la-flora-de-nuestra-costa"
DESC = "Descubre los colores y la flora de la costa chilena en el tour Zapallar – Papudo de Brothers Tours: senderos, dunas y plantas nativas junto al Pacífico."
def flora(s):
    s = re.sub(r"<hr />.*?(</article>)", r"\1", s, count=1, flags=re.S)
    desc = html.escape(DESC)
    s = re.sub(r'(<meta name="description" content=")[^"]*"', rf'\g<1>{desc}"', s, 1)
    s = re.sub(r'(<meta property="og:description" content=")[^"]*"', rf'\g<1>{desc}"', s, 1)
    s = re.sub(r'("description":")[^"]*"', lambda m: m.group(1) + DESC + '"', s, 1)
    return s
cambios += editar(f"{PUB}/blog/{FLORA}/index.html", flora)

# 4. extractos del índice en español = meta description del artículo
def extractos(s):
    def li(m):
        item = m.group(0)
        ms = re.search(r'href="/blog/([^/]+)/"', item)
        if not ms:
            return item
        a = open(f"{PUB}/blog/{ms.group(1)}/index.html", encoding="utf-8").read()
        d = re.search(r'<meta name="description" content="([^"]*)"', a).group(1)
        return re.sub(r'(<p class="excerpt" lang="es">).*?(</p>)', lambda mm: mm.group(1) + d + mm.group(2), item, 1, flags=re.S)
    return re.sub(r'<li class="post-card[^>]*>.*?</li>', li, s, flags=re.S)
cambios += editar(f"{PUB}/blog/index.html", extractos)
print("archivos modificados:", cambios)
