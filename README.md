# brotherstours.cl (copia de lo publicado)

Copia fiel de la salida compilada del sitio de Brothers Tours, tomada el 21 de diciembre de 2026.
**No es el código fuente.** El proyecto Astro original (con `src/`, `scripts/localize.mjs` y su
`package.json`) no está en el hosting, ni en GitHub, ni en este equipo. Esta carpeta sirve para
tener respaldo, ver el historial de cambios y editar la salida directamente mientras no se recupere el original.

## Contenido

```
public_html/        = lo que hay en /home/brother1/public_html del hosting (NeboxHost, cPanel)
  .htaccess         redirecciones desde el WordPress anterior, ?lang=, www, https, caché y cabeceras
  index.html        portada en español; /en/ y /pt/ son las portadas en inglés y portugués
  <tour>/index.html 9 tours en español, con URL propia en /en/ y /pt/
  blog/             13 artículos, solo en español
  _astro/           CSS y JavaScript con hash en el nombre
  assets/           imágenes (img, blog, video)
  sitemap.xml, robots.txt, llms.txt, 404.html
```

141 archivos más `.htaccess`: 142 en total. Se compararon contra el listado del servidor por ruta y tamaño
(0 faltantes, 0 sobrantes, 0 diferencias) y `.htaccess` por hash SHA-256.

## Lo que no está aquí

- El código fuente de Astro y los scripts de generación.
- `cgi-bin/` y `.well-known/` (los crea el hosting).
- Todo lo que hay fuera de `public_html` en la cuenta (correo, copias de seguridad, claves). No se copió a propósito.

## Publicar un cambio

1. Editar el archivo en `public_html/`.
2. Subirlo por el Administrador de archivos de cPanel (NeboxHost, "Ingresar a cPanel" en el panel del cliente)
   a la misma ruta dentro de `public_html`.
3. Pedir el archivo por la URL pública y comparar con el local.

No usar "Editar con Sitejet Builder" del panel: podría sobrescribir el sitio.
Si se recupera el proyecto Astro, esta carpeta pasa a ser solo una referencia para comparar.

## Cosas que conviene saber

- `brotherstourschile.com` apunta a la misma cuenta y sirve un duplicado del sitio (el canonical apunta a `.cl`).
- Las rutas `/en/<algo que no existe>` redirigen con 301 a `/en/`; son una regla deliberada del `.htaccess`
  para las URL del WordPress anterior.
- El blog y las políticas existen solo en español; las portadas en inglés y portugués enlazan a `/blog/?lang=en|pt`.

## Vista previa (rama `maggiore`)

- Los cambios de Maggiore van en la rama `maggiore`; `main` queda como espejo de lo publicado.
- Vista local: servir `public_html/` en cualquier servidor estático (por ejemplo `python3 -m http.server` dentro de la carpeta).
- Vista pública: https://maggioremarketing.github.io/brotherstours/ sale de la rama `gh-pages`, que se genera con
  `scripts/preview.py <carpeta-de-salida>` (antepone `/brotherstours` a las rutas absolutas, incluidas las que arma
  el JavaScript, y marca todo `noindex`). El script falla a propósito si el JavaScript cambia de forma.
- GitHub Pages exige repo público. Para apagar el enlace: volver el repo a privado.
- Los archivos de `_astro/` llevan hash en el nombre y Pages los cachea 10 minutos: tras republicar, recargar sin caché.
