#!/usr/bin/env python3
"""Genera el blog y las dos políticas en inglés y portugués (rama maggiore).

Entrada: las páginas en español de public_html y traducciones/{en,pt}/*.json (ver extraer-textos-blog.py).
Salida (es idempotente: se borra y se vuelve a escribir lo generado):
  public_html/{en,pt}/blog/<slug>/index.html   13 artículos por idioma
  public_html/{en,pt}/blog/index.html          índice del blog
  public_html/{en,pt}/<política>/index.html    privacidad y viaje
Además:
  - agrega <link rel="alternate" hreflang> a las páginas en español equivalentes,
  - actualiza sitemap.xml con las páginas nuevas y sus alternativas,
  - apunta los enlaces de blog y políticas de las páginas en/pt a sus versiones traducidas.
Las políticas llevan el aviso "publicado en español, su versión vinculante" (versión de cortesía).
Uso: /usr/bin/python3 scripts/generar-blog-traducido.py
"""
import glob, html, json, os, re, shutil

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PUB = os.path.join(BASE, "public_html")
TR = os.path.join(BASE, "traducciones")
SITE = "https://brotherstours.cl"
LANGS = ("en", "pt")
HTML_LANG = {"en": "en", "pt": "pt-BR"}
LOCALE = {"es": "es_CL", "en": "en_US", "pt": "pt_BR"}
HREFLANG = {"es": "es", "en": "en", "pt": "pt-BR"}
MESES = {
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
    "pt": ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"],
}


def leer(p):
    return open(os.path.join(PUB, p), encoding="utf-8").read()


def fecha_larga(iso, lang):
    y, m, d = (int(x) for x in iso.split("-"))
    return f"{MESES['en'][m-1]} {d}, {y}" if lang == "en" else f"{d} de {MESES['pt'][m-1]} de {y}"


# ---------- diccionario de la interfaz (site.js) ----------
def diccionarios():
    js = open(glob.glob(os.path.join(PUB, "_astro/site.*.js"))[0], encoding="utf-8").read()
    pares = [(m.start(), m.group(1), m.group(2)) for m in re.finditer(r'"([\w.\-]+)":`((?:[^`\\]|\\.)*)`', js)]
    marcas = [(m.start(), m.group(1)) for m in re.finditer(r"[{,](es|en|pt):\{ui:", js)]
    assert [l for _, l in marcas] == ["es", "en", "pt"], marcas
    limites = [p for p, _ in marcas] + [js.find(",en:{slug:")]
    out = {}
    for (lang, a, b) in zip(("es", "en", "pt"), limites, limites[1:]):
        out[lang] = {k: v.replace("\\`", "`") for p, k, v in pares if a <= p < b}
    return out


DICT = diccionarios()


def localizar(s, lang):
    d = DICT[lang]
    # data-i18n-attr="attr:key;attr2:key2"
    def attrs(m):
        tag = m.group(0)
        spec = re.search(r'data-i18n-attr="([^"]+)"', tag).group(1)
        for par in spec.split(";"):
            a, _, k = par.partition(":")
            if k in d:
                v = html.escape(d[k], quote=True)
                if re.search(rf'\s{re.escape(a)}="[^"]*"', tag):
                    tag = re.sub(rf'(\s{re.escape(a)}=)"[^"]*"', lambda mm: f'{mm.group(1)}"{v}"', tag, count=1)
                else:
                    tag = tag[:-1] + f' {a}="{v}">'
        return tag
    s = re.sub(r'<[a-z0-9]+\b[^>]*data-i18n-attr="[^"]+"[^>]*>', attrs, s)
    # data-i18n-html
    def vhtml(m):
        k = m.group(3)
        return m.group(1) + (d[k] if k in d else m.group(4)) + m.group(5)
    s = re.sub(r'(<([a-z0-9]+)\b[^>]*data-i18n-html="([^"]+)"[^>]*>)(.*?)(</\2>)',
               lambda m: m.group(1) + (d.get(m.group(3), m.group(4))) + m.group(5), s, flags=re.S)
    # data-i18n (texto plano)
    s = re.sub(r'(<[a-z0-9]+\b[^>]*data-i18n="([^"]+)"[^>]*>)([^<]*)',
               lambda m: m.group(1) + (d[m.group(2)] if m.group(2) in d else m.group(3)), s)
    return s


