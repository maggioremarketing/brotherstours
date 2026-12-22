#!/usr/bin/env python3
"""Incrusta el widget de calendario de Bókun en las fichas de tour de public_html/.

Hasta ahora el botón "Ver fechas y reservar" abría widgets.bokun.io en otra pestaña. Ahora, con
JavaScript, abre una sección "reserva" dentro de la ficha y recién ahí carga el widget (así no se
carga código de terceros a quien solo lee el tour). Sin JavaScript, o si el widget falla, el botón
sigue siendo el enlace a Bókun de siempre.

Los datos (canal, tour, idioma y moneda) se leen del propio botón de cada página: no se escribe
ningún dato nuevo. Los tours sin Bókun (Santiago a pie, Papudo de invierno) no se tocan.
Se puede volver a correr: quita lo anterior y lo vuelve a agregar.

Uso: /usr/bin/python3 scripts/incrustar-bokun.py
"""
import base64, glob, hashlib, html, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public_html")
os.chdir(ROOT)
rd = lambda p: open(p, encoding="utf-8").read()


def wr(p, s):
    open(p, "w", encoding="utf-8").write(s)


JS = r"""(function () {
  var btn = document.getElementById("tpBook"), sec = document.getElementById("reserva");
  if (!btn || !sec) return;
  var cargado = false;
  btn.setAttribute("aria-controls", "reserva");
  btn.setAttribute("aria-expanded", "false");
  btn.addEventListener("click", function (e) {
    // Ctrl/Cmd/Mayús o botón central: respetar "abrir en otra pestaña".
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.button === 1) return;
    e.preventDefault();
    sec.hidden = false;
    btn.setAttribute("aria-expanded", "true");
    if (!cargado) {
      cargado = true;
      var s = document.createElement("script");
      s.async = true;
      s.src = sec.getAttribute("data-loader");
      s.onerror = function () {
        // Sin widget: dejar a mano el enlace de siempre.
        var f = sec.querySelector(".tp-book-frame");
        var a = document.createElement("a");
        a.className = "btn btn-primary";
        a.href = btn.href; a.target = "_blank"; a.rel = "noopener";
        a.textContent = btn.textContent;
        f.textContent = ""; f.appendChild(a);
      };
      document.body.appendChild(s);
    }
    var h = sec.querySelector("h2");
    if (h) h.focus({ preventScroll: true });
    var quieto = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    sec.scrollIntoView({ behavior: quieto ? "auto" : "smooth", block: "start" });
  });
})();
"""

CSS = """.tp-book{padding-top:0;scroll-margin-top:96px}
.tp-book[hidden]{display:none}
.tp-book h2:focus{outline:none}
.tp-book-frame{background:var(--papel);border-radius:var(--r-md);box-shadow:inset 0 0 0 1px var(--linea);padding:clamp(.5rem,1.5vw,1.25rem);min-height:480px}
.tp-book-frame .btn{width:auto}
"""


def con_hash(nombre, ext, contenido):
    h = base64.urlsafe_b64encode(hashlib.sha256(contenido.encode()).digest())[:8].decode()
    return f"_astro/{nombre}.{h}.{ext}"


for viejo in glob.glob("_astro/reserva.*"):
    os.remove(viejo)
js_path, css_path = con_hash("reserva", "js", JS), con_hash("reserva", "css", CSS)
wr(js_path, JS)
wr(css_path, CSS)

BTN = re.compile(r'<a class="btn btn-primary" id="tpBook" href="https://widgets\.bokun\.io/online-sales/'
                 r'([0-9a-f-]{36})/experience/(\d+)\?([^"]*)"[^>]*>([^<]*)</a>')
tocadas, sin = [], []
for p in sorted(glob.glob("**/index.html", recursive=True)):
    s = rd(p)
    if 'id="tpBook"' not in s:
        continue
    # quitar una versión anterior
    s = re.sub(r'<section class="section tp-book" id="reserva".*?</section>', "", s, flags=re.S)
    s = re.sub(r'<link rel="stylesheet" href="/_astro/reserva\.[^"]+\.css">', "", s)
    s = re.sub(r'<script src="/_astro/reserva\.[^"]+\.js" defer></script>', "", s)
    m = BTN.search(s)
    if not m:
        sin.append(p)  # tour sin Bókun: se deja como está
        wr(p, s)
        continue
    canal, tour, query, texto = m.groups()
    query = html.unescape(query)
    seccion = (
        f'<section class="section tp-book" id="reserva" aria-labelledby="reserva-title" '
        f'data-loader="https://widgets.bokun.io/assets/javascripts/apps/build/BokunWidgetsLoader.js'
        f'?bookingChannelUUID={canal}" hidden><div class="wrap"><div class="section-head">'
        f'<h2 id="reserva-title" class="display" tabindex="-1" data-i18n="js.book">{texto}</h2></div>'
        f'<div class="tp-book-frame"><div class="bokunWidget" '
        f'data-src="https://widgets.bokun.io/online-sales/{canal}/experience-calendar/{tour}'
        f'?{html.escape(query)}"></div></div></div></section>'
    )
    ancla = '<section class="section tp-more"'
    assert s.count(ancla) == 1, p
    s = s.replace(ancla, seccion + ancla, 1)
    assert s.count("</head>") == 1 and s.count("</body>") == 1, p
    s = s.replace("</head>", f'<link rel="stylesheet" href="/{css_path}"></head>', 1)
    s = s.replace("</body>", f'<script src="/{js_path}" defer></script></body>', 1)
    wr(p, s)
    tocadas.append((p, canal[:8], tour, query))

print(js_path, css_path)
print("fichas con widget:", len(tocadas))
for t in tocadas:
    print("  ", *t)
print("fichas sin Bókun (sin cambios):", sin)
