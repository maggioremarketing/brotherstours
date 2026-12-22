#!/usr/bin/env python3
"""Los tours abren su página, no una ventana encima (portadas es, en, pt).

Hoy un clic en una tarjeta, en la tarjeta del mapa o en "Ver el tour" de un video abre una hoja
modal sobre la portada. Este script hace que esos clics lleven a la página del tour (la misma
dirección que ya tiene el título de cada tarjeta). Ctrl/Cmd/Mayús/Alt + clic siguen abriendo en
pestaña nueva. Ningún texto cambia.
Se puede volver a correr: reemplaza el script anterior.
Uso: /usr/bin/python3 scripts/aplicar-tour-directo.py
"""
import base64, glob, hashlib, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public_html")
os.chdir(ROOT)

JS = """(()=>{const m=new Map();
const scan=()=>document.querySelectorAll('a.tour-open[data-open]').forEach(a=>m.set(a.dataset.open,a.getAttribute('href')));
scan();const g=document.getElementById('tourGrid');if(g)new MutationObserver(scan).observe(g,{childList:true,subtree:true});
document.addEventListener('click',e=>{if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||e.button)return;
const t=e.target.closest('[data-open]');if(!t)return;scan();
const h=t.tagName==='A'?t.getAttribute('href'):null;const u=h&&h.charAt(0)!=='#'?h:m.get(t.dataset.open);
if(!u)return;e.preventDefault();e.stopImmediatePropagation();location.href=u;},true);})();
"""

for v in glob.glob("_astro/tour-directo.*"):
    os.remove(v)
h = base64.urlsafe_b64encode(hashlib.sha256(JS.encode()).digest())[:8].decode()
js_path = f"_astro/tour-directo.{h}.js"
open(js_path, "w", encoding="utf-8").write(JS)

for p in ("index.html", "en/index.html", "pt/index.html"):
    s = open(p, encoding="utf-8").read()
    s = re.sub(r'<script defer src="/_astro/tour-directo\.[^"]+\.js"></script>', "", s)
    assert s.count("</head>") == 1, p
    s = s.replace("</head>", f'<script defer src="/{js_path}"></script></head>', 1)
    open(p, "w", encoding="utf-8").write(s)
print(js_path)
