<?php
require_once __DIR__ . '/regiones.php';

function sitemap_paseos(array $sitio, array $seo, string $xml, array $cambiados = [], string $hoy = ''): string {
    $hoy = $hoy ?: date('Y-m-d');
    // lastmod actual por URL, para conservar el de los paseos que no cambian
    preg_match_all('#<loc>([^<]*)</loc><lastmod>([^<]*)</lastmod>#', $xml, $mm, PREG_SET_ORDER);
    $prev = []; foreach ($mm as $m) $prev[$m[1]] = $m[2];
    $bloques = '';
    foreach (paseos_con_pagina($sitio, $seo) as $b) {
        $imgs = [$b['img']];
        foreach ($b['gallery'] ?? [] as $g) $imgs[] = $g;
        $imgs = array_values(array_filter($imgs, fn($i) => !str_contains($i, '/video/') && preg_match('/\.(webp|jpg|png)$/', $i)));
        foreach (LANGS as $L) {
            $loc = SITIO . ruta_pagina($seo, $b['id'], $L);
            $lm = (in_array($b['id'], $cambiados, true) || !isset($prev[$loc])) ? $hoy : $prev[$loc];
            $bloques .= '  <url><loc>' . $loc . '</loc><lastmod>' . $lm . '</lastmod><priority>0.9</priority>'
                . '<xhtml:link rel="alternate" hreflang="es" href="' . SITIO . ruta_pagina($seo, $b['id'], 'es') . '"/>'
                . '<xhtml:link rel="alternate" hreflang="en" href="' . SITIO . ruta_pagina($seo, $b['id'], 'en') . '"/>'
                . '<xhtml:link rel="alternate" hreflang="pt-BR" href="' . SITIO . ruta_pagina($seo, $b['id'], 'pt') . '"/>'
                . '<xhtml:link rel="alternate" hreflang="x-default" href="' . SITIO . ruta_pagina($seo, $b['id'], 'es') . '"/>';
            foreach ($imgs as $i) $bloques .= '<image:image><image:loc>' . SITIO . $i . '</image:loc></image:image>';
            $bloques .= "</url>\n";
        }
    }
    return preg_replace_callback('#(  <!--paseos-->\n)(.*?)(  <!--/paseos-->)#s', fn($x) => $x[1] . $bloques . $x[3], $xml, 1);
}

function htaccess_paseos(array $sitio, array $seo, string $ht): string {
    $r = '';
    foreach (paseos_con_pagina($sitio, $seo) as $b) {
        $slug = $seo[$b['id']]['slug'];
        foreach (['en', 'pt'] as $L) {
            $r .= "  RewriteCond %{QUERY_STRING} (^|&)lang=$L(&|\$)\n  RewriteRule ^" . $slug . '/?$ ' . ruta_pagina($seo, $b['id'], $L) . "? [R=301,L]\n";
        }
    }
    // retirados: 301 al hub de su idioma
    foreach ($sitio['tours'] as $b) {
        if (empty($b['retirado']) || !isset($seo[$b['id']])) continue;
        $s = $seo[$b['id']];
        $r .= '  RewriteRule ^' . $s['slug'] . "/?\$ /tours/ [R=301,L]\n";
        $r .= '  RewriteRule ^en/' . $s['en']['slug'] . "/?\$ /en/tours/ [R=301,L]\n";
        $r .= '  RewriteRule ^pt/' . $s['pt']['slug'] . "/?\$ /pt/passeios/ [R=301,L]\n";
    }
    return preg_replace_callback('#(  \# BEGIN paseos[^\n]*\n)(.*?)(  \# END paseos)#s', fn($x) => $x[1] . $r . $x[3], $ht, 1);
}

if (PHP_SAPI === 'cli' && ($argv[1] ?? '') === 'probar-sitio') {
    $dir = dirname(__DIR__);
    [$sitio, $ui, $seo] = cargar($dir);
    $raiz = $argv[2];
    $x = file_get_contents("$raiz/sitemap.xml");
    echo 'sitemap: ' . (sitemap_paseos($sitio, $seo, $x) === $x ? 'IGUAL' : 'DISTINTO') . "\n";
    $h = file_get_contents("$raiz/.htaccess");
    $n = htaccess_paseos($sitio, $seo, $h);
    echo 'htaccess: ' . ($n === $h ? 'IGUAL' : 'DISTINTO') . "\n";
    if ($n !== $h) { $i = 0; while ($n[$i] === $h[$i]) $i++; echo substr($n, $i - 50, 200) . "\n----\n" . substr($h, $i - 50, 200) . "\n"; }
}

function hash_corto(string $c): string { return substr(strtr(rtrim(base64_encode(sha1($c, true)), '='), '+/', '-_'), 0, 8); }

