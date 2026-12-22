#!/usr/bin/env python3
"""Nombres accesibles que coinciden con el texto visible (portadas es, en, pt).

- Botones de reproducción de video (.vid-media): el nombre accesible pasa a ser
  "<Reproducir>: <texto visible del botón>", para que incluya lo que se ve (categoría y título).
- Enlace del aviso de cookies ("Más información" / "Learn more" / ...): su nombre accesible agrega
  de qué trata ("sobre las cookies", "about cookies", "sobre os cookies"), sin quitar el texto visible.
Se aplica de nuevo si el sitio vuelve a dibujar esos elementos. Se puede volver a correr.
Uso: /usr/bin/python3 scripts/aplicar-accesibilidad.py
"""
import base64, glob, hashlib, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public_html")
os.chdir(ROOT)

JS = """(()=>{const L=(document.documentElement.lang||'es').slice(0,2);
const S={es:'sobre las cookies',en:'about cookies',pt:'sobre os cookies'}[L]||'sobre las cookies';
const norm=t=>t.replace(/\\s+/g,' ').trim();
const fix=()=>{document.querySelectorAll('.vid-media[aria-label]').forEach(b=>{const v=norm(b.textContent);const a=b.getAttribute('aria-label');
if(!v||norm(a).toLowerCase().indexOf(v.toLowerCase())>-1)return;b.setAttribute('aria-label',a.split(':')[0]+': '+v)});
document.querySelectorAll('[data-i18n="cookie.more"]').forEach(a=>{const v=norm(a.textContent);const cur=a.getAttribute('aria-label')||'';
if(v&&cur!==v+' '+S)a.setAttribute('aria-label',v+' '+S)})};
let t;const go=()=>{cancelAnimationFrame(t);t=requestAnimationFrame(fix)};
new MutationObserver(go).observe(document.body,{childList:true,subtree:true,characterData:true});fix();addEventListener('load',go)})();
"""

for v in glob.glob("_astro/accesibilidad.*"):
    os.remove(v)
h = base64.urlsafe_b64encode(hashlib.sha256(JS.encode()).digest())[:8].decode()
js_path = f"_astro/accesibilidad.{h}.js"
open(js_path, "w", encoding="utf-8").write(JS)

for p in ("index.html", "en/index.html", "pt/index.html"):
    s = open(p, encoding="utf-8").read()
    s = re.sub(r'<script defer src="/_astro/accesibilidad\.[^"]+\.js"></script>', "", s)
    assert s.count("</head>") == 1, p
    s = s.replace("</head>", f'<script defer src="/{js_path}"></script></head>', 1)
    open(p, "w", encoding="utf-8").write(s)
print(js_path)
