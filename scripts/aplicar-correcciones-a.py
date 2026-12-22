#!/usr/bin/env python3
"""Correcciones A de la portada (es, en, pt): defectos medidos en la revisión del 22.12.2026.

Solo presentación y un destino de enlace; ningún texto cambia:
- Cabecera: barra opaca a ancho completo (sin vidrio ni desenfoque), alineada a la grilla de la
  página; menú de enlaces visible desde 1241 px; el sello Marca Chile sale de la cabecera (sigue
  en el pie). Texto blanco sobre tinta: contraste alto sobre la foto.
- "Reservar" de la cabecera apunta a #contacto (donde está el formulario de reserva).
- Hero en <=1080 px: foto arriba completa y texto debajo sobre tinta (no tapa a las personas).
- Hero en escritorio: más oscuro a la derecha, donde va el texto.
- Sin pastillas, sin desenfoque y sin mayúsculas espaciadas en mono: precios, etiquetas de video,
  altitud, mapa, canal de YouTube, hojas de tour. Un solo radio (4 px controles, 6 px bloques).
- Un solo acento (naranja): WhatsApp en tinta, estrellas en naranja, verde de cancelación más
  oscuro (contraste), iniciales del equipo legibles.
- Móvil: la barra inferior se oculta sobre #tours y #contacto; sellos sin desborde a 320 px.

Se puede volver a correr: reemplaza las hojas anteriores.
Uso: /usr/bin/python3 scripts/aplicar-correcciones-a.py
"""
import base64, glob, hashlib, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public_html")
os.chdir(ROOT)

CSS = """/* Correcciones A (rama maggiore) */
:root{--r-sm:4px;--r-md:6px;--r-lg:6px}
html{scroll-padding-top:5rem}

/* Cabecera opaca, a ancho completo y alineada a la grilla */
.site-header{inset:0 0 auto 0;border-radius:0;padding:.5rem max(var(--pad),calc((100% - var(--wrap)) / 2));background:#0f2233;color:#fff;box-shadow:none;-webkit-backdrop-filter:none;backdrop-filter:none}
.site-header.is-solid{background:#fff;color:var(--tinta);box-shadow:0 1px 0 var(--linea);-webkit-backdrop-filter:none;backdrop-filter:none}
.site-header .marca-chile{display:none}
.nav a{border-radius:4px;min-height:44px;display:inline-flex;align-items:center;padding:.5rem .7rem}
.lang button{border-radius:4px;min-width:44px}
@media (width>1240px){.nav{display:flex}.menu-btn{display:none}}

/* Sin pastillas, sin desenfoque, sin mayusculas espaciadas en mono */
.tour-price span,.reel-channel,.vid-media .vid-tag,.video-tag,.map-sea,.facts dt,.sheet-body h3{font-family:var(--f-body);text-transform:none;letter-spacing:0}
.tour-price span{font-size:.88rem}
.reel-channel{font-size:.95rem;font-weight:500}
.vid-media .vid-tag{border-radius:3px;background:#0f2233;-webkit-backdrop-filter:none;backdrop-filter:none;font-size:.85rem;font-weight:500;padding:.3rem .55rem}
.video-tag{font-size:.88rem}
.map-sea{font-size:13px;letter-spacing:0}
.facts dt{font-size:.8rem}
.sheet-body h3{font-size:.95rem;font-weight:600}
.alt-tag{background:#0f2233;-webkit-backdrop-filter:none;backdrop-filter:none}
.btn-ghost{-webkit-backdrop-filter:none;backdrop-filter:none}
.tour-play{border-radius:4px}
.tour-play.is-ping:before,.tour-play.is-ping:after,.tour-card:hover .tour-play:before{animation:none}
.mobile-bar{background:var(--papel);-webkit-backdrop-filter:none;backdrop-filter:none;transition:transform .25s,visibility 0s}
.mobile-bar.is-off{transform:translateY(100%);visibility:hidden;transition:transform .25s,visibility 0s .25s}

/* Un solo acento: naranja. WhatsApp en tinta, estrellas naranja, verde con contraste */
.btn-wa{background:#0f2233;color:#fff}
.btn-wa:hover{background:#1c3a57}
.stars,.review .stars{color:var(--atardecer)}
.hero .stars{color:#fff}
.tl-100{background:#17753f;color:#fff}
.team .mono-avatar{color:#fff}
.toast{border-radius:4px}
input::placeholder,textarea::placeholder{color:#5b6b7b}

/* Pie: enlaces con area tactil de 44 px */
.footer li a{padding-block:.6rem}

/* Hero: mas oscuro a la derecha en escritorio */
.hero:before{background:linear-gradient(to top,#071420f2 0%,#071420a6 24%,#07142040 48%,#07142000 66%),linear-gradient(to left,#071420cc 0,#071420a6 28%,#07142000 62%),linear-gradient(to bottom,#07142059 0,#07142000 20%)}

/* Mapa: banda mas baja; en escritorio, mapa a la izquierda y el tour elegido a la derecha */
.map-band{padding-block:clamp(2rem,4vw,3.2rem)}
@media (width>1080px){
  .map-band .chile-map{max-width:var(--wrap);grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);column-gap:clamp(2rem,6vw,6rem);row-gap:1.2rem;align-items:center}
  .map-band .map-head{grid-column:1/-1;border-bottom:1px solid #ffffff2e;padding-bottom:.8rem;font-size:1rem}
  .map-band #mapSvg{grid-column:1;grid-row:2;max-height:560px;max-width:600px;justify-self:center}
  .map-band .map-caption{grid-column:2;grid-row:2;height:auto}
  .map-band .map-caption>.map-card{position:static;flex-direction:column;align-items:stretch;gap:1.1rem;padding:1rem 1rem 1.4rem}
  .map-band .map-card img{width:100%;height:auto;aspect-ratio:3/2}
  .map-band .map-card strong{font-size:2rem}
  .map-band .map-card .hint{font-size:1rem}
  .map-band .map-card .mono{font-size:.95rem}
}

/* Hero apilado: foto completa arriba, texto debajo sobre tinta */
@media (width<=1080px){
  .hero{display:block;min-height:0;max-height:none;padding-top:62px;background:#0f2233}
  .hero:before{display:none}
  .hero-photo{position:relative;z-index:auto;inset:auto;aspect-ratio:16/10}
  .hero-photo img{object-position:50% 40%}
  .hero .hero-grid{padding-block:1.6rem 2.4rem}
  .hero-inner{width:100%;max-width:36rem;margin-left:0}
  .hero h1{font-size:clamp(2.8rem,1.4rem + 5vw,4.2rem)}
}
@media (width<=640px){
  .hero{min-height:0}
  .hero-photo{aspect-ratio:1/1}
  .hero-photo img{object-position:38% 40%}
  .hero .hero-grid{padding-top:1.4rem;padding-bottom:1.8rem}
  .hero h1{font-size:clamp(2.7rem,13vw,3.6rem)}
  .hero .rating{border-top:1px solid #ffffff40;padding-top:1rem}
}

/* Sellos sin desborde en pantallas muy angostas */
@media (width<=400px){
  .trust .seals{max-width:100%;min-width:0;gap:.6rem 1rem}
  .trust .seals img{max-height:48px}
}
"""