/** Reemplaza los datos incrustados en site.<hash>.js, renombra con hash nuevo y actualiza referencias. */
function regenerar_sitejs(string $raiz, array $sitio, array $ui, array $seo): ?string {
    $g = glob("$raiz/_astro/site.*.js");
    if (!$g) throw new Exception('no hay site.js');
    $viejo = $g[0];
    $c = file_get_contents($viejo);
    foreach ($ui as $l => $u) if (isset($u['tours']) && $u['tours'] === []) $ui[$l]['tours'] = new stdClass();
    $reg = ['t' => $sitio, 'i' => $ui, 'a' => $seo];
    foreach ($reg as $k => $v) {
        $j = json_encode($v, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
        if (str_contains($j, '`') || str_contains($j, '${')) throw new Exception('el texto no puede llevar acentos graves ni ${');
        $n = 0;
        $c = preg_replace_callback('#/\*@' . $k . '\*/.*?/\*@/' . $k . '\*/#s', function () use ($k, $j) { return "/*@$k*/" . $j . "/*@/$k*/"; }, $c, 1, $n);
        if ($n !== 1) throw new Exception("falta la marca @$k en site.js");
    }
    $nuevo = 'site.' . hash_corto($c) . '.js';
    $ant = basename($viejo);
    if ($nuevo === $ant) return null;
    file_put_contents("$raiz/_astro/$nuevo", $c);
    $it = new RecursiveIteratorIterator(new RecursiveDirectoryIterator($raiz, FilesystemIterator::SKIP_DOTS));
    foreach ($it as $f) {
        $e = strtolower(pathinfo($f->getFilename(), PATHINFO_EXTENSION));
        if (!in_array($e, ['html', 'js'], true) || $f->getFilename() === $nuevo) continue;
        $t = file_get_contents($f->getPathname());
        if (str_contains($t, $ant)) file_put_contents($f->getPathname(), str_replace($ant, $nuevo, $t));
    }
    unlink($viejo);
    return $nuevo;
}

/** Genera todo el sitio de paseos sobre $raiz (public_html). Devuelve resumen. */
function regenerar_todo(string $dir, string $raiz, array $sitio, array $ui, array $seo, array $cambiados = []): array {
    $GLOBALS['RAIZ'] = $raiz;
    $res = ['paginas' => 0, 'regiones' => 0, 'eliminadas' => 0];
    $copia_dir = $dir; // plantillas y datos viven en $dir
    // 1. paginas de paseo
    foreach ($sitio['tours'] as $b) {
        if (!isset($seo[$b['id']])) continue;
        foreach (LANGS as $L) {
            $ruta = $raiz . ruta_pagina($seo, $b['id'], $L);
            if (!empty($b['retirado'])) {
                if (is_dir($ruta)) { @unlink($ruta . 'index.html'); @rmdir($ruta); $res['eliminadas']++; }
                continue;
            }
            if (!is_dir($ruta)) mkdir($ruta, 0755, true);
            file_put_contents($ruta . 'index.html', render($copia_dir, $sitio, $ui, $seo, $b['id'], $L));
            $res['paginas']++;
        }
    }
    // 2. regiones en todas las paginas
    $it = new RecursiveIteratorIterator(new RecursiveDirectoryIterator($raiz, FilesystemIterator::SKIP_DOTS));
    foreach ($it as $f) {
        if (substr($f->getFilename(), -5) !== '.html') continue;
        $rel = ltrim(substr($f->getPathname(), strlen($raiz)), '/');
        if (str_starts_with($rel, 'panel/')) continue;
        $v = file_get_contents($f->getPathname());
        if (!str_contains($v, 'fMontana')) continue;
        $L = lang_de_ruta($rel);
        $n = regiones_ld_y_conteos($sitio, $ui, $seo, aplicar_regiones($copia_dir, $sitio, $ui, $seo, $v, $L), $L);
        if ($n !== $v) { file_put_contents($f->getPathname(), $n); $res['regiones']++; }
    }
    // 3. sitemap, htaccess, site.js
    $x = file_get_contents("$raiz/sitemap.xml");
    file_put_contents("$raiz/sitemap.xml", sitemap_paseos($sitio, $seo, $x, $cambiados));
    $h = file_get_contents("$raiz/.htaccess");
    file_put_contents("$raiz/.htaccess", htaccess_paseos($sitio, $seo, $h));
    $res['sitejs'] = regenerar_sitejs($raiz, $sitio, $ui, $seo);
    return $res;
}

if (PHP_SAPI === 'cli' && ($argv[1] ?? '') === 'regenerar') {
    $dir = dirname(__DIR__);
    [$sitio, $ui, $seo] = cargar($dir);
    print_r(regenerar_todo($dir, $argv[2], $sitio, $ui, $seo));
}
