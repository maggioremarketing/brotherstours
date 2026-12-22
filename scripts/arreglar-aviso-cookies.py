#!/usr/bin/env python3
"""Corrige el aviso de cookies que no desaparece (error que ya existe en producción).

El aviso es <section class="cookie-banner" hidden> y el script le pone banner.hidden = true al
decidir. Pero el CSS define .cookie-banner{display:grid}, que le gana al display:none del
atributo hidden: el aviso queda visible siempre, también después de aceptar o rechazar y en cada
visita. Se agrega la regla .cookie-banner[hidden]{display:none} al CSS compartido y, como lleva
hash en el nombre, se renombra y se actualizan las referencias en todas las páginas.

Se puede volver a correr: si la regla ya está, no hace nada.

Uso: /usr/bin/python3 scripts/arreglar-aviso-cookies.py
"""
import base64, glob, hashlib, os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public_html")
os.chdir(ROOT)
REGLA = ".cookie-banner[hidden]{display:none}"

css = glob.glob("_astro/Footer.*.css")
assert len(css) == 1, css
viejo = css[0]
s = open(viejo, encoding="utf-8").read()
if REGLA in s:
    print("ya aplicado:", viejo)
    raise SystemExit
assert ".cookie-banner{" in s, "el CSS cambió: revisar"
s = s.rstrip("\n") + "\n" + REGLA + "\n"
h = base64.urlsafe_b64encode(hashlib.sha256(s.encode()).digest())[:8].decode()
nuevo = f"_astro/Footer.{h}.css"
open(nuevo, "w", encoding="utf-8").write(s)
n = 0
for p in glob.glob("**/*", recursive=True):
    if os.path.isfile(p) and p.endswith((".html", ".js", ".css", ".xml", ".txt")) and p != nuevo:
        t = open(p, encoding="utf-8").read()
        if os.path.basename(viejo) in t:
            open(p, "w", encoding="utf-8").write(t.replace(os.path.basename(viejo), os.path.basename(nuevo)))
            n += 1
os.remove(viejo)
print(f"{viejo} -> {nuevo}; referencias actualizadas en {n} archivos")
