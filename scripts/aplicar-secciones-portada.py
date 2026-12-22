#!/usr/bin/env python3
"""Resto de la portada (es, en, pt): coherencia con el hero y menos largo en móvil.

Solo presentación; ningún texto cambia:
- Etiquetas de sección (eyebrow, cabeceras del pie, título del mapa): de mono en mayúsculas
  espaciadas a texto normal, igual que el antetítulo del hero.
- Botones, selector Regular/Privado, etiquetas de video y de temporada, y la barra de
  navegación: de pastilla (radio 999px) a esquinas casi rectas.
- Móvil: las reseñas pasan de una pila de ~2.100 px a una tira horizontal con imán; el pie usa
  dos columnas de enlaces en vez de una.

Se puede volver a correr: reemplaza la hoja anterior.
Uso: /usr/bin/python3 scripts/aplicar-secciones-portada.py
"""
import base64, glob, hashlib, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public_html")
os.chdir(ROOT)

CSS = """/* Resto de la portada (rama maggiore) */
.eyebrow,.map-head,.footer h4,.footer-seals p{font-family:var(--f-body);text-transform:none;letter-spacing:0;font-weight:500}
.eyebrow{font-size:.95rem}
.map-head{font-size:.9rem}
.footer h4{font-size:.95rem;margin-bottom:.7rem}
.footer-seals p{font-size:.9rem}
.btn{border-radius:4px}
.seg,.seg button,.seg label,.seg span{border-radius:5px}
.vid-tag,.season-tag,.vid-tour{border-radius:3px}
.site-header{border-radius:10px}
@media (width<=640px){
  .reviews{columns:auto;display:flex;gap:.8rem;overflow-x:auto;scroll-snap-type:x mandatory;margin-inline:calc(var(--pad) * -1);padding:0 var(--pad) .6rem;scroll-padding-inline:var(--pad);scrollbar-width:thin}
  .reviews .review{flex:0 0 84%;scroll-snap-align:start;margin:0}
  .footer-grid{grid-template-columns:1fr 1fr;gap:1.6rem 1.2rem}
  .footer-grid>div:first-child{grid-column:1/-1}
  .footer-grid>div:last-child{grid-column:1/-1}
  .footer li a{font-size:.88rem}
}
"""

for v in glob.glob("_astro/secciones-portada.*"):
    os.remove(v)
h = base64.urlsafe_b64encode(hashlib.sha256(CSS.encode()).digest())[:8].decode()
css_path = f"_astro/secciones-portada.{h}.css"
open(css_path, "w", encoding="utf-8").write(CSS)

for p in ("index.html", "en/index.html", "pt/index.html"):
    s = open(p, encoding="utf-8").read()
    s = re.sub(r'<link rel="stylesheet" href="/_astro/secciones-portada\.[^"]+\.css">', "", s)
    assert s.count("</head>") == 1, p
    s = s.replace("</head>", f'<link rel="stylesheet" href="/{css_path}"></head>', 1)
    open(p, "w", encoding="utf-8").write(s)
print(css_path)
