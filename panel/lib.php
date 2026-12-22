<?php
// Funciones del panel de paseos de Brothers Tours.
require_once __DIR__ . '/generador/sitio.php';

const LOCALIZADOS = ['name', 'tagline', 'intro', 'meetShort', 'notes', 'pickup'];
const LISTAS = ['highlights', 'includes', 'notIncluded'];
const CATEGORIAS = ['montana' => 'Montaña', 'costa' => 'Costa y fauna', 'vino' => 'Viñedos', 'ciudad' => 'Ciudad'];
const RESERVADOS = ['panel', 'blog', 'en', 'pt', 'assets', '_astro', 'tours', 'passeios', 'sustentabilidad', 'politicas-de-viaje', 'politica-de-privacidad', 'cgi-bin', '.well-known'];

function raiz_publica(): string { return getenv('PANEL_RAIZ') ?: dirname(__DIR__); }
function dir_respaldos(): string { $d = __DIR__ . '/respaldos'; if (!is_dir($d)) mkdir($d, 0750, true); return $d; }

function datos_cargar(): array {
    [$sitio, $ui, $seo] = cargar(__DIR__);
    return [$sitio, $ui, $seo];
}

function datos_guardar(array $sitio, array $ui, array $seo): void {
    foreach ($ui as $l => $u) if (isset($u['tours']) && $u['tours'] === []) $ui[$l]['tours'] = new stdClass();
    $esc = fn($f, $v) => file_put_contents("$f.tmp", json_encode($v, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_PRETTY_PRINT)) !== false && rename("$f.tmp", $f);
    $d = __DIR__ . '/datos';
    $esc("$d/sitio-datos.json", $sitio);
    $esc("$d/idiomas-seo.json", ['ui' => $ui, 'seo' => $seo]);
}

function limpio(string $s): string {
    $s = str_replace(["\r\n", "\r"], "\n", trim($s));
    return $s;
}
function lineas(string $s): array {
    return array_values(array_filter(array_map('trim', explode("\n", str_replace("\r", '', $s))), fn($x) => $x !== ''));
}

/** Datos de un paseo para rellenar el formulario. */
function paseo_para_formulario(array $sitio, array $ui, array $seo, string $id): array {
    $base = null; foreach ($sitio['tours'] as $t) if ($t['id'] === $id) $base = $t;
    $f = ['base' => $base, 'L' => []];
    foreach (LANGS as $L) {
        $t = tour_en_idioma($sitio, $ui, $id, $L);
        $S = seo_en($seo, $id, $L);
        $f['L'][$L] = [
            'name' => $t['name'] ?? '', 'tagline' => $t['tagline'] ?? '', 'intro' => $t['intro'] ?? '', 'meetShort' => $t['meetShort'] ?? '',
            'notes' => $t['notes'] ?? '', 'pickup' => $t['pickup'] ?? '',
            'highlights' => implode("\n", $t['highlights'] ?? []), 'includes' => implode("\n", $t['includes'] ?? []), 'notIncluded' => implode("\n", $t['notIncluded'] ?? []),
            'slug' => $S['slug'] ?? '', 'title' => $S['title'] ?? '', 'h1' => $S['h1'] ?? '', 'desc' => $S['desc'] ?? '',
        ];
    }
    return $f;
}

function problemas_texto(string $s): ?string {
    if (str_contains($s, '`') || str_contains($s, '${') || stripos($s, '</script') !== false || str_contains($s, '<')) return 'no puede llevar ` , ${ ni < >';
    return null;
}

