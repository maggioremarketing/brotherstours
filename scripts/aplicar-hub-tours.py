#!/usr/bin/env python3
"""Agrega la página /tours/ (y /en/tours/, /pt/passeios/) sobre la salida compilada de public_html/.

Qué hace, en este orden (se puede volver a correr: no duplica nada):
  1. Registra la página nueva en el mapa de rutas de _astro/site.*.js (para que el cambio de idioma
     no le agregue ?lang=) y renombra el archivo con el hash de su contenido, como haría el build.
  2. Crea las tres páginas a partir de las de sustentabilidad (cabecera, pie y scripts) con las
     tarjetas de tours de cada portada, agrupadas por categoría. No escribe textos nuevos: el
     título, la bajada y las categorías salen de la portada de cada idioma.
  3. Enlaza el menú ("Tours") de todas las páginas que no son la portada, y agrega un enlace "Tours"
     arriba de la lista de tours del pie.
  4. Agrega las tres páginas al sitemap con sus hreflang.

Uso: /usr/bin/python3 scripts/aplicar-hub-tours.py
"""
import base64, glob, hashlib, html, json, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public_html")
os.chdir(ROOT)
HOY = "2026-12-21"
BASE = "https://brotherstours.cl"
HUB = {"es": "/tours/", "en": "/en/tours/", "pt": "/pt/passeios/"}
SLUG = {"es": "tours", "en": "tours", "pt": "passeios"}
HOME = {"es": "index.html", "en": "en/index.html", "pt": "pt/index.html"}
INTERIOR = {"es": "sustentabilidad/index.html", "en": "en/sustainability/index.html",
            "pt": "pt/sustentabilidade/index.html"}
ORDEN = ["montana", "costa", "vino", "ciudad"]
HERO = "/assets/img/embalse-yeso.webp"  # la misma imagen que usa la portada como og:image
rd = lambda p: open(p, encoding="utf-8").read()


def wr(p, s):
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    open(p, "w", encoding="utf-8").write(s)


# ---------- 1. mapa de rutas del JavaScript ----------
js_old = glob.glob("_astro/site.*.js")
assert len(js_old) == 1, js_old
js_old = js_old[0]
js = rd(js_old)
if "tours:{es:`tours`" not in js:
    a = "sust:{es:`sustentabilidad`,en:`sustainability`,pt:`sustentabilidade`}}"
    b = "{key:`sust`,page:`sust`,paths:Object.fromEntries(o.map(e=>[e,d(`sust`,e)]))},"
    assert js.count(a) == 1 and js.count(b) == 1, "el JavaScript cambió: revisar el mapa de rutas"
    js = js.replace(a, "sust:{es:`sustentabilidad`,en:`sustainability`,pt:`sustentabilidade`},"
                       "tours:{es:`tours`,en:`tours`,pt:`passeios`}}")
    js = js.replace(b, b + "{key:`tours`,page:`tours`,paths:Object.fromEntries(o.map(e=>[e,d(`tours`,e)]))},")
    h = base64.urlsafe_b64encode(hashlib.sha256(js.encode()).digest())[:8].decode()
    nuevo = f"_astro/site.{h}.js"
    wr(nuevo, js)
    viejo = os.path.basename(js_old)
    for p in glob.glob("**/*", recursive=True):
        if os.path.isfile(p) and p.endswith((".html", ".js", ".css", ".xml", ".txt")) and p != nuevo:
            s = rd(p)
            if viejo in s:
                wr(p, s.replace(viejo, os.path.basename(nuevo)))
    os.remove(js_old)
    print("JS:", viejo, "->", os.path.basename(nuevo))
JS_ACTUAL = glob.glob("_astro/site.*.js")[0]