# ---------- mapa de rutas entre idiomas ----------
def mapa_rutas(art):
    """ruta es -> {en, pt} para tours, hubs, sustentabilidad (sitemap) + blog + políticas."""
    sm = leer("sitemap.xml")
    rutas = {}
    for blk in re.findall(r"<url>.*?</url>", sm, re.S):
        alts = dict(re.findall(r'hreflang="([^"]+)" href="https://brotherstours\.cl([^"]*)"', blk))
        if "es" in alts and "en" in alts and "pt-BR" in alts:
            rutas[alts["es"]] = {"es": alts["es"], "en": alts["en"], "pt": alts["pt-BR"]}
    rutas["/"] = {"es": "/", "en": "/en/", "pt": "/pt/"}
    rutas["/blog/"] = {"es": "/blog/", "en": "/en/blog/", "pt": "/pt/blog/"}
    for slug, d in art.items():
        rutas[f"/blog/{slug}/"] = {"es": f"/blog/{slug}/", "en": f"/en/blog/{d['en']['url_slug']}/", "pt": f"/pt/blog/{d['pt']['url_slug']}/"}
    for slug in ("politica-de-privacidad", "politicas-de-viaje"):
        t = {l: json.load(open(f"{TR}/{l}/{slug}.json", encoding="utf-8")) for l in LANGS}
        rutas[f"/{slug}/"] = {"es": f"/{slug}/", "en": f"/en/{t['en']['url_slug']}/", "pt": f"/pt/{t['pt']['url_slug']}/"}
    return rutas


def _fix_links(s, lang, rutas):
    def f(m):
        url = m.group(1)
        if not url.startswith("/") or url.startswith("//"):
            return m.group(0)
        mm = re.match(r"([^?#]*)(\?[^#]*)?(#.*)?$", url)
        path, frag = mm.group(1), mm.group(3) or ""
        if path in rutas:
            return f'href="{rutas[path][lang]}{frag}"'
        return m.group(0)
    return re.sub(r'href="([^"]*)"', f, s)


def alternates(grupo):
    """grupo: {es,en,pt} rutas -> bloque de <link rel=alternate>."""
    out = "".join(f'<link rel="alternate" hreflang="{HREFLANG[l]}" href="{SITE}{grupo[l]}">' for l in ("es", "en", "pt"))
    return out + f'<link rel="alternate" hreflang="x-default" href="{SITE}{grupo["es"]}">'


def cabecera(s, lang, grupo, title, desc, extra_json=None):
    url = SITE + grupo[lang]
    s = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">', "", s)
    s = re.sub(r'<html lang="es">', f'<html lang="{HTML_LANG[lang]}">', s, 1)
    s = re.sub(r"<title>[^<]*</title>", f"<title>{html.escape(title, quote=False)}</title>", s, 1)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{html.escape(desc)}">', s, 1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">' + alternates(grupo), s, 1)
    s = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', s, 1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{html.escape(title)}">', s, 1)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{html.escape(desc)}">', s, 1)
    s = s.replace('<meta property="og:locale" content="es_CL">', f'<meta property="og:locale" content="{LOCALE[lang]}">')
    return s


def jsonld(s, lang, grupo, h1, desc):
    def f(m):
        j = json.loads(m.group(1))
        if j.get("@type") == "BlogPosting":
            j["headline"], j["description"], j["inLanguage"] = h1, desc, HTML_LANG[lang]
            j["mainEntityOfPage"] = SITE + grupo[lang]
        return '<script type="application/ld+json">' + json.dumps(j, ensure_ascii=False, separators=(",", ":")) + "</script>"
    return re.sub(r'<script type="application/ld\+json">(.*?)</script>', f, s, flags=re.S)


def quitar_lang_es(s):
    return s.replace(' lang="es"', "")


