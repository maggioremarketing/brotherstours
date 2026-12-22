#!/usr/bin/env python3
"""Genera la vista previa para GitHub Pages (https://maggioremarketing.github.io/brotherstours/).

El sitio usa rutas absolutas ("/_astro/...", "/en/..."), que en una subcarpeta de Pages se
rompen. Este script copia public_html/ a la carpeta de salida, antepone el prefijo a esas
rutas, marca todo como noindex (la vista previa no debe competir con brotherstours.cl) y
reemplaza robots.txt. public_html/ no se modifica.

Uso: /usr/bin/python3 scripts/preview.py <carpeta-de-salida> [prefijo]
"""
import os, re, shutil, sys

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public_html")
OUT = os.path.abspath(sys.argv[1])
PREFIX = sys.argv[2] if len(sys.argv) > 2 else "/brotherstours"

if os.path.exists(OUT):
    for n in os.listdir(OUT):
        if n != ".git":
            p = os.path.join(OUT, n)
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
shutil.copytree(SRC, OUT, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".htaccess", ".DS_Store"))

# Primer segmento de toda ruta real del sitio (carpetas y archivos de la raíz).
tops = sorted({n.rstrip("/") for n in os.listdir(OUT)}, key=len, reverse=True)
alt = "|".join(re.escape(t) for t in tops)
# "/algo" o "/algo/..." entre comillas o dentro de url(), nunca "//" ni rutas ya con prefijo.
pat = re.compile(r'''(["'(=`])/(?=(?:%s)(?:[/"'`?#)\s.]|$)|\$\{)''' % alt)
root = re.compile(r'''(href|action)=(["'])/(["'#?])''')

changed = 0
base_es = 0
for d, _, files in os.walk(OUT):
    for f in files:
        if not f.endswith((".html", ".js", ".css")):
            continue
        p = os.path.join(d, f)
        s = open(p, encoding="utf-8").read()
        n = pat.sub(lambda m: m.group(1) + PREFIX + "/", s)
        n = root.sub(lambda m: f'{m.group(1)}={m.group(2)}{PREFIX}/{m.group(3)}', n)
        # Candidatos de srcset/imagesrcset: cada URL lleva el prefijo (el patron anterior solo ve la primera).
        n = re.sub(r', /(assets/)', lambda m: ', ' + PREFIX + '/' + m.group(1), n)
        if f.endswith(".js"):
            # Base de rutas por idioma: en español es "" y luego se antepone "/slug/"; debe llevar el prefijo.
            viejo = ">e===`es`?``:`" + PREFIX + "/${e}`"
            if viejo in n:
                n = n.replace(viejo, ">e===`es`?`" + PREFIX + "`:`" + PREFIX + "/${e}`")
                base_es += 1
        if f.endswith(".html"):
            # El selector de idioma navega a la ruta de los <link hreflang>: que apunte a la vista previa.
            n = re.sub(r'(<link[^>]*hreflang="[^"]*"[^>]*href=")https://brotherstours\.cl/',
                       lambda m: m.group(1) + "https://maggioremarketing.github.io" + PREFIX + "/", n)
            n = re.sub(r'(<link[^>]*href=")https://brotherstours\.cl/([^"]*"[^>]*hreflang=)',
                       lambda m: m.group(1) + "https://maggioremarketing.github.io" + PREFIX + "/" + m.group(2), n)
            n = n.replace("<head>", '<head><meta name="robots" content="noindex,nofollow">', 1)
        if n != s:
            open(p, "w", encoding="utf-8").write(n)
            changed += 1

open(os.path.join(OUT, "robots.txt"), "w").write("User-agent: *\nDisallow: /\n")
open(os.path.join(OUT, ".nojekyll"), "w").write("")
assert base_es == 1, f"regla de base de idioma aplicada {base_es} veces (esperado 1): el JavaScript cambió"
print(f"vista previa en {OUT}: {changed} archivos reescritos, prefijo {PREFIX}")
