#!/usr/bin/env python3
"""Rendimiento de las tarjetas de tour: cada foto de tarjeta tiene una versión de 800 px.

Las fotos de las tarjetas son de 1600 px y pesan hasta 309 KB, aunque la tarjeta las muestra a unos
400 px. Para cada <img src="/assets/img/X.webp" ... width="800" ...> sin srcset se genera
assets/img/X-800.webp (800 px de ancho) y se agrega srcset/sizes, así un celular baja la chica.
Solo cambia cómo se pide la imagen: ningún texto ni diseño. Se puede volver a correr.
Uso: /usr/bin/python3 scripts/aplicar-rendimiento-tarjetas.py   (necesita cwebp y dwebp de Homebrew)
"""
import base64, glob, hashlib, os, re, subprocess

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public_html")
os.chdir(ROOT)
SIZES = "(min-width: 1000px) 400px, 100vw"
IMG = re.compile(r'<img src="/assets/img/([a-z0-9-]+)\.webp"((?:(?!srcset)[^>])*?) width="800"([^>]*)>')


def ancho(path):
    out = subprocess.run(["/opt/homebrew/bin/webpinfo", path], capture_output=True, text=True).stdout
    return int(re.search(r"Width: (\d+)", out).group(1))


hechas, paginas = set(), 0
for p in glob.glob("**/index.html", recursive=True):
    s = open(p, encoding="utf-8").read()

    def f(m):
        name = m.group(1)
        src, small = f"assets/img/{name}.webp", f"assets/img/{name}-800.webp"
        if not os.path.exists(src) or ancho(src) < 1200:
            return m.group(0)
        if not os.path.exists(small):
            subprocess.run(["/opt/homebrew/bin/dwebp", "-quiet", src, "-o", "/tmp/_card.png"], check=True)
            subprocess.run(["/opt/homebrew/bin/cwebp", "-quiet", "-q", "74", "-resize", "800", "0", "/tmp/_card.png", "-o", small], check=True)
        hechas.add(name)
        return (f'<img src="/assets/img/{name}.webp" srcset="/assets/img/{name}-800.webp 800w, /assets/img/{name}.webp 1600w" '
                f'sizes="{SIZES}"{m.group(2)} width="800"{m.group(3)}>')

    n = IMG.sub(f, s)
    if n != s:
        open(p, "w", encoding="utf-8").write(n)
        paginas += 1
for name in sorted(hechas):
    print(name, os.path.getsize(f"assets/img/{name}.webp") // 1024, "KB ->", os.path.getsize(f"assets/img/{name}-800.webp") // 1024, "KB")
print("páginas modificadas:", paginas)

# Las tarjetas de la portada las vuelve a dibujar el script de la página (con la foto grande):
# el mismo <img> lleva ahí srcset, solo para las fotos que tienen versión de 800 px (las chicas no).
CHICAS = sorted(os.path.basename(f)[:-9] for f in glob.glob("assets/img/*-800.webp"))
LISTA = ",".join(f"`/assets/img/{n}.webp`" for n in CHICAS)
VIEJO = '<img src="${t.img}" alt="${i(n.name)}" loading="lazy" width="800" height="600">'
NUEVO_RE = re.compile(r'<img src="\$\{t\.img\}"[^\n]*?alt="\$\{i\(n\.name\)\}" loading="lazy" width="800" height="600">')
NUEVO = ('<img src="${t.img}" ${[' + LISTA + '].includes(t.img)?`srcset="${t.img.replace(/\\.webp$/,`-800.webp`)} 800w, ${t.img} 1600w" '
         'sizes="(min-width: 1000px) 400px, 100vw"`:``} alt="${i(n.name)}" loading="lazy" width="800" height="600">')
for js in glob.glob("_astro/index.astro_astro_type_script_index_0_lang.*.js"):
    c = open(js, encoding="utf-8").read()
    if not NUEVO_RE.search(c):
        print("script de la portada: patrón no encontrado")
        continue
    nc = NUEVO_RE.sub(lambda m: NUEVO, c)
    if nc == c:
        print("script de la portada: sin cambios")
        continue
    h = base64.urlsafe_b64encode(hashlib.sha256(nc.encode()).digest())[:8].decode()
    nuevo = f"_astro/index.astro_astro_type_script_index_0_lang.{h}.js"
    open(nuevo, "w", encoding="utf-8").write(nc)
    os.remove(js)
    for ref in glob.glob("**/*.html", recursive=True) + glob.glob("_astro/*.js"):
        t = open(ref, encoding="utf-8").read()
        if os.path.basename(js) in t:
            open(ref, "w", encoding="utf-8").write(t.replace(os.path.basename(js), os.path.basename(nuevo)))
    print("script de la portada actualizado:", nuevo)
