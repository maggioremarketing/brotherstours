#!/usr/bin/env python3
"""Mejoras de diseño pendientes (rama maggiore): tarjetas, mapa, hero de interiores, foto del centro de tours.

1. Tarjetas de tour: acción visible ("Ver el tour →" / "View tour →" / "Ver passeio →", por :lang),
   precio como cifra dominante, título con más peso. El enlace del título sigue siendo el control real.
2. Mapa: zonas táctiles de 44 px como mínimo en cada punto (sin solaparse entre vecinos).
3. Hero de páginas interiores: foto a la vista (degradado desde abajo), texto abajo a la izquierda,
   sin la cresta de montaña; las páginas sin foto (blog, políticas) pierden la cresta y el aire sobrante.
4. Centro de tours (es, en, pt): foto propia (portillo-b) en vez de repetir la del hero de la portada.
Ningún texto del cliente cambia. Se puede volver a correr.
Uso: /usr/bin/python3 scripts/aplicar-mejoras-diseno.py
"""
import base64, glob, hashlib, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public_html")
os.chdir(ROOT)

CSS = """/* Mejoras de diseño (rama maggiore) */
.tour-body h3{font-weight:700}
.tour-price b{font-size:2.1rem;line-height:1;color:var(--tinta)}
.tour-body:after{content:"Ver el tour \\2192";margin-top:auto;padding-top:.7rem;color:var(--atardecer);font-weight:600;font-size:.95rem;text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:5px}
html:lang(en) .tour-body:after{content:"View tour \\2192"}
html:lang(pt) .tour-body:after{content:"Ver passeio \\2192"}
.tour-card:hover .tour-body:after{text-decoration-thickness:2px}
@media (width<=640px){.tour-price b{font-size:1.6rem}.tour-body:after{padding-top:.3rem;font-size:.88rem}}
/* Hero editorial en interiores */
.page-hero{display:flex;align-items:flex-end;min-height:clamp(360px,54svh,560px);padding:clamp(6.5rem,12vw,8.5rem) 0 clamp(1.8rem,4vw,3rem)}
.page-hero .page-ridge{display:none}
.page-hero[data-photo]:before{background-position:50% 40%}
.page-hero[data-photo]:after{background:linear-gradient(to top,#071420f0 0%,#071420a8 30%,#07142038 58%,#07142000 78%),linear-gradient(to bottom,#07142066 0,#07142000 24%)}
.page-hero h1{font-size:clamp(2.4rem,1.2rem + 4vw,4.6rem);line-height:.96;max-width:20ch}
.page-hero:not([data-photo]){min-height:0;background:#0f2233;padding-block:clamp(6.5rem,11vw,8rem) clamp(2rem,4vw,3rem)}
.page-hero .crumbs{color:#ffffffd9}
@media (width<=640px){.page-hero{min-height:clamp(320px,52svh,440px)}.page-hero:not([data-photo]){min-height:0}}
"""

JS = """(()=>{const s=document.getElementById('mapSvg');if(!s)return;
const fit=()=>{const pins=[...s.querySelectorAll('.pin')];const hs=pins.map(p=>p.querySelector('.hit'));
const c=hs.map(h=>{if(!h)return null;const b=h.getBoundingClientRect();return{h,x:b.x+b.width/2,y:b.y+b.height/2,w:b.width/2,r:+h.dataset.r0||+h.getAttribute('r')}});
c.forEach(o=>{if(o&&!o.h.dataset.r0)o.h.dataset.r0=o.r});
c.forEach(o=>{if(!o||!o.w)return;let d=1e9;c.forEach(q=>{if(q&&q!==o)d=Math.min(d,Math.hypot(q.x-o.x,q.y-o.y))});
const want=Math.min(22,d/2);const k=o.r/o.w;o.h.setAttribute('r',Math.max(o.r,want*k).toFixed(2));o.h.style.pointerEvents='all'})};
let t;const go=()=>{cancelAnimationFrame(t);t=requestAnimationFrame(fit)};
new MutationObserver(go).observe(s,{childList:true});addEventListener('resize',go);go();setTimeout(go,600)})();
"""


def emit(prefix, ext, body):
    for v in glob.glob(f"_astro/{prefix}.*"):
        os.remove(v)
    h = base64.urlsafe_b64encode(hashlib.sha256(body.encode()).digest())[:8].decode()
    path = f"_astro/{prefix}.{h}.{ext}"
    open(path, "w", encoding="utf-8").write(body)
    return path


css_path = emit("mejoras-diseno", "css", CSS)
js_path = emit("mapa-toque", "js", JS)
HOMES = {"index.html", "en/index.html", "pt/index.html"}
HUBS = {"tours/index.html", "en/tours/index.html", "pt/passeios/index.html"}

for p in glob.glob("**/index.html", recursive=True):
    if p.startswith("mockup"):
        continue
    s = open(p, encoding="utf-8").read()
    s = re.sub(r'<link rel="stylesheet" href="/_astro/mejoras-diseno\.[^"]+\.css">', "", s)
    s = re.sub(r'<script defer src="/_astro/mapa-toque\.[^"]+\.js"></script>', "", s)
    assert s.count("</head>") == 1, p
    add = f'<link rel="stylesheet" href="/{css_path}">'
    if p in HOMES:
        add += f'<script defer src="/{js_path}"></script>'
    s = s.replace("</head>", add + "</head>", 1)
    if p in HUBS:
        s = s.replace("--photo:url('/assets/img/embalse-yeso.webp')", "--photo:url('/assets/img/portillo-b.webp')", 1)
    open(p, "w", encoding="utf-8").write(s)
print(css_path, js_path)