# ---------- 2. páginas del hub ----------
def textos(home):
    s = rd(HOME[home])
    g = lambda k: re.search(r'data-i18n="%s">(.*?)<' % re.escape(k), s).group(1)
    cards = re.findall(r'<article class="tour".*?</article>', s, re.S)
    assert len(cards) == 9
    grupos = {}
    for c in cards:
        cat = re.search(r'data-cat="([^"]+)"', c).group(1)
        etiqueta = re.search(r'data-tf="catLabel">(.*?)</span>', c).group(1)
        c = c.replace('data-featured="true"', 'data-featured="false"')
        grupos.setdefault(cat, {"label": etiqueta, "cards": []})["cards"].append(c)
    assert set(grupos) == set(ORDEN), set(grupos)
    return g("tours.eyebrow"), g("tours.title"), g("tours.lede"), grupos


def crear_hub(lang):
    eyebrow, titulo, lede, grupos = textos(lang)
    s = rd(INTERIOR[lang])
    url = BASE + HUB[lang]
    t = html.unescape(titulo) + " | Brothers Tours"
    d = html.unescape(lede)
    # head
    s = re.sub(r"<title>.*?</title>", lambda m: f"<title>{html.escape(t, quote=False)}</title>", s, 1, re.S)
    s = re.sub(r'(<meta name="description" content=")[^"]*"', lambda m: m.group(1) + html.escape(d) + '"', s, 1)
    s = re.sub(r'(<link rel="canonical" href=")[^"]*"', lambda m: m.group(1) + url + '"', s, 1)
    for hl, lg in (("es", "es"), ("en", "en"), ("pt-BR", "pt")):
        s = re.sub(r'(<link rel="alternate" hreflang="%s" href=")[^"]*"' % re.escape(hl),
                   lambda m, lg=lg: m.group(1) + BASE + HUB[lg] + '"', s, 1)
    s = re.sub(r'(<link rel="alternate" hreflang="x-default" href=")[^"]*"',
               lambda m: m.group(1) + BASE + HUB["es"] + '"', s, 1)
    s = re.sub(r'(<meta property="og:url" content=")[^"]*"', lambda m: m.group(1) + url + '"', s, 1)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*"', lambda m: m.group(1) + html.escape(t) + '"', s, 1)
    s = re.sub(r'(<meta property="og:description" content=")[^"]*"', lambda m: m.group(1) + html.escape(d) + '"', s, 1)
    s = re.sub(r'(<meta property="og:image" content=")[^"]*"', lambda m: m.group(1) + BASE + HERO + '"', s, 1)
    # JSON-LD propio: lista de los 9 tours (reemplaza el de sustentabilidad)
    items = []
    for cat in ORDEN:
        for c in grupos[cat]["cards"]:
            href = re.search(r'class="tour-open" href="([^"]+)"', c).group(1)
            name = html.unescape(re.search(r'data-tf="name">(.*?)</a>', c).group(1))
            items.append({"@type": "ListItem", "position": len(items) + 1, "name": name, "url": BASE + href})
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": html.unescape(titulo), "url": url,
          "numberOfItems": len(items), "itemListElement": items}
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', "", s, flags=re.S)
    s = s.replace("</head>", '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script></head>", 1)
    # body
    s = s.replace('<body data-page="sust">', '<body data-page="tours">', 1)
    assert 'data-page="tours"' in s
    assert s.count(' aria-current="page"') == 1, "se esperaba un solo aria-current (el de sustentabilidad)"
    s = s.replace(' aria-current="page"', "")
    s, n_nav = re.subn(r'<a href="[^"]*"( data-i18n="nav\.tours">)', lambda m: f'<a href="{HUB[lang]}" aria-current="page"' + m.group(1), s, 1)
    assert n_nav == 1
    # main
    secciones = ""
    for cat in ORDEN:
        g = grupos[cat]
        secciones += (f'<section class="section" aria-labelledby="hub-{cat}"><div class="wrap">'
                      f'<div class="section-head"><h2 id="hub-{cat}" class="display">{g["label"]}</h2></div>'
                      f'<div class="tours">{"".join(g["cards"])}</div></div></section>')
    hero = (f'<section class="page-hero" data-photo="" style="--photo:url(\'{HERO}\')"><div class="wrap page-hero-inner">'
            f'<p class="eyebrow" data-i18n="tours.eyebrow">{eyebrow}</p>'
            f'<h1 class="display" data-i18n="tours.title">{titulo}</h1>'
            f'<p class="lede" data-i18n="tours.lede">{lede}</p></div>'
            + re.search(r'<svg class="page-ridge".*?</svg>', s, re.S).group(0) + "</section>")
    a = s.index('<main id="contenido">') + len('<main id="contenido">')
    b = s.index("</main>")
    s = s[:a] + hero + secciones + s[b:]
    wr(HUB[lang].strip("/") + "/index.html", s)
    return titulo


for lg in ("es", "en", "pt"):
    print("hub", lg, "->", HUB[lg], "|", crear_hub(lg))

# ---------- 3. menú y pie en el resto de las páginas ----------
home_files = set(HOME.values())
hubs = {HUB[l].strip("/") + "/index.html" for l in HUB}
tocadas = 0
for p in glob.glob("**/index.html", recursive=True):
    if p in home_files:
        continue
    s = rd(p)
    lg = "en" if p.startswith("en/") else "pt" if p.startswith("pt/") else "es"
    n = re.sub(r'<a href="/(?:(?:en|pt)/)?#tours"( data-i18n="nav\.tours">)', lambda m: f'<a href="{HUB[lg]}"' + m.group(1), s)
    if 'data-i18n="nav.tours">' not in n:
        continue
    # pie: enlace "Tours" arriba de la lista de tours
    if f'<a href="{HUB[lg]}" data-i18n="nav.tours"' not in n.split("<footer", 1)[-1]:
        m = re.search(r'<a href="/(?:andes-panoramico|en/andes-day-trip-valle-nevado-farellones|pt/passeio-valle-nevado-farellones)/"', n.split("<footer", 1)[-1])
        if m:
            txt = re.search(r'<a href="[^"]*" (?:aria-current="page" )?data-i18n="nav\.tours">(.*?)</a>', n).group(1)
            pre, post = n.split("<footer", 1)
            post = post.replace(m.group(0), f'<a href="{HUB[lg]}" data-i18n="nav.tours">{txt}</a>' + m.group(0), 1)
            n = pre + "<footer" + post
    if n != s:
        wr(p, n)
        tocadas += 1
print("páginas con menú/pie actualizado:", tocadas)
# portadas: solo el pie (el menú de la portada sigue apuntando a #tours)
for lg, p in HOME.items():
    s = rd(p)
    pre, post = s.split("<footer", 1)
    if f'<a href="{HUB[lg]}" data-i18n="nav.tours"' in post:
        continue
    m = re.search(r'<a href="/(?:andes-panoramico|en/andes-day-trip-valle-nevado-farellones|pt/passeio-valle-nevado-farellones)/"', post)
    txt = re.search(r'data-i18n="nav\.tours">(.*?)</a>', s).group(1)
    post = post.replace(m.group(0), f'<a href="{HUB[lg]}" data-i18n="nav.tours">{txt}</a>' + m.group(0), 1)
    wr(p, pre + "<footer" + post)
    print("pie de la portada", lg)

# ---------- 4. sitemap ----------
sm = rd("sitemap.xml")
if BASE + HUB["es"] not in sm:
    alts = "".join(f'<xhtml:link rel="alternate" hreflang="{hl}" href="{BASE}{HUB[lg]}"/>'
                   for hl, lg in (("es", "es"), ("en", "en"), ("pt-BR", "pt")))
    alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{BASE}{HUB["es"]}"/>'
    nuevas = "".join(f"  <url><loc>{BASE}{HUB[lg]}</loc><lastmod>{HOY}</lastmod>{alts}</url>\n" for lg in HUB)
    wr("sitemap.xml", sm.replace("</urlset>", nuevas + "</urlset>"))
    print("sitemap: +3 URL")
