#!/usr/bin/env python3
"""Alturas en los puntos del mapa (es, en, pt) y retiro del gráfico de altitudes de la portada.

Cada punto del mapa lleva su altura junto al nombre (datos de las fichas: Papudo 0 m, Valparaíso
0–300 m, Casablanca ≈ 250 m, Santiago 570 m, Farellones 2.400–2.700 m, Portillo 2.880 m, El Yeso y
Termas de Colina ≈ 2.500 m). Un script agrega la altura después de que el sitio dibuja el mapa y la
repone si el mapa se redibuja. También retira el gráfico de dispersión que se había puesto sobre
las tarjetas. Ningún texto existente cambia.
Se puede volver a correr: reemplaza las hojas anteriores.
Uso: /usr/bin/python3 scripts/aplicar-alturas-mapa.py
"""
import base64, glob, hashlib, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public_html")
os.chdir(ROOT)

CSS = """/* Alturas en los puntos del mapa (rama maggiore) */
#mapSvg .pin .lbl-alt{font-family:var(--f-body);font-weight:600;font-size:12.5px;text-transform:none;letter-spacing:0;fill:var(--sol);paint-order:stroke;stroke:#091a2ed9;stroke-width:3px;stroke-linejoin:round;pointer-events:none}
"""

JS = """(()=>{const svg=document.getElementById('mapSvg');if(!svg)return;
const es=document.documentElement.lang.indexOf('en')===0?',':'.';
const W={es:'Altitud',en:'Elevation',pt:'Altitude'}[document.documentElement.lang.slice(0,2)]||'Altitud';
const A={'Papudo':'0 m','Valparaíso':'0–300 m','Casablanca':'≈ 250 m','Santiago':'570 m','Farellones':'2.400–2.700 m','Portillo':'2.880 m','El Yeso':'≈ 2.500 m','Termas de Colina':'≈ 2.500 m'};
const run=()=>{svg.querySelectorAll('.pin').forEach(p=>{const l=p.querySelector('.lbl');const a=A[p.dataset.place];if(!l||!a||p.querySelector('.lbl-alt'))return;
const t=document.createElementNS('http://www.w3.org/2000/svg','text');t.setAttribute('class','lbl-alt');t.setAttribute('x',l.getAttribute('x'));
t.setAttribute('y',parseFloat(l.getAttribute('y'))+(p.dataset.place==='Farellones'?-15:15));t.setAttribute('text-anchor',l.getAttribute('text-anchor')||'start');
t.textContent=es===','?a.replace(/\./g,','):a;p.appendChild(t);const al=p.getAttribute('aria-label');if(al)p.setAttribute('aria-label',al+'. '+W+': '+t.textContent);});};
run();new MutationObserver(run).observe(svg,{childList:true,subtree:true});})();
"""


def emit(prefix, ext, body):
    for v in glob.glob(f"_astro/{prefix}.*"):
        os.remove(v)
    h = base64.urlsafe_b64encode(hashlib.sha256(body.encode()).digest())[:8].decode()
    path = f"_astro/{prefix}.{h}.{ext}"
    open(path, "w", encoding="utf-8").write(body)
    return path


css_path = emit("mapa-alturas-hoja", "css", CSS)
js_path = emit("mapa-alturas", "js", JS)
for v in glob.glob("_astro/grafico-altitudes.*"):
    os.remove(v)

for p in ("index.html", "en/index.html", "pt/index.html"):
    s = open(p, encoding="utf-8").read()
    s = re.sub(r'<figure class="alt-chart">.*?</figure>', "", s, flags=re.S)
    s = re.sub(r'<link rel="stylesheet" href="/_astro/grafico-altitudes\.[^"]+\.css">', "", s)
    s = re.sub(r'<script defer src="/_astro/grafico-altitudes\.[^"]+\.js"></script>', "", s)
    s = re.sub(r'<link rel="stylesheet" href="/_astro/mapa-alturas-hoja\.[^"]+\.css">', "", s)
    s = re.sub(r'<script defer src="/_astro/mapa-alturas\.[^"]+\.js"></script>', "", s)
    assert s.count("</head>") == 1, p
    s = s.replace(
        "</head>",
        f'<link rel="stylesheet" href="/{css_path}"><script defer src="/{js_path}"></script></head>',
        1,
    )
    open(p, "w", encoding="utf-8").write(s)
print(css_path, js_path)