/** Valida y aplica el formulario. Devuelve [errores, sitio, ui, seo]. */
function aplicar_formulario(array $sitio, array $ui, array $seo, array $p, bool $nuevo): array {
    $err = [];
    $id = $nuevo ? strtolower(trim($p['id'] ?? '')) : $p['id'];
    if ($nuevo) {
        if (!preg_match('/^[a-z0-9]+(-[a-z0-9]+)*$/', $id)) $err[] = 'El identificador (dirección en español) solo puede llevar letras minúsculas sin tilde, números y guiones.';
        if (in_array($id, RESERVADOS, true)) $err[] = 'Ese identificador está reservado.';
        foreach ($sitio['tours'] as $t) if ($t['id'] === $id) $err[] = 'Ya existe un paseo con ese identificador.';
        foreach ($seo as $k => $s) if ($s['slug'] === $id) $err[] = 'Ya existe un paseo con esa dirección.';
    }
    $c = fn($k) => limpio((string)($p[$k] ?? ''));
    $num = fn($k) => $c($k) === '' ? null : (float)str_replace(',', '.', $c($k));
    $prev = [];
    foreach ($sitio['tours'] as $t) if ($t['id'] === $id) $prev = $t;
    $t = $prev ?: ['id' => $id];
    $t['cat'] = $c('cat');
    if (!isset(CATEGORIAS[$t['cat']])) $err[] = 'Elige una categoría.';
    $t['catLabel'] = CATEGORIAS[$t['cat']] ?? '';
    $t['season'] = $c('season');
    if (!in_array($t['season'], ['Todo el año', 'Invierno', 'Primavera a otoño'], true)) $err[] = 'Elige la temporada.';
    $t['winter'] = ($t['season'] === 'Invierno') || !empty($p['winter']);
    if (!$t['winter']) unset($t['winter']);
    $pf = $num('price_from');
    if (!$pf || $pf <= 0) $err[] = 'El precio "desde" debe ser un número mayor que 0.';
    $t['price'] = ['from' => (int)round($pf ?? 0), 'per' => ($p['price_per'] ?? 'adult') === 'group' ? 'group' : 'adult'];
    foreach (['duration' => 'La duración', 'altLabel' => 'La altitud (texto)', 'coords' => 'Las coordenadas'] as $k => $n) {
        $t[$k] = $c($k); if ($t[$k] === '') $err[] = "$n es obligatoria.";
    }
    $t['alt'] = (int)($num('alt') ?? 0);
    $t['lon'] = $num('lon');
    if ($t['lon'] === null) $err[] = 'La longitud (lon) es obligatoria para ubicar el paseo en el mapa.';
    $t['km'] = (int)($num('km') ?? 0);
    $t['drive'] = $c('drive') ?: null;
    foreach (['langs', 'ages'] as $k) { $v = $c($k); if ($v !== '') $t[$k] = $v; else unset($t[$k]); }
    $gm = $num('groupMax'); if ($gm) $t['groupMax'] = (int)$gm; else unset($t['groupMax']);
    $t['bokun'] = $c('bokun') ?: null;
    $t['ta'] = $c('ta') ?: null;
    if ($t['ta'] && !preg_match('#^https://#', $t['ta'])) $err[] = 'El enlace de TripAdvisor debe empezar con https://';
    if ($t['bokun'] && !preg_match('/^\d+$/', $t['bokun'])) $err[] = 'El código de Bókun son solo números.';
    $t['video'] = $c('video') ?: null;
    $t['img'] = $c('img');
    if (!preg_match('#^/assets/img/[A-Za-z0-9._-]+\.(webp|jpg|png)$#', $t['img'])) $err[] = 'La imagen principal debe estar en /assets/img/ (usa el botón Subir imagen).';
    $t['gallery'] = array_values(array_filter(lineas($c('gallery')), fn($x) => preg_match('#^/assets/(img|video)/[A-Za-z0-9._-]+\.(webp|jpg|png)$#', $x)));
    $t['featured'] = !empty($p['featured']);
    if (!$t['featured']) unset($t['featured']);

    // textos por idioma
    $uiNew = $ui; $seoRec = $seo[$id] ?? ['slug' => $id, 'kw' => $id];
    foreach (LOCALIZADOS as $k) $t[$k] = [];
    foreach (LISTAS as $k) $t[$k] = [];
    foreach (LANGS as $L) {
        $g = fn($k) => limpio((string)($p["{$L}_$k"] ?? ''));
        foreach (LOCALIZADOS as $k) $t[$k][$L] = $g($k);
        foreach (LISTAS as $k) $t[$k][$L] = lineas($g($k));
        $S = ['title' => $g('title'), 'h1' => $g('h1'), 'desc' => $g('desc')];
        foreach (['name' => 'el nombre', 'tagline' => 'la frase corta', 'intro' => 'la introducción'] as $k => $n) if ($t[$k][$L] === '') $err[] = strtoupper($L) . ": falta $n.";
        foreach (['highlights' => 'Lo que vas a vivir', 'includes' => 'Incluye'] as $k => $n) if (!$t[$k][$L]) $err[] = strtoupper($L) . ": falta la lista \"$n\".";
        foreach (['title' => 'el título para Google', 'h1' => 'el título de la página', 'desc' => 'la descripción para Google'] as $k => $n) if ($S[$k] === '') $err[] = strtoupper($L) . ": falta $n.";
        if (mb_strlen($S['desc']) > 0 && (mb_strlen($S['desc']) < 70 || mb_strlen($S['desc']) > 160)) $err[] = strtoupper($L) . ': la descripción para Google debe tener entre 70 y 160 caracteres (tiene ' . mb_strlen($S['desc']) . ').';
        foreach (array_merge(LOCALIZADOS, ['title', 'h1', 'desc']) as $k) {
            $v = in_array($k, LOCALIZADOS, true) ? $t[$k][$L] : $S[$k];
            if ($e = problemas_texto((string)$v)) $err[] = strtoupper($L) . ": el campo $k $e.";
        }
        foreach (LISTAS as $k) foreach ($t[$k][$L] as $v) if ($e = problemas_texto($v)) $err[] = strtoupper($L) . ": la lista $k $e.";
        if ($L === 'es') {
            $seoRec = array_merge($seoRec, $S, ['slug' => $nuevo ? $id : $seoRec['slug']]);
            if (empty($seoRec['kw'])) $seoRec['kw'] = mb_strtolower($t['name']['es']);
        } else {
            $slug = $nuevo ? strtolower($g('slug')) : ($seoRec[$L]['slug'] ?? '');
            if ($nuevo && !preg_match('/^[a-z0-9]+(-[a-z0-9]+)*$/', $slug)) $err[] = strtoupper($L) . ': la dirección solo puede llevar minúsculas, números y guiones.';
            if ($nuevo) foreach ($seo as $s) if (($s[$L]['slug'] ?? '') === $slug) $err[] = strtoupper($L) . ': esa dirección ya existe.';
            $seoRec[$L] = array_merge($seoRec[$L] ?? ['kw' => mb_strtolower($t['name'][$L])], $S, ['slug' => $slug]);
        }
        // las personalizaciones por idioma de los textos ya no aplican: los textos viven en el propio paseo
        if (isset($uiNew[$L]['tours'][$id])) foreach (array_merge(LOCALIZADOS, LISTAS, ['groupLabel']) as $k) unset($uiNew[$L]['tours'][$id][$k]);
    }
    if (!$t['bokun'] && !$t['ta'] && !$t['drive'] && !$t['meetShort']['es']) $err[] = 'Indica el traslado (zona/horas y km) o el punto de encuentro.';
    if ($t['drive'] && !$t['km']) $err[] = 'Si hay traslado, indica los kilómetros.';
    if (!$t['drive'] && !$t['meetShort']['es']) $err[] = 'Indica el punto de encuentro (ES, EN y PT) si no hay traslado.';
    foreach (array_keys($t) as $k) if ($t[$k] === null && !in_array($k, ['bokun', 'ta', 'video', 'drive'], true)) unset($t[$k]);
    if ($err) return [$err, $sitio, $ui, $seo];
    $found = false;
    foreach ($sitio['tours'] as $i => $x) if ($x['id'] === $id) { $sitio['tours'][$i] = $t; $found = true; }
    if (!$found) $sitio['tours'][] = $t;
    $seo[$id] = $seoRec;
    return [[], $sitio, $uiNew, $seo];
}

