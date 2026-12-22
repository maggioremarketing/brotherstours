#!/usr/bin/env python3
"""Rendimiento de la portada (es, en, pt): la foto del hero (LCP) con prioridad y en dos tamaños.

- Genera assets/img/embalse-yeso-800.webp (800 px de ancho) desde el original de 1600 px.
- El preload de la foto lleva fetchpriority="high" e imagesrcset; la <img> lleva srcset y sizes,
  así un celular descarga la de 800 px.
Solo cambia cómo se pide la imagen: ningún texto ni diseño. Se puede volver a correr.
Uso: /usr/bin/python3 scripts/aplicar-rendimiento.py   (necesita cwebp y dwebp de Homebrew)
"""
import os, re, subprocess

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public_html")
os.chdir(ROOT)
SRC, SMALL = "assets/img/embalse-yeso.webp", "assets/img/embalse-yeso-800.webp"

if not os.path.exists(SMALL):
    subprocess.run(["/opt/homebrew/bin/dwebp", "-quiet", SRC, "-o", "/tmp/_ey.png"], check=True)
    subprocess.run(["/opt/homebrew/bin/cwebp", "-quiet", "-q", "78", "-resize", "800", "0", "/tmp/_ey.png", "-o", SMALL], check=True)

SET = "/assets/img/embalse-yeso-800.webp 800w, /assets/img/embalse-yeso.webp 1600w"
for p in ("index.html", "en/index.html", "pt/index.html"):
    s = open(p, encoding="utf-8").read()
    s = re.sub(r'<link rel="preload" as="image" href="/assets/img/embalse-yeso\.webp"[^>]*>',
               f'<link rel="preload" as="image" href="/assets/img/embalse-yeso.webp" imagesrcset="{SET}" imagesizes="100vw" fetchpriority="high">', s)
    s = re.sub(r'(<div class="hero-photo"><img src="/assets/img/embalse-yeso\.webp")( srcset="[^"]*" sizes="[^"]*")?',
               rf'\1 srcset="{SET}" sizes="100vw"', s)
    assert s.count('imagesrcset=') == 1 and s.count(' sizes="100vw"') == 1, p
    open(p, "w", encoding="utf-8").write(s)
print("ok", os.path.getsize(SMALL) // 1024, "KB")
