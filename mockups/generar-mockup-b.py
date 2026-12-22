#!/usr/bin/env python3
"""Mockup de la dirección B ("del mar a los 2.880") para la portada de Brothers Tours.

Es una maqueta de revisión, NO se sube al sitio. Textos, precios, altitudes y reseñas salen
literalmente del sitio actual; lo único nuevo es la presentación. Las alturas ordenan la página:
los tours van en un libro de ruta por altitud y un gráfico de dispersión (x = longitud de cada
tour, y = altitud) hace de hilo conductor.

Uso: /usr/bin/python3 mockups/generar-mockup-b.py <assets-base> <salida.html>
  p. ej. ../public_html/assets  mockups/b.html            (para verlo desde el repo)
        /brotherstours/assets   /tmp/pv_out/mockup-b/index.html   (para la vista previa)
"""
import html, sys

ASSETS = sys.argv[1]
OUT = sys.argv[2]
SITE = "https://brotherstours.cl"

# (nombre, categoria, bajada, altitud_texto, altitud_orden, duracion, precio, foto, href, lon, alt_punto)
TOURS = [
    ("Papudo: cabalgata costera y pingüinos", "Costa y fauna", "Pingüinos de Humboldt y cabalgata frente al Pacífico", "0", 0, "≈ 2 h desde Santiago", "Desde US$100 por adulto", "papudo-costa-1.webp", "/zapallar-papudo-pinguinos-de-humboldt-y-cabalgata/", 71.45, 0),
    ("Papudo de invierno: pingüinos y cabalgata", "Costa y fauna", "Navegación a Isla Lobos y cabalgata frente al Pacífico, para tu grupo", "0", 0, "≈ 2 h desde Santiago", "Desde US$95 por grupo", "pinguinos.webp", "/tour-papudo-invierno-pinguinos/", 71.45, 0),
    ("Valparaíso + Viña del Mar", "Ciudad", "Cerros bohemios y la Ciudad Jardín en un solo día", "0–300", 0, "≈ 1 h 40 desde Santiago", "Desde US$90 por adulto", "valparaiso.webp", "/valparaiso-vina-del-mar/", 71.62, 150),
    ("Wine tasting Casablanca", "Viñedos", "Veramonte y Casas del Bosque, en el valle de los blancos frescos", "≈ 250", 250, "≈ 1 h desde Santiago", "Desde US$200 por adulto", "casas-del-bosque.webp", "/wine-tasting-casablanca/", 71.42, 250),
    ("Santiago a pie: historia y cultura", "Ciudad", "Medio día por el centro histórico, de Plaza de Armas a Lastarria", "570", 570, "Encuentro en Plaza de Armas", "Desde US$27 por adulto", "walking-1.webp", "/tour-santiago-a-pie/", 70.65, 570),
    ("Andes panorámico", "Montaña", "Tu primer día en la nieve, muy cerca de Santiago", "2.400–2.700", 2400, "≈ 1 h 30 desde Santiago", "Desde US$60 por adulto", "andes-invierno.webp", "/andes-panoramico/", 70.32, 2550),
    ("Embalse El Yeso + picnic", "Montaña", "La joya turquesa del Cajón del Maipo", "≈ 2.500", 2500, "≈ 2 h 30 desde Santiago", "Desde US$55 por adulto", "embalse-yeso.webp", "/tour-embalse-el-yeso/", 70.083, 2500),
    ("El Yeso + Termas de Colina", "Montaña", "Embalse, pozones termales y picnic en un mismo día", "≈ 2.500", 2500, "≈ 3 h desde Santiago", "Desde US$95 por adulto", "termas-colina.webp", "/tour-el-yeso-termas-de-colina/", 69.98, 2500),
    ("Portillo + Laguna del Inca", "Montaña", "La leyenda de los Andes, junto a la frontera con Argentina", "2.880", 2880, "≈ 2 h 30 desde Santiago", "Desde US$80 por adulto", "portillo.webp", "/tour-portillo-laguna-del-inca/", 70.13, 2880),
]
TOURS.sort(key=lambda t: t[4])


def esc(s):
    return html.escape(s, quote=True)


# ---- Gráfico de dispersión: longitud (x) y altitud (y), una marca por tour ----
W, H = 1240, 330
PADL, PADR, PADT, PADB = 70, 20, 28, 46
x0, x1 = 71.75, 69.8