/** Respaldo completo del sitio publicado (sin la carpeta de respaldos ni la clave). */
function respaldar(string $raiz, string $etiqueta = ''): string {
    $zip = new ZipArchive();
    $ruta = dir_respaldos() . '/' . date('Y.m.d.H.i.s') . ($etiqueta ? "-$etiqueta" : '') . '.zip';
    if ($zip->open($ruta, ZipArchive::CREATE) !== true) throw new Exception('No pude crear el respaldo');
    $it = new RecursiveIteratorIterator(new RecursiveDirectoryIterator($raiz, FilesystemIterator::SKIP_DOTS));
    foreach ($it as $f) {
        $rel = ltrim(substr($f->getPathname(), strlen($raiz)), '/');
        if (str_starts_with($rel, 'panel/respaldos/') || $rel === 'panel/config.php' || str_ends_with($rel, '.zip')) continue;
        $zip->addFile($f->getPathname(), $rel);
    }
    $zip->close();
    if (!is_file($ruta) || filesize($ruta) < 1000) throw new Exception('El respaldo quedó vacío');
    // conservar los 20 más recientes
    $todos = glob(dir_respaldos() . '/*.zip'); sort($todos);
    foreach (array_slice($todos, 0, max(0, count($todos) - 20)) as $v) @unlink($v);
    return $ruta;
}

