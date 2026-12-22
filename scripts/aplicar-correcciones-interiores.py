#!/usr/bin/env python3
"""Correcciones A en las páginas interiores (tours, centro de tours, blog, sustentabilidad, políticas).

Mismo criterio que la portada (aplicar-correcciones-a.py), solo presentación:
- Cabecera opaca a ancho completo (sin vidrio ni desenfoque), sello Marca Chile fuera de la
  cabecera, menú de enlaces visible desde 1241 px, enlaces de 44 px de alto.
- Sin pastillas, sin desenfoque y sin mayúsculas espaciadas en mono (etiquetas, precios, datos
  del tour, categorías del blog, pie). Radios: 4 px controles, 6 px bloques.
- Un solo acento (naranja): WhatsApp en tinta, estrellas naranjas, verde de cancelación con
  contraste. Enlaces del pie con área táctil de 44 px.
- "Reservar" de la cabecera: en un tour lleva a su reserva (#reserva); en el resto, al formulario
  de la portada (#contacto).
- La barra móvil se oculta sobre la reserva y el contacto.

Orden: correr antes aplicar-correcciones-a.py (genera barra-movil.*.js). Se puede volver a correr.
Uso: /usr/bin/python3 scripts/aplicar-correcciones-interiores.py
"""
import base64, glob, hashlib, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public_html")
os.chdir(ROOT)

CSS = """/* Correcciones A en interiores (rama maggiore) */
:root{--r-sm:4px;--r-md:6px;--r-lg:6px}
html{scroll-padding-top:5rem}
.site-header{inset:0 0 auto 0;border-radius:0;padding:.5rem max(var(--pad),calc((100% - var(--wrap)) / 2));background:#0f2233;color:#fff;box-shadow:none;-webkit-backdrop-filter:none;backdrop-filter:none}
.site-header.is-solid{background:#fff;color:var(--tinta);box-shadow:0 1px 0 var(--linea);-webkit-backdrop-filter:none;backdrop-filter:none}
.site-header .marca-chile{display:none}
.nav a{border-radius:4px;min-height:44px;display:inline-flex;align-items:center;padding:.5rem .7rem}
.lang button{border-radius:4px;min-width:44px}
@media (width>1240px){.nav{display:flex}.menu-btn{display:none}}
.eyebrow,.facts dt,.sheet-body h3,.post-card .cat,.post-nav small,.h1-kicker,.tour-price span,.footer h4,.footer-seals p{font-family:var(--f-body);text-transform:none;letter-spacing:0}
.eyebrow{font-size:.95rem;font-weight:500}
.page-hero .eyebrow{color:#fff}
.tour-price span{font-size:.88rem}
.facts dt{font-size:.8rem}
.sheet-body h3{font-size:.95rem;font-weight:600}
.post-card .cat,.post-nav small{font-size:.85rem}
.footer h4{font-size:.95rem;margin-bottom:.7rem;font-weight:500}
.footer-seals p{font-size:.9rem}
.btn,.chip,.bchip,.doc-links a,.toast,.skip{border-radius:4px}
.season-tag{border-radius:3px;font-family:var(--f-body);text-transform:none;letter-spacing:0}
.btn-ghost,.alt-tag{-webkit-backdrop-filter:none;backdrop-filter:none}
.alt-tag{background:#0f2233}
.mobile-bar{background:var(--papel);-webkit-backdrop-filter:none;backdrop-filter:none;transition:transform .25s,visibility 0s}
.mobile-bar.is-off{transform:translateY(100%);visibility:hidden;transition:transform .25s,visibility 0s .25s}
.btn-wa{background:#0f2233;color:#fff}
.btn-wa:hover{background:#1c3a57}
.stars{color:var(--atardecer)}
.page-hero .stars{color:#fff}
.tl-100{background:#17753f;color:#fff}
input::placeholder,textarea::placeholder{color:#5b6b7b}
.footer li a{padding-block:.6rem}
"""


def emit(prefix, ext, body):
    for v in glob.glob(f"_astro/{prefix}.*"):
        os.remove(v)
    h = base64.urlsafe_b64encode(hashlib.sha256(body.encode()).digest())[:8].decode()
    path = f"_astro/{prefix}.{h}.{ext}"
    open(path, "w", encoding="utf-8").write(body)
    return path


css_path = emit("correcciones-interiores", "css", CSS)
barras = glob.glob("_astro/barra-movil.*.js")
assert len(barras) == 1, "corre antes aplicar-correcciones-a.py"
barra = "/" + barras[0].replace(os.sep, "/")

HOMES = {"index.html", "en/index.html", "pt/index.html"}
n = 0
for p in glob.glob("**/index.html", recursive=True):
    if p in HOMES or p.startswith("mockup"):
        continue
    s = open(p, encoding="utf-8").read()
    s = re.sub(r'<link rel="stylesheet" href="/_astro/correcciones-interiores\.[^"]+\.css">', "", s)
    s = re.sub(r'<script defer src="/_astro/barra-movil\.[^"]+\.js"></script>', "", s)
    assert s.count("</head>") == 1, p
    add = f'<link rel="stylesheet" href="/{css_path}">'
    if 'class="mobile-bar"' in s:
        add += f'<script defer src="{barra}"></script>'
    s = s.replace("</head>", add + "</head>", 1)
    dest = "#reserva" if 'id="reserva"' in s else None
    def cta(m):
        d = dest or (m.group(2) + "#contacto")
        return f'{m.group(1)}{d}{m.group(3)}'
    s, k = re.subn(
        r'(<a class="btn btn-primary" href=")(/(?:en/|pt/)?)?#?(?:tours|contacto|reserva)?(" data-i18n="header\.cta">)',
        lambda m: f'{m.group(1)}{dest or ((m.group(2) or "/") + "#contacto")}{m.group(3)}',
        s,
    )
    assert k == 1, (p, k)
    open(p, "w", encoding="utf-8").write(s)
    n += 1
print(css_path, n, "paginas")