def px(lon):
    return PADL + (x0 - lon) / (x0 - x1) * (W - PADL - PADR)


def py(alt):
    return PADT + (1 - alt / 3000) * (H - PADT - PADB)


grid = ""
for a in (0, 1000, 2000, 3000):
    y = py(a)
    lab = "0 m" if a == 0 else f"{a:,}".replace(",", ".") + " m"
    grid += f'<line x1="{PADL}" x2="{W-PADR}" y1="{y:.1f}" y2="{y:.1f}" class="g"/><text x="{PADL-12}" y="{y+5:.1f}" text-anchor="end" class="ax">{lab}</text>'

# por punto: (anclaje, dx, dy) del nombre y de la altura (la altura va encima del punto)
label_pos = {
    "Papudo": (("start", 12, 26), ("end", 4, -14)),
    "Valparaíso": (("middle", 0, 28), ("middle", 0, -14)),
    "Casablanca": (("start", 12, 5), ("start", -4, -14)),
    "Santiago": (("start", 12, 5), ("middle", 0, -14)),
    "Andes panorámico": (("end", -12, 5), ("end", 6, -14)),
    "Portillo": (("end", -12, 5), ("middle", 0, -14)),
    "El Yeso": (("middle", 0, 26), ("end", 4, -14)),
    "Termas de Colina": (("start", 12, 5), ("start", -4, -14)),
}
pts = [
    ("Papudo", 71.45, 0, "0 m"), ("Valparaíso", 71.62, 150, "0–300 m"), ("Casablanca", 71.42, 250, "250 m"),
    ("Santiago", 70.65, 570, "570 m"), ("Andes panorámico", 70.32, 2550, "2.400–2.700 m"),
    ("Portillo", 70.13, 2880, "2.880 m"), ("El Yeso", 70.083, 2500, "2.500 m"), ("Termas de Colina", 69.98, 2500, "2.500 m"),
]
dots = ""
for name, lon, alt, txt in pts:
    cx, cy = px(lon), py(alt)
    (anc, dx, dy), (aanc, adx, ady) = label_pos[name]
    peak = " peak" if name == "Portillo" else ""
    dots += (
        f'<line x1="{cx:.1f}" x2="{cx:.1f}" y1="{cy:.1f}" y2="{py(0):.1f}" class="drop{peak}"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="6" class="dot{peak}"/>'
        f'<text x="{cx+adx:.1f}" y="{cy+ady:.1f}" text-anchor="{aanc}" class="pa{peak}">{esc(txt)}</text>'
        f'<text x="{cx+dx:.1f}" y="{cy+dy:.1f}" text-anchor="{anc}" class="pl">{esc(name)}</text>'
    )
CHART = f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Altitud de cada tour según su longitud, del Pacífico a la cordillera">{grid}{dots}<text x="{PADL}" y="{H-12}" class="ax">Pacífico</text><text x="{W-PADR}" y="{H-12}" text-anchor="end" class="ax">Cordillera</text></svg>'

# ---- Libro de ruta ----
rows = ""
for name, cat, tag, alt, _, dur, price, img, href, _, _ in TOURS:
    peak = " is-peak" if alt == "2.880" else ""
    if "–" in alt:
        peak += " is-range"
    rows += f"""
    <li class="row{peak}"><a href="{SITE}{href}">
      <span class="alt"><b>{alt}</b><i>m s.n.m.</i></span>
      <span class="what"><small>{esc(cat)}</small><strong>{esc(name)}</strong><em>{esc(tag)}</em></span>
      <span class="meta">{esc(dur)}</span>
      <span class="price">{esc(price)}</span>
      <img src="{ASSETS}/img/{img}" alt="" width="180" height="120" loading="lazy">
    </a></li>"""

