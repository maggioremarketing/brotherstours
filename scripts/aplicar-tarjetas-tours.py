#!/usr/bin/env python3
"""Tarjetas de tour comparables y sección más corta en las portadas (es, en, pt).

Solo presentación; los textos, precios y enlaces de cada tarjeta no se tocan:
- Escritorio: rejilla uniforme de 3 columnas (antes un bento de anchos distintos), misma
  proporción de foto, sin coordenadas decorativas; el precio queda al pie de cada tarjeta.
- Tableta: 2 columnas.
- Móvil: tarjeta horizontal compacta (foto a la izquierda, datos a la derecha). Cada tarjeta
  baja de unos 565 px a unos 150 px, así que los 9 tours se comparan sin recorrer 5.500 px.
- Filtros: de pastillas a pestañas con subrayado.

Se puede volver a correr: reemplaza la hoja anterior.
Uso: /usr/bin/python3 scripts/aplicar-tarjetas-tours.py
"""
import base64, glob, hashlib, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public_html")
os.chdir(ROOT)

CSS = """/* Tarjetas de tour comparables (rama maggiore) */
.filters{gap:.4rem 1.6rem}
.chip{border:0;border-bottom:2px solid transparent;border-radius:0;padding:0 .1rem;color:var(--tinta-2);background:none}
.chip:hover{border-color:var(--linea);color:var(--tinta)}
.chip[aria-pressed=true],.chip-winter[aria-pressed=true]{background:none;color:var(--tinta);border-bottom-color:var(--atardecer)}
.tours{grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(1rem,2vw,1.75rem)}
.tour,.tour.is-wide,.tour.is-full{grid-column:auto}
.tour-card{border-radius:6px;box-shadow:inset 0 0 0 1px var(--linea)}
.tour-card:hover{transform:none;box-shadow:inset 0 0 0 1px var(--tinta)}
.tour-media,.is-full .tour-media{height:auto;aspect-ratio:3/2}
.tour-body{gap:.45rem;padding:1.1rem 1.2rem 1.25rem}
.tour-body h3,.is-wide .tour-body h3{font-size:1.6rem}
.tour-meta{border-top:1px solid var(--linea)}
.tour-meta span:nth-child(2){display:none}
@media (width<=1080px){.tours{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (width<=640px){
  .tours{grid-template-columns:1fr;gap:.75rem}
  .tour-card{flex-direction:row}
  .tour-media,.is-full .tour-media{flex:0 0 36%;aspect-ratio:auto;height:auto;min-height:150px}
  .tour-media .alt-tag,.tour[data-winter=false] .season-tag{display:none}
  .tour-body{flex:1 1 0;padding:.8rem .9rem;gap:.25rem;min-width:0}
  .tour-body h3{overflow-wrap:anywhere;hyphens:auto}
  .tour-meta,.tour-price{min-width:0}
  .tour-body .eyebrow{font-size:.7rem}
  .tour-body h3,.is-wide .tour-body h3{font-size:1.25rem}
  .tour-body>p{font-size:.86rem;margin:0;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
  .tour-meta{gap:.6rem;padding-top:.4rem;font-size:.7rem}
  .tour-price b{font-size:1.5rem}
}
"""

for v in glob.glob("_astro/tarjetas-tours.*"):
    os.remove(v)
h = base64.urlsafe_b64encode(hashlib.sha256(CSS.encode()).digest())[:8].decode()
css_path = f"_astro/tarjetas-tours.{h}.css"
open(css_path, "w", encoding="utf-8").write(CSS)

for p in ("index.html", "en/index.html", "pt/index.html"):
    s = open(p, encoding="utf-8").read()
    s = re.sub(r'<link rel="stylesheet" href="/_astro/tarjetas-tours\.[^"]+\.css">', "", s)
    assert s.count("</head>") == 1, p
    s = s.replace("</head>", f'<link rel="stylesheet" href="/{css_path}"></head>', 1)
    open(p, "w", encoding="utf-8").write(s)
print(css_path)
