#!/usr/bin/env python3
"""Hero editorial a foto completa en las tres portadas (es, en, pt).

Qué cambia (solo presentación; ningún texto del cliente se toca):
- La foto ocupa toda la pantalla y el texto va abajo a la izquierda sobre un degradado que
  nace desde el borde inferior, en vez de un velo oscuro sobre toda la foto.
- Titular más grande en blanco, sin acento de color; el antetítulo pasa de mono en
  mayúsculas espaciadas a texto normal.
- WhatsApp deja de ser un botón fantasma y pasa a enlace subrayado; el botón principal
  pierde la forma de pastilla.
- El mapa (sin vidrio ni desenfoque) sale del hero y vive en su propia banda oscura
  después de la franja de confianza. Es el mismo elemento #chileMap, así que el JS sigue igual.

Se puede volver a correr: quita lo anterior y lo vuelve a aplicar.
Uso: /usr/bin/python3 scripts/aplicar-hero-editorial.py
"""
import base64, glob, hashlib, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public_html")
os.chdir(ROOT)

CSS = """/* Hero editorial a foto completa (rama maggiore) */
.hero{min-height:max(640px,100svh);max-height:1080px;display:flex;align-items:flex-end;background:#0e2a47}
.hero-photo img{object-position:50% 35%}
.hero:before{background:linear-gradient(to top,#071420f2 0%,#071420a6 24%,#07142040 48%,#07142000 66%),linear-gradient(to left,#07142073 0,#07142000 52%),linear-gradient(to bottom,#07142059 0,#07142000 20%)}
.hero .hero-grid{display:block;padding-block:clamp(5.5rem,13vh,8rem) clamp(1.5rem,4vh,3.5rem)}
.hero-inner{gap:clamp(.8rem,2.2vh,1.4rem);margin-left:auto;width:min(32rem,36vw)}
.hero h1{font-size:min(clamp(3rem,1rem + 5.2vw,5.6rem),9.2vh);line-height:.94;max-width:none;letter-spacing:-.005em}
.hero h1 em{color:inherit}
.h1-kicker{font-family:var(--f-body);font-size:clamp(1rem,.95rem + .3vw,1.2rem);letter-spacing:0;text-transform:none;color:#ffffffe0;font-weight:500;margin-bottom:1.1rem}
.hero-lede{max-width:40ch;color:#fff}
.hero-ctas{align-items:center;gap:.9rem 1.6rem}
.hero .btn-primary{border-radius:4px;padding-inline:1.7rem}
.hero .btn-ghost{background:none;border:0;box-shadow:none;border-radius:0;padding:.3rem 0;min-height:44px;color:#fff;font-weight:500;text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:6px}
.hero .btn-ghost:hover{text-decoration-thickness:2px}
.hero .rating{margin-top:.6rem;padding-top:1.1rem;border-top:1px solid #ffffff40;max-width:30rem}
/* Mapa: banda propia, sin vidrio */
.map-band{background:#0f2233;color:#fff;padding-block:clamp(3rem,6vw,5rem)}
.map-band .chile-map{max-width:600px;margin-inline:auto;background:none;border:0;border-radius:0;padding:0;-webkit-backdrop-filter:none;backdrop-filter:none}
.map-band .chile-map svg{width:100%;height:auto}
@media (width<=1080px){.hero-inner{margin-left:0;width:100%;max-width:34rem}}
@media (width<=640px){
  .hero{min-height:100svh;max-height:none}
  .hero .hero-grid{padding-top:6rem;padding-bottom:6.5rem}
  .hero h1{font-size:clamp(3.1rem,15vw,4.4rem)}
  .hero:before{background:linear-gradient(to top,#071420f5 0%,#071420cc 40%,#07142040 70%,#07142000 85%),linear-gradient(to bottom,#07142066 0,#07142000 20%)}
  .hero-ctas{display:none}
  .hero .rating{border-top:0;padding-top:0;margin-top:.2rem}
}
"""

for v in glob.glob("_astro/hero-editorial.*"):
    os.remove(v)
h = base64.urlsafe_b64encode(hashlib.sha256(CSS.encode()).digest())[:8].decode()
css_path = f"_astro/hero-editorial.{h}.css"
open(css_path, "w", encoding="utf-8").write(CSS)

hechas = []
for p in ("index.html", "en/index.html", "pt/index.html"):
    s = open(p, encoding="utf-8").read()
    s = re.sub(r'<link rel="stylesheet" href="/_astro/hero-editorial\.[^"]+\.css">', "", s)
    # el mapa, tal como está, dentro del hero o de una banda anterior
    m = re.search(r'<figure class="chile-map".*?</figure>', s, flags=re.S)
    assert m and s.count('id="chileMap"') == 1, p
    fig = m.group(0)
    s = s.replace(fig, "", 1)
    s = re.sub(r'<section class="map-band".*?</section>', "", s, flags=re.S)
    t = s.find('<section class="trust')
    assert t > 0, p
    fin = s.find("</section>", t) + len("</section>")
    etiqueta = re.search(r'aria-label="([^"]*)"', fig).group(1)
    banda = f'<section class="map-band" aria-label="{etiqueta}"><div class="wrap">{fig}</div></section>'
    s = s[:fin] + banda + s[fin:]
    assert s.count("</head>") == 1
    s = s.replace("</head>", f'<link rel="stylesheet" href="/{css_path}"></head>', 1)
    open(p, "w", encoding="utf-8").write(s)
    hechas.append(p)
print(css_path, hechas)