VIDS = [
    ("X4M6JHCF96A", "Montaña", "Embalse El Yeso, la joya del Cajón del Maipo", "Desde US$55"),
    ("1IGYCi15ZgA", "Costa", "Zapallar & Papudo: pingüinos de Humboldt y cabalgata", "Desde US$100"),
    ("zyk3VhBa5gk", "Montaña", "Portillo & Laguna del Inca", "Desde US$80"),
    ("G2KUGzOZFso", "Invierno", "Andes panorámico: la cordillera como nunca", "Desde US$60"),
    ("OIZ9dGo8AGA", "Viñedos", "Tour viñedos: Maipo & Casablanca", "Desde US$200"),
]
vlist = "".join(
    f'<li><a href="https://www.youtube.com/watch?v={i}"><small>{c}</small><strong>{esc(t)}</strong><span>{p}</span></a></li>'
    for i, c, t, p in VIDS
)

PAGE = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Mockup B · Brothers Tours</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@600;800&family=Onest:wght@400;500;600&display=swap">
<style>
:root{{--ink:#0f2233;--ink2:#44576a;--paper:#f3f6f7;--line:#d2dce2;--accent:#c24a22;--wrap:1240px;--pad:clamp(1.1rem,.6rem + 2.4vw,2.5rem);--disp:"Big Shoulders Display","Arial Narrow",sans-serif;--body:Onest,system-ui,sans-serif}}
*{{box-sizing:border-box;margin:0}}
body{{font:400 1.05rem/1.55 var(--body);color:var(--ink);background:var(--paper);-webkit-font-smoothing:antialiased}}
a{{color:inherit}} img{{display:block;max-width:100%}}
.wrap{{width:min(100% - 2*var(--pad),var(--wrap));margin-inline:auto}}
.mk-note{{background:#fff;border-bottom:1px solid var(--line);font-size:.85rem;padding:.45rem var(--pad);color:var(--ink2)}}
header.bar{{background:var(--ink);color:#fff}}
header.bar .wrap{{display:flex;align-items:center;justify-content:space-between;min-height:62px;gap:1rem}}
.brand{{font:800 1.3rem var(--disp);letter-spacing:.04em;text-transform:uppercase;text-decoration:none}}
.bar nav{{display:flex;gap:.2rem;font-size:.95rem;font-weight:500}} .bar nav a{{padding:.6rem .7rem;text-decoration:none}}
.btn{{display:inline-flex;align-items:center;min-height:44px;padding:0 1.6rem;background:var(--accent);color:#fff;border-radius:2px;font-weight:600;text-decoration:none}}
/* hero: foto a la izquierda, bloque de tinta plano a la derecha */
.hero{{display:grid;grid-template-columns:minmax(0,1.75fr) minmax(0,1fr);min-height:min(78svh,760px);background:var(--ink);color:#fff}}
.hero .ph{{position:relative}} .hero .ph img{{width:100%;height:100%;object-fit:cover;object-position:34% 45%}}
.hero .tx{{padding:clamp(2rem,5vw,4.5rem) clamp(1.5rem,3.5vw,3.5rem);display:flex;flex-direction:column;justify-content:center;gap:1.3rem}}
.hero .k{{font-weight:500;color:#ffffffd9}}
.hero h1{{font:800 clamp(3rem,1rem + 4.4vw,5.4rem)/.94 var(--disp);text-transform:uppercase}}
.hero p.l{{max-width:34ch;color:#fff}}
.hero .go{{display:flex;gap:1.6rem;align-items:center;flex-wrap:wrap}}
.hero .go a.t{{color:#fff;text-underline-offset:6px}}
.hero .r{{border-top:1px solid #ffffff40;padding-top:1rem;font-size:.95rem;color:#ffffffd9}}
/* tira de altitudes */
.strip{{background:var(--ink);color:#fff;border-top:1px solid #ffffff22}}
.strip ul{{list-style:none;padding:0;display:grid;grid-template-columns:repeat(5,1fr)}}
.strip li{{padding:1.4rem 1rem 1.5rem 0;border-left:1px solid #ffffff2e;padding-left:1.1rem}}
.strip li:first-child{{border-left:0;padding-left:0}}
.strip b{{display:block;font:800 clamp(2.4rem,1rem + 3.6vw,4.2rem)/.9 var(--disp)}} .strip b small{{font:500 .9rem var(--body);margin-left:.3rem;opacity:.75}}
.strip span{{font-size:.95rem;opacity:.85}}
.strip li.top b{{color:#fff;box-shadow:inset 0 -6px 0 var(--accent);width:fit-content}}
/* secciones */
section{{padding-block:clamp(3rem,6vw,5.5rem)}}
.eb{{font-weight:500;color:var(--ink2);margin-bottom:.8rem}}
h2{{font:800 clamp(2.2rem,1rem + 3.6vw,4rem)/.95 var(--disp);text-transform:uppercase;max-width:18ch}}
.lede{{max-width:52ch;color:var(--ink2);margin-top:1rem}}
/* gráfico */
.chart{{margin-top:2.2rem;border-top:1px solid var(--ink);padding-top:1rem}}
.chart svg{{width:100%;height:auto}}
.g{{stroke:var(--line);stroke-width:1}} .ax{{font:500 13px var(--body);fill:var(--ink2)}}
.drop{{stroke:var(--ink);stroke-width:1;opacity:.28}} .drop.peak{{stroke:var(--accent);opacity:.8}}
.dot{{fill:var(--ink)}} .dot.peak{{fill:var(--accent)}}
.pl{{font:500 14px var(--body);fill:var(--ink2);paint-order:stroke;stroke:var(--paper);stroke-width:4px}}
.pa{{font:700 15px var(--body);fill:var(--ink);paint-order:stroke;stroke:var(--paper);stroke-width:4px}} .pa.peak{{fill:var(--accent)}}
/* libro de ruta */
.ledger{{list-style:none;padding:0;margin-top:2.4rem;border-top:2px solid var(--ink)}}
.row{{border-bottom:1px solid var(--line)}}
.row a{{display:grid;grid-template-columns:minmax(9rem,13rem) minmax(0,1fr) 11rem 11rem 180px;gap:1.6rem;align-items:center;padding:1.2rem 0;text-decoration:none}}
.row a:hover{{background:#fff}}
.alt b{{display:block;font:800 clamp(2.6rem,1.4rem + 3vw,4.4rem)/.9 var(--disp);font-variant-numeric:tabular-nums}}
.alt i{{font:500 .85rem var(--body);font-style:normal;color:var(--ink2)}}
.row.is-range .alt b{{font-size:clamp(1.9rem,1rem + 1.5vw,2.7rem);white-space:nowrap}}
.row.is-peak .alt b{{box-shadow:inset 0 -6px 0 var(--accent);width:fit-content}}
.what{{display:grid;gap:.15rem}} .what small{{color:var(--ink2);font-size:.85rem}}
.what strong{{font:800 1.7rem/1 var(--disp);text-transform:uppercase}} .what em{{font-style:normal;color:var(--ink2);font-size:.98rem}}
.meta{{font-size:.92rem;color:var(--ink2)}} .price{{font-weight:600}}
.row img{{width:180px;height:120px;object-fit:cover;border-radius:2px}}
/* cita */
.quote{{background:var(--ink);color:#fff}}
.quote .wrap{{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:clamp(2rem,5vw,5rem);align-items:end}}
.n{{font:800 clamp(7rem,4rem + 12vw,15rem)/.8 var(--disp)}}
.n small{{display:block;font:500 1rem/1.4 var(--body);margin-top:1rem;opacity:.85}}
blockquote p{{font:600 clamp(1.5rem,1rem + 1.6vw,2.4rem)/1.2 var(--body);max-width:30ch}}
blockquote footer{{margin-top:1.4rem;opacity:.8;font-size:.95rem}}
/* nosotros */
.about .wrap{{display:grid;grid-template-columns:minmax(0,4fr) minmax(0,7fr);gap:clamp(2rem,5vw,5rem);align-items:start}}
.about figure img{{width:100%;aspect-ratio:9/12;object-fit:cover;object-position:50% 30%;border-radius:2px}}
.about figcaption{{font-size:.85rem;color:var(--ink2);margin-top:.6rem}}
.about h2{{max-width:16ch}}
.pull{{font:800 clamp(1.4rem,1rem + 1.2vw,2rem)/1.05 var(--disp);text-transform:uppercase;margin-top:1.6rem;max-width:26ch}}
.team{{list-style:none;padding:0;margin-top:2rem;border-top:1px solid var(--ink)}}
.team li{{display:flex;justify-content:space-between;gap:1rem;padding:.8rem 0;border-bottom:1px solid var(--line)}}
.team span{{color:var(--ink2)}}
/* videos */
.vids .wrap{{display:grid;grid-template-columns:minmax(0,4fr) minmax(0,7fr);gap:clamp(2rem,5vw,5rem);align-items:start}}
.player{{position:relative;display:block}} .player img{{width:100%;aspect-ratio:9/14;object-fit:cover;border-radius:2px}}
.player b{{position:absolute;left:1rem;bottom:1rem;display:grid;place-items:center;width:56px;height:56px;background:var(--accent);color:#fff;border-radius:2px;font-size:1.3rem}}
.vl{{list-style:none;padding:0;margin-top:1.6rem;border-top:2px solid var(--ink)}}
.vl a{{display:grid;grid-template-columns:7rem 1fr auto;gap:1rem;align-items:baseline;padding:1rem 0;border-bottom:1px solid var(--line);text-decoration:none}}
.vl small{{color:var(--ink2)}} .vl strong{{font:800 1.35rem/1.05 var(--disp);text-transform:uppercase}} .vl span{{font-weight:600}}
/* como reservar */
.how dl{{margin-top:2rem;border-top:2px solid var(--ink)}}
.how div{{display:grid;grid-template-columns:14rem 1fr;gap:2rem;padding:1.1rem 0;border-bottom:1px solid var(--line)}}
.how dt{{font:800 1.5rem/1 var(--disp);text-transform:uppercase}} .how dd{{color:var(--ink2);max-width:60ch}}
.close{{background:var(--ink);color:#fff}} .close .wrap{{display:flex;justify-content:space-between;align-items:center;gap:2rem;flex-wrap:wrap}}
.close h2{{max-width:16ch}}
@media (max-width:1080px){{
  .hero{{grid-template-columns:1fr}} .hero .ph{{aspect-ratio:16/10}} .hero .tx{{padding-block:1.6rem 2.4rem}}
  .row a{{grid-template-columns:minmax(7rem,9rem) minmax(0,1fr) 150px;gap:1rem}} .row .meta,.row .price{{grid-column:2}} .row img{{grid-column:3;grid-row:1/4;width:150px;height:100px}}
  .quote .wrap,.about .wrap,.vids .wrap{{grid-template-columns:1fr}}
  .how div{{grid-template-columns:1fr;gap:.3rem}} .bar nav{{display:none}}
}}
@media (max-width:640px){{
  .strip ul{{grid-template-columns:repeat(2,1fr)}} .strip li:nth-child(odd){{border-left:0;padding-left:0}}
  .row a{{grid-template-columns:1fr 96px}} .row .alt,.row .what,.row .meta,.row .price{{grid-column:1}} .row img{{grid-column:2;grid-row:1/3;width:96px;height:96px}}
  .vl a{{grid-template-columns:1fr auto}} .vl small{{display:none}}
}}
</style></head><body>
<div class="mk-note">Mockup de la dirección B, solo portada. Textos, precios, altitudes y reseñas son los del sitio actual; solo cambia la presentación. No es el sitio.</div>
<header class="bar"><div class="wrap"><a class="brand" href="#">Brothers Tours</a>
<nav><a href="#tours">Tours</a><a href="#videos">Videos</a><a href="#nosotros">Nosotros</a><a href="#resenas">Reseñas</a><a href="#">Sustentabilidad</a><a href="#">Blog</a><a href="#contacto">Contacto</a></nav>
<a class="btn" href="#contacto">Reservar</a></div></header>

<div class="hero">
  <div class="ph"><img src="{ASSETS}/img/embalse-yeso.webp" alt="Grupo de Brothers Tours frente al Embalse El Yeso, con la cordillera nevada de fondo" width="1600" height="900"></div>
  <div class="tx">
    <p class="k">Tours desde Santiago de Chile</p>
    <h1>De la costa a la cordillera en un día</h1>
    <p class="l">Pingüinos en el Pacífico, viñas en Casablanca y lagunas a 2.880 metros. Salimos desde Santiago con grupos pequeños y guías que conocen cada curva.</p>
    <div class="go"><a class="btn" href="#tours">Ver los 9 tours</a><a class="t" href="#">Hablemos por WhatsApp</a></div>
    <p class="r">Excelente · 127 reseñas en Google</p>
  </div>
</div>
<div class="strip"><div class="wrap"><ul>
  <li><b>0<small>m</small></b><span>Papudo</span></li>
  <li><b>250<small>m</small></b><span>Casablanca</span></li>
  <li><b>570<small>m</small></b><span>Santiago</span></li>
  <li><b>2.500<small>m</small></b><span>Embalse El Yeso</span></li>
  <li class="top"><b>2.880<small>m</small></b><span>Portillo</span></li>
</ul></div></div>

<section id="tours"><div class="wrap">
  <p class="eb">Tours disponibles</p>
  <h2>Tours de día completo desde Santiago</h2>
  <p class="lede">9 experiencias desde Santiago: excursiones de día completo y un recorrido a pie por el centro histórico.</p>
  <div class="chart">{CHART}</div>
  <ol class="ledger">{rows}
  </ol>
</div></section>

<section class="quote" id="resenas"><div class="wrap">
  <p class="n" aria-label="127 reseñas en Google">127<small>reseñas en Google · Excelente</small></p>
  <blockquote><p>“Ver los pingüinos fue algo muy especial y emocionante. Todo estuvo bien organizado; la guía Nati fue un amor, muy cercana y siempre atenta. Y el chofer, un 7 también.”</p>
  <footer>Madais Molina · Zapallar + Papudo · Google · 06/02/2026</footer></blockquote>
</div></section>

<section class="about" id="nosotros"><div class="wrap">
  <figure><img src="{ASSETS}/video/Qd_mnvuu1BM-v.webp" alt="" width="540" height="960"><figcaption>Foto provisoria (video del sitio). Falta el retrato de los hermanos.</figcaption></figure>
  <div>
    <p class="eb">Nosotros</p>
    <h2>Agencia de turismo chilena, de dos hermanos</h2>
    <p class="lede">Philippe y Juan de Dios Du Monceau fundaron Brothers Tours para mostrar la zona central de Chile como la recorren ellos: en grupos pequeños, sin apuro y con guías comprometidos. Cada ruta combina paisaje, actividad al aire libre y comida local.</p>
    <p class="pull">Crear experiencias que conecten a las personas con la naturaleza, la cultura y la historia local.</p>
    <ul class="team"><li>Philippe Du Monceau <span>CEO y cofundador</span></li><li>Juan de Dios Du Monceau <span>Gerente y cofundador</span></li><li>Natalia Vergara <span>Jefa de operaciones y guía</span></li><li>Maximiliano Villalba <span>Fotógrafo y biólogo</span></li></ul>
  </div>
</div></section>

<section class="vids" id="videos" style="background:#fff"><div class="wrap">
  <a class="player" href="https://www.youtube.com/watch?v=X4M6JHCF96A"><img src="{ASSETS}/video/X4M6JHCF96A-v.webp" alt="Video: Embalse El Yeso, la joya del Cajón del Maipo" width="540" height="960"><b>▶</b></a>
  <div>
    <p class="eb">Míralo antes de ir</p>
    <h2>Videos de nuestros tours en Chile</h2>
    <p class="lede">Videos reales de nuestras salidas, grabados por el equipo.</p>
    <ul class="vl">{vlist}</ul>
  </div>
</div></section>

<section class="how"><div class="wrap">
  <p class="eb">Cómo funciona</p>
  <h2>Cómo reservar tu tour en dos minutos</h2>
  <dl>
    <div><dt>Elige tu tour</dt><dd>Reserva en línea en la ficha del tour, o escríbenos por WhatsApp si quieres ayuda para decidir.</dd></div>
    <div><dt>Paga seguro</dt><dd>Varias opciones de pago en una plataforma segura, en pesos chilenos o con tarjeta internacional.</dd></div>
    <div><dt>Recibe la confirmación</dt><dd>Te llega un correo con la hora y el punto de encuentro, o la recogida en tu hotel.</dd></div>
    <div><dt>Disfruta el día</dt><dd>Nosotros manejamos. Tú miras por la ventana, sacas fotos y vuelves con historias.</dd></div>
  </dl>
</div></section>

<section class="close" id="contacto"><div class="wrap"><div><p class="eb" style="color:#ffffffbf">Reserva / Contacto</p><h2>Reserva tu tour desde Santiago</h2></div><a class="btn" href="#">Reservar</a></div></section>
</body></html>
"""

import os
os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
open(OUT, "w", encoding="utf-8").write(PAGE)
print(OUT, len(PAGE))