function restaurar_respaldo(string $raiz, string $nombre): void {
    $ruta = dir_respaldos() . '/' . basename($nombre);
    if (!is_file($ruta)) throw new Exception('No existe ese respaldo');
    $zip = new ZipArchive();
    if ($zip->open($ruta) !== true) throw new Exception('No pude abrir el respaldo');
    // borrar paginas de paseo que no estaban en el respaldo se resuelve al volver a publicar; aqui se reescribe todo lo del respaldo
    $zip->extractTo($raiz);
    $zip->close();
}

function lista_respaldos(): array {
    $r = glob(dir_respaldos() . '/*.zip') ?: []; rsort($r);
    return array_map(fn($x) => ['nombre' => basename($x), 'mb' => round(filesize($x) / 1048576, 1)], $r);
}

/** Sube una imagen, la convierte a webp y crea la variante de 800 px. */
function subir_imagen(array $file, string $raiz, string $base): array {
    if (($file['error'] ?? 1) !== UPLOAD_ERR_OK) throw new Exception('No se pudo subir el archivo');
    if ($file['size'] > 12 * 1048576) throw new Exception('La imagen pesa más de 12 MB');
    $info = @getimagesize($file['tmp_name']);
    if (!$info || !in_array($info[2], [IMAGETYPE_JPEG, IMAGETYPE_PNG, IMAGETYPE_WEBP], true)) throw new Exception('Solo se aceptan JPG, PNG o WebP');
    $slug = preg_replace('/[^a-z0-9-]+/', '-', strtolower($base)); $slug = trim($slug, '-') ?: 'imagen';
    $dest = "$raiz/assets/img/$slug";
    if (!function_exists('imagewebp')) {
        $ext = [IMAGETYPE_JPEG => 'jpg', IMAGETYPE_PNG => 'png', IMAGETYPE_WEBP => 'webp'][$info[2]];
        move_uploaded_file($file['tmp_name'], "$dest.$ext");
        return ["/assets/img/$slug.$ext"];
    }
    $im = [IMAGETYPE_JPEG => 'imagecreatefromjpeg', IMAGETYPE_PNG => 'imagecreatefrompng', IMAGETYPE_WEBP => 'imagecreatefromwebp'][$info[2]]($file['tmp_name']);
    $w = imagesx($im); $h = imagesy($im);
    $nw = min(1600, $w); $nh = (int)round($h * $nw / $w);
    $a = imagescale($im, $nw, $nh); imagewebp($a, "$dest.webp", 80);
    $b = imagescale($im, min(800, $w), (int)round($h * min(800, $w) / $w)); imagewebp($b, "$dest-800.webp", 78);
    return ["/assets/img/$slug.webp"];
}

/** Traduccion automatica propuesta (opcional). Devuelve campos en/pt a partir del espanol. */
function traducir_con_api(string $clave, array $es, string $destino): array {
    $nombres = ['en' => 'inglés', 'pt' => 'portugués de Brasil'];
    $prompt = "Traduce al {$nombres[$destino]} este contenido de una ficha de tour de Brothers Tours (Santiago de Chile). Es marketing turístico: tono cálido y directo, sin inventar datos, conservando cifras, unidades y nombres propios. Devuelve SOLO un objeto JSON con las mismas claves; los valores de lista (highlights, includes, notIncluded) son arrays; los otros, texto.\n\n" . json_encode($es, JSON_UNESCAPED_UNICODE);
    $ch = curl_init('https://api.anthropic.com/v1/messages');
    curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_POST => true, CURLOPT_TIMEOUT => 90,
        CURLOPT_HTTPHEADER => ['content-type: application/json', 'x-api-key: ' . $clave, 'anthropic-version: 2023-06-01'],
        CURLOPT_POSTFIELDS => json_encode(['model' => 'claude-sonnet-5-5', 'max_tokens' => 4000, 'messages' => [['role' => 'user', 'content' => $prompt]]])]);
    $r = curl_exec($ch); $code = curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
    if ($code !== 200) throw new Exception('La traducción automática falló (código ' . $code . ')');
    $j = json_decode($r, true);
    $txt = $j['content'][0]['text'] ?? '';
    if (!preg_match('/\{.*\}/s', $txt, $m)) throw new Exception('Respuesta de traducción inválida');
    $o = json_decode($m[0], true);
    if (!is_array($o)) throw new Exception('Respuesta de traducción inválida');
    return $o;
}
