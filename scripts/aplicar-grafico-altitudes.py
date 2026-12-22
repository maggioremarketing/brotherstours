#!/usr/bin/env python3
"""Gráfico de altitudes en las portadas (es, en, pt), entre el título de Tours y las tarjetas.

Un punto por tour: x = longitud, y = altitud (datos de cada ficha: coordenadas y m s.n.m.), con la
altura encima de cada punto. Es SVG estático; no cambia ningún texto existente. Palabras nuevas,
solo las de los ejes y el aria-label (Pacífico/Cordillera), traducidas por idioma.
Se puede volver a correr: reemplaza la figura y la hoja anteriores.
Uso: /usr/bin/python3 scripts/aplicar-grafico-altitudes.py
"""
import base64, glob, hashlib, html, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public_html")
os.chdir(ROOT)

W, H = 1240, 330
PADL, PADR, PADT, PADB = 70, 20, 28, 46
X0, X1 = 71.75, 69.8
px = lambda lon: PADL + (X0 - lon) / (X0 - X1) * (W - PADL - PADR)
py = lambda alt: PADT + (1 - alt / 3000) * (H - PADT - PADB)

# nombre, longitud, altitud del punto, texto de altura, (anclaje, dx, dy) del nombre y de la altura
PTS = [
    ("Papudo", 71.45, 0, "0", ("start", 12, 26), ("end", 4, -14)),
    ("Valparaíso", 71.62, 150, "0–300", ("middle", 0, 28), ("middle", 0, -14)),
    ("Casablanca", 71.42, 250, "250", ("start", 12, 5), ("start", -4, -14)),
    ("Santiago", 70.65, 570, "570", ("start", 12, 5), ("middle", 0, -14)),
    ("Andes", 70.32, 2550, "2.400–2.700", ("end", -12, 5), ("end", 6, -14)),
    ("Portillo", 70.13, 2880, "2.880", ("end", -12, 5), ("middle", 0, -14)),
    ("El Yeso", 70.083, 2500, "2.500", ("middle", 0, 26), ("end", 4, -14)),
    ("Termas de Colina", 69.98, 2500, "2.500", ("start", 12, 5), ("start", -4, -14)),
]
LANG = {
    "index.html": ("Pacífico", "Cordillera", "Altitud de cada tour, del Pacífico a la cordillera", "."),
    "en/index.html": ("Pacific", "Andes", "Altitude of each tour, from the Pacific to the Andes", ","),
    "pt/index.html": ("Pacífico", "Cordilheira", "Altitude de cada passeio, do Pacífico à cordilheira", "."),
}
e = lambda s: html.escape(s, quote=True)


def figure(left, right, aria, sep):
    n = lambda t: t.replace(".", sep)
    g = ""
    for a in (0, 1000, 2000, 3000):
        y = py(a)
        lab = "0 m" if a == 0 else n(f"{a // 1000}.000") + " m"
        g += f'<line x1="{PADL}" x2="{W-PADR}" y1="{y:.1f}" y2="{y:.1f}" class="ag"/><text x="{PADL-12}" y="{y+5:.1f}" text-anchor="end" class="aax">{lab}</text>'
    d = ""
    for name, lon, alt, txt, (an, dx, dy), (aa, adx, ady) in PTS:
        cx, cy = px(lon), py(alt)
        pk = " pk" if name == "Portillo" else ""
        d += (
            f'<line x1="{cx:.1f}" x2="{cx:.1f}" y1="{cy:.1f}" y2="{py(0):.1f}" class="adr{pk}"/>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="6" class="ado{pk}"/>'
            f'<text x="{cx+adx:.1f}" y="{cy+ady:.1f}" text-anchor="{aa}" class="apa{pk}">{n(txt)} m</text>'
            f'<text x="{cx+dx:.1f}" y="{cy+dy:.1f}" text-anchor="{an}" class="apl">{e(name)}</text>'
        )
    svg = (
        f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{e(aria)}">{g}{d}'
        f'<text x="{PADL}" y="{H-12}" class="aax">{e(left)}</text>'
        f'<text x="{W-PADR}" y="{H-12}" text-anchor="end" class="aax">{e(right)}</text></svg>'
    )
    return f'<figure class="alt-chart">{svg}</figure>'


CSS = """/* Grafico de altitudes (rama maggiore) */
.alt-chart{margin:2rem 0 2.2rem;border-top:1px solid var(--tinta);padding-top:1rem;overflow-x:auto}
.alt-chart svg{display:block;width:100%;height:auto;min-width:760px}
.ag{stroke:var(--linea);stroke-width:1}
.aax{font:500 13px var(--f-body);fill:var(--tinta-2)}
.adr{stroke:var(--tinta);stroke-width:1;opacity:.28}
.adr.pk{stroke:var(--atardecer);opacity:.8}
.ado{fill:var(--tinta)}
.ado.pk{fill:var(--atardecer)}
.apl{font:500 14px var(--f-body);fill:var(--tinta-2);paint-order:stroke;stroke:var(--nieve);stroke-width:4px}
.apa{font:700 15px var(--f-body);fill:var(--tinta);paint-order:stroke;stroke:var(--nieve);stroke-width:4px;font-variant-numeric:tabular-nums}
.apa.pk{fill:var(--atardecer)}
"""

# En pantallas angostas el gráfico se desplaza; arranca mostrando la cordillera (las alturas altas)
JS = """(()=>{const c=document.querySelector('.alt-chart');if(c&&c.scrollWidth>c.clientWidth)c.scrollLeft=c.scrollWidth;})();
"""

for v in glob.glob("_astro/grafico-altitudes.*"):
    os.remove(v)
h = base64.urlsafe_b64encode(hashlib.sha256(CSS.encode()).digest())[:8].decode()
css_path = f"_astro/grafico-altitudes.{h}.css"
open(css_path, "w", encoding="utf-8").write(CSS)
h2 = base64.urlsafe_b64encode(hashlib.sha256(JS.encode()).digest())[:8].decode()
js_path = f"_astro/grafico-altitudes.{h2}.js"
open(js_path, "w", encoding="utf-8").write(JS)

for p, (l, r, a, sep) in LANG.items():
    s = open(p, encoding="utf-8").read()
    s = re.sub(r'<figure class="alt-chart">.*?</figure>', "", s, flags=re.S)
    s = re.sub(r'<link rel="stylesheet" href="/_astro/grafico-altitudes\.[^"]+\.css">', "", s)
    s = re.sub(r'<script defer src="/_astro/grafico-altitudes\.[^"]+\.js"></script>', "", s)
    marker = '<div class="tours" id="tourGrid"'
    assert s.count(marker) == 1 and s.count("</head>") == 1, p
    s = s.replace(marker, figure(l, r, a, sep) + marker, 1)
    s = s.replace("</head>", f'<link rel="stylesheet" href="/{css_path}"><script defer src="/{js_path}"></script></head>', 1)
    open(p, "w", encoding="utf-8").write(s)
print(css_path, js_path)