def main():
    fuentes = {os.path.basename(p)[:-5]: json.load(open(p, encoding="utf-8")) for p in glob.glob(f"{TR}/origen/*.json")}
    arts = {k: v for k, v in fuentes.items() if v["tipo"] == "articulo"}
    for k in arts:
        for l in LANGS:
            p = f"{TR}/{l}/{k}.json"
            assert os.path.exists(p), f"falta {p}"
            arts[k][l] = json.load(open(p, encoding="utf-8"))
    art = {k: {"es": v, "en": v["en"], "pt": v["pt"]} for k, v in arts.items()}
    rutas = mapa_rutas(art)

    # limpiar lo generado
    for l in LANGS:
        shutil.rmtree(f"{PUB}/{l}/blog", ignore_errors=True)
        for slug in ("politica-de-privacidad", "politicas-de-viaje"):
            d = json.load(open(f"{TR}/{l}/{slug}.json", encoding="utf-8"))
            shutil.rmtree(f"{PUB}/{l}/{d['url_slug']}", ignore_errors=True)

    orden = sorted(arts, key=lambda k: arts[k]["fecha"], reverse=True)  # más reciente primero
    for l in LANGS:
        # ---------- artículos ----------
        for slug, a in arts.items():
            t = a[l]
            s = leer(f"blog/{slug}/index.html")
            g = rutas[f"/blog/{slug}/"]
            s = cabecera(s, l, g, t["title"], t["description"])
            s = jsonld(s, l, g, t["h1"], t["description"])
            s = re.sub(r'<h1 class="display" lang="es">.*?</h1>', f'<h1 class="display">{t["h1"]}</h1>', s, 1, flags=re.S)
            s = re.sub(r'<time datetime="([^"]+)">[^<]*</time>', lambda m: f'<time datetime="{m.group(1)}">{fecha_larga(m.group(1), l)}</time>', s, 1)
            s = s.replace('<p class="note" data-i18n="blog.esOnly"></p>', "")
            s = re.sub(r'<article class="prose" lang="es">.*?</article>', lambda m: '<article class="prose">' + quitar_lang_es(t["article_html"]) + "</article>", s, 1, flags=re.S)
            # navegación entre entradas: títulos traducidos
            def nav(m):
                href = m.group(1)
                ms = re.match(r"/blog/([^/]+)/", href)
                if ms and ms.group(1) in arts:
                    return f'<a class="{m.group(0).split(chr(34))[1]}" href="{href}">' + m.group(2) + f'<span>{arts[ms.group(1)][l]["h1"]}</span></a>'
                return m.group(0)
            s = re.sub(r'<a class="is-(?:newer|older)" href="([^"]+)">(<small[^>]*>[^<]*</small>)<span lang="es">[^<]*</span></a>', nav, s)
            s = _fix_links(s, l, rutas)
            s = localizar(s, l)
            s = quitar_lang_es(s)
            ruta = rutas[f"/blog/{slug}/"][l]
            os.makedirs(PUB + ruta, exist_ok=True)
            open(PUB + ruta + "index.html", "w", encoding="utf-8").write(s)

        # ---------- índice ----------
        s = leer("blog/index.html")
        g = rutas["/blog/"]
        titulo = {"en": "Travel Blog Chile | Brothers Tours", "pt": "Blog de Turismo no Chile | Brothers Tours"}[l]
        desc = {
            "en": "Guides, facts and news for exploring Chile from Santiago: coast, snow, hot springs and vineyards.",
            "pt": "Guias, dados e novidades para conhecer o Chile a partir de Santiago: costa, neve, termas e vinícolas.",
        }[l]
        s = cabecera(s, l, g, titulo, desc)
        def card(m):
            li = m.group(0)
            ms = re.search(r'href="/blog/([^/]+)/"', li)
            if not ms or ms.group(1) not in arts:
                return li
            a = arts[ms.group(1)]
            t = a[l]
            li = re.sub(r'(<h2) lang="es">(<a href=")[^"]*(">).*?(</a></h2>)', lambda mm: f'{mm.group(1)}>{mm.group(2)}{rutas["/blog/" + ms.group(1) + "/"][l]}{mm.group(3)}{t["h1"]}{mm.group(4)}', li, 1, flags=re.S)
            li = re.sub(r'<p class="excerpt" lang="es">.*?</p>', f'<p class="excerpt">{t["description"]}</p>', li, 1, flags=re.S)
            li = re.sub(r'<time datetime="([^"]+)">[^<]*</time>', lambda mm: f'<time datetime="{mm.group(1)}">{fecha_larga(mm.group(1), l)}</time>', li, 1)
            li = re.sub(r'(<img [^>]*?) alt="[^"]*"', lambda mm: mm.group(1) + f' alt="{html.escape(t["h1"])}"', li, 1)
            return li
        s = re.sub(r'<li class="post-card[^>]*>.*?</li>', card, s, flags=re.S)
        s = _fix_links(s, l, rutas)
        s = localizar(s, l)
        s = quitar_lang_es(s)
        os.makedirs(PUB + g[l], exist_ok=True)
        open(PUB + g[l] + "index.html", "w", encoding="utf-8").write(s)

        # ---------- políticas ----------
        for slug in ("politica-de-privacidad", "politicas-de-viaje"):
            t = json.load(open(f"{TR}/{l}/{slug}.json", encoding="utf-8"))
            g = rutas[f"/{slug}/"]
            s = leer(f"{slug}/index.html")
            s = cabecera(s, l, g, t["title"], t["description"])
            for anchor, label in t["toc"]:
                s = re.sub(rf'(<a href="{re.escape(anchor)}") lang="es">[^<]*</a>', lambda m: f'{m.group(1)}>{label}</a>', s, 1)
            doc = quitar_lang_es(t["doc_html"])
            nota = '<p class="note" data-i18n="legal.esOnly"></p>'
            doc = doc.replace("</header>", nota + "</header>", 1) if doc.lstrip().startswith("<header") else nota + doc
            s = re.sub(r'(<div class="doc">).*?(</div></div></section></main>)', lambda m: m.group(1) + doc + m.group(2), s, 1, flags=re.S)
            s = _fix_links(s, l, rutas)
            s = localizar(s, l)
            s = quitar_lang_es(s)
            os.makedirs(PUB + g[l], exist_ok=True)
            open(PUB + g[l] + "index.html", "w", encoding="utf-8").write(s)

    # ---------- páginas en español: hreflang ----------
    for es_ruta in [f"/blog/{k}/" for k in arts] + ["/blog/", "/politica-de-privacidad/", "/politicas-de-viaje/"]:
        p = PUB + es_ruta + "index.html"
        s = open(p, encoding="utf-8").read()
        s = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">', "", s)
        s = re.sub(r'(<link rel="canonical" href="[^"]*">)', lambda m: m.group(1) + alternates(rutas[es_ruta]), s, 1)
        open(p, "w", encoding="utf-8").write(s)

    # ---------- enlaces de las páginas en/pt existentes (blog y políticas) ----------
    pend = {"/blog/": rutas["/blog/"], "/politica-de-privacidad/": rutas["/politica-de-privacidad/"], "/politicas-de-viaje/": rutas["/politicas-de-viaje/"]}
    for l in LANGS:
        for p in glob.glob(f"{PUB}/{l}/**/index.html", recursive=True):
            rel = os.path.relpath(p, PUB)
            if rel.startswith(f"{l}/blog/") or any(rel == f"{l}/{json.load(open(f'{TR}/{l}/{sl}.json'))['url_slug']}/index.html" for sl in ("politica-de-privacidad", "politicas-de-viaje")):
                continue
            s = open(p, encoding="utf-8").read()
            n = re.sub(r'href="(/(?:blog|politica-de-privacidad|politicas-de-viaje)/)\?lang=' + l + r'(#[^"]*)?"',
                       lambda m: f'href="{pend[m.group(1)][l]}{m.group(2) or ""}"', s)
            if n != s:
                open(p, "w", encoding="utf-8").write(n)

    # ---------- sitemap ----------
    sm = leer("sitemap.xml")
    sm = re.sub(r"\n?  <url>(?:(?!</url>).)*</url><!--gen-->", "", sm, flags=re.S)
    grupos = [rutas[f"/blog/{k}/"] for k in orden] + [rutas["/blog/"], rutas["/politica-de-privacidad/"], rutas["/politicas-de-viaje/"]]
    nuevas = []
    for g in grupos:
        alts = "".join(f'<xhtml:link rel="alternate" hreflang="{HREFLANG[l]}" href="{SITE}{g[l]}"/>' for l in ("es", "en", "pt"))
        alts += f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{g["es"]}"/>'
        for l in LANGS:
            nuevas.append(f"  <url><loc>{SITE}{g[l]}</loc><lastmod>2026-12-22</lastmod><priority>0.5</priority>{alts}</url><!--gen-->")
        # el original en español: agregar alternativas si no las tiene
        sm = re.sub(rf"(<url><loc>{re.escape(SITE + g['es'])}</loc>(?:(?!</url>).)*?)(</url>)",
                    lambda m: m.group(0) if "xhtml:link" in m.group(1) else m.group(1) + alts + m.group(2), sm, 1, flags=re.S)
    sm = sm.replace("</urlset>", "\n".join(nuevas) + "\n</urlset>")
    open(f"{PUB}/sitemap.xml", "w", encoding="utf-8").write(sm)
    print("generado:", len(arts) * 2, "articulos,", 2, "indices,", 4, "politicas")


main()