JS = """(()=>{const bar=document.querySelector('.mobile-bar');if(!bar||!('IntersectionObserver' in window))return;
const on=new Set();
const io=new IntersectionObserver(es=>{es.forEach(e=>{e.isIntersecting?on.add(e.target):on.delete(e.target)});bar.classList.toggle('is-off',on.size>0)},{rootMargin:'-35% 0px -35% 0px'});
['tours','contacto','reserva'].forEach(id=>{const el=document.getElementById(id);if(el)io.observe(el)});})();
"""


def emit(prefix, ext, body):
    for v in glob.glob(f"_astro/{prefix}.*"):
        os.remove(v)
    h = base64.urlsafe_b64encode(hashlib.sha256(body.encode()).digest())[:8].decode()
    path = f"_astro/{prefix}.{h}.{ext}"
    open(path, "w", encoding="utf-8").write(body)
    return path


css_path = emit("correcciones-a", "css", CSS)
js_path = emit("barra-movil", "js", JS)

for p in ("index.html", "en/index.html", "pt/index.html"):
    s = open(p, encoding="utf-8").read()
    s = re.sub(r'<link rel="stylesheet" href="/_astro/correcciones-a\.[^"]+\.css">', "", s)
    s = re.sub(r'<script defer src="/_astro/barra-movil\.[^"]+\.js"></script>', "", s)
    assert s.count("</head>") == 1, p
    s = s.replace(
        "</head>",
        f'<link rel="stylesheet" href="/{css_path}"><script defer src="/{js_path}"></script></head>',
        1,
    )
    # "Reservar" de la cabecera lleva al formulario de reserva
    s, n = re.subn(
        r'(<a class="btn btn-primary" href=")#(?:tours|contacto)(" data-i18n="header\.cta">)',
        r"\1#contacto\2",
        s,
    )
    assert n == 1, (p, n)
    open(p, "w", encoding="utf-8").write(s)
print(css_path, js_path)
