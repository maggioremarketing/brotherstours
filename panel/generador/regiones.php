<?php
// Regiones de las paginas que dependen de la lista de paseos: tarjetas (portada y hubs),
// listas del pie, y datos estructurados. Se regeneran desde los datos y se reemplazan en el HTML.
require_once __DIR__ . '/generar.php';

function paseos_con_pagina(array $sitio, array $seo): array {
    return array_values(array_filter($sitio['tours'], fn($t) => isset($seo[$t['id']]) && empty($t['retirado'])));
}

function tarjeta(string $dir, array $sitio, array $ui, array $seo, array $base, string $L, bool $home = false): string {
    $t = tour_en_idioma($sitio, $ui, $base['id'], $L);
    $ruta = ruta_pagina($seo, $base['id'], $L);
    $img = $base['img'];
    $w800 = preg_replace('/\.webp$/', '-800.webp', $img);
    $srcset = is_file(raiz_web($dir) . $w800) ? ' srcset="' . $w800 . ' 800w, ' . $img . ' 1600w" sizes="(min-width: 1000px) 400px, 100vw"' : '';
    $donde = !empty($t['drive']) ? $t['drive'] . ' ' . T($ui, $L, 'js.fromSantiago') : T($ui, $L, 'js.meetAt') . ' ' . $t['meetShort'];
    [$pr, $per] = precio($base['price'], $ui, $L);
    $perk = $base['price']['per'] === 'group' ? 'js.perGroup' : 'js.perAdult';
    $svgreloj = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="9" /><path d="M12 7v5l3 2" /></svg>';
    $svgpin = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 0 1 16 0Z" /><circle cx="12" cy="10" r="3" /></svg>';
    return '<article class="tour" data-tour-card="' . $base['id'] . '" data-cat="' . $base['cat'] . '" data-featured="' . ($home && !empty($base['featured']) ? 'true' : 'false') . '" data-winter="' . (!empty($base['winter']) ? 'true' : 'false') . '">'
        . '<div class="tour-card"><div class="tour-media"><img src="' . $img . '"' . $srcset . ' alt="' . ha($t['name']) . '" loading="lazy" width="800" height="600">'
        . '<span class="season-tag' . (!empty($base['winter']) ? ' is-winter' : '') . '" data-tf="season">' . h($t['season']) . '</span><span class="alt-tag"><b>' . h($base['altLabel']) . '</b><span data-i18n="js.asl">' . h(T($ui, $L, 'js.asl')) . '</span></span></div>'
        . '<div class="tour-body"><span class="eyebrow" data-tf="catLabel">' . h($t['catLabel']) . '</span><h3><a class="tour-open" href="' . $ruta . '" data-open="' . $base['id'] . '" data-tf="name">' . h($t['name']) . '</a></h3>'
        . '<p data-tf="tagline">' . h($t['tagline']) . '</p><div class="tour-meta"><span>' . $svgreloj . '<span data-tf="where">' . h($donde) . '</span></span><span>' . $svgpin . '<span data-tf="coords">' . h($t['coords']) . '</span></span></div>'
        . '<div class="tour-price"><span data-i18n="js.from">' . h(T($ui, $L, 'js.from')) . '</span><b>' . $pr . '</b><span data-i18n="js.' . ($perk === 'js.perGroup' ? 'perGroup' : 'perAdult') . '">' . h($per) . '</span></div></div></div></article>';
}

function lista_pie(array $sitio, array $ui, array $seo, string $L, bool $conHub = true): array {
    $li = function ($b) use ($sitio, $ui, $seo, $L) {
        $t = tour_en_idioma($sitio, $ui, $b['id'], $L);
        return '<a href="' . ruta_pagina($seo, $b['id'], $L) . '" data-tour="' . $b['id'] . '">' . h($t['name']) . '</a>';
    };
    $mont = array_values(array_filter(paseos_con_pagina($sitio, $seo), fn($b) => $b['cat'] === 'montana'));
    $otros = array_values(array_filter(paseos_con_pagina($sitio, $seo), fn($b) => $b['cat'] !== 'montana'));
    $hub = $L === 'es' ? '/tours/' : ($L === 'en' ? '/en/tours/' : '/pt/passeios/');
    if ($conHub) {
        $m = '<li><a href="' . $hub . '" data-i18n="nav.tours">' . h(T($ui, $L, 'nav.tours')) . '</a>' . $li($mont[0]) . '</li>';
        foreach (array_slice($mont, 1) as $b) $m .= '<li>' . $li($b) . '</li>';
    } else {
        $m = '';
        foreach ($mont as $b) $m .= '<li>' . $li($b) . '</li>';
    }
    $o = '';
    foreach ($otros as $b) $o .= '<li>' . $li($b) . '</li>';
    return [$m, $o];
}

function lang_de_ruta(string $rel): string {
    return str_starts_with($rel, 'en/') ? 'en' : (str_starts_with($rel, 'pt/') ? 'pt' : 'es');
}

/** Devuelve el HTML con las regiones regeneradas. */
function aplicar_regiones(string $dir, array $sitio, array $ui, array $seo, string $html, string $L): string {
    $conHub = (bool)preg_match('#<ul id="fMontana"><li><a href="[^"]+" data-i18n="nav.tours"#', $html);
    [$m, $o] = lista_pie($sitio, $ui, $seo, $L, $conHub);
    $html = preg_replace_callback('#(<ul id="fMontana">)(.*?)(</ul>)#s', fn($x) => $x[1] . $m . $x[3], $html, 1);
    $html = preg_replace_callback('#(<ul id="fOtros">)(.*?)(</ul>)#s', fn($x) => $x[1] . $o . $x[3], $html, 1);
    $paseos = paseos_con_pagina($sitio, $seo);
    if (str_contains($html, 'id="tourGrid"')) {
        $cards = implode('', array_map(fn($b) => tarjeta($dir, $sitio, $ui, $seo, $b, $L, true), $paseos));
        $html = preg_replace_callback('#(<div class="tours" id="tourGrid" aria-live="polite">)(.*?)(</article></div>)#s',
            fn($x) => $x[1] . $cards . '</div>', $html, 1);
    }
    foreach (['montana', 'costa', 'vino', 'ciudad'] as $cat) {
        if (!str_contains($html, 'aria-labelledby="hub-' . $cat . '"')) continue;
        $cards = implode('', array_map(fn($b) => tarjeta($dir, $sitio, $ui, $seo, $b, $L), array_values(array_filter($paseos, fn($b) => $b['cat'] === $cat))));
        $html = preg_replace_callback('#(aria-labelledby="hub-' . $cat . '">.*?<div class="tours">)(.*?)(</article></div>)#s',
            fn($x) => $x[1] . $cards . '</div>', $html, 1);
    }
    return $html;
}


function json_espaciado($v): string {
    // formato de json.dumps de Python (usado por los hubs): ", " y ": "
    $j = json_encode($v, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    $out = ''; $en = false; $n = strlen($j);
    for ($i = 0; $i < $n; $i++) {
        $c = $j[$i];
        if ($en) { $out .= $c; if ($c === '\\') { $out .= $j[++$i]; } elseif ($c === '"') $en = false; continue; }
        if ($c === '"') { $en = true; $out .= $c; }
        elseif ($c === ',' || $c === ':') $out .= $c . ' ';
        else $out .= $c;
    }
    return $out;
}

function regiones_ld_y_conteos(array $sitio, array $ui, array $seo, string $html, string $L): string {
    $paseos = paseos_con_pagina($sitio, $seo);
    $n = count($paseos);
    // 1. portada: catalogo de ofertas
    if (str_contains($html, '"hasOfferCatalog"')) {
        $items = [];
        foreach ($paseos as $b) {
            $S = seo_en($seo, $b['id'], $L);
            $items[] = ['@type' => 'Offer', 'itemOffered' => ['@type' => 'TouristTrip', 'name' => $S['h1'], 'url' => SITIO . ruta_pagina($seo, $b['id'], $L)], 'price' => $b['price']['from'], 'priceCurrency' => 'USD'];
        }
        $nuevo = json_encode($items, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
        $html = preg_replace_callback('#("hasOfferCatalog":\{"@type":"OfferCatalog","name":"[^"]*","itemListElement":)(\[.*?\])(\}\})#s', fn($x) => $x[1] . $nuevo . $x[3], $html, 1);
    }
    // 2. hubs: ItemList
    if (str_contains($html, '"@type": "ItemList"') && str_contains($html, '"numberOfItems"')) {
        $orden = [];
        foreach (['montana', 'costa', 'vino', 'ciudad'] as $c) foreach ($paseos as $b) if ($b['cat'] === $c) $orden[] = $b;
        $items = [];
        foreach ($orden as $k => $b) {
            $t = tour_en_idioma($sitio, $ui, $b['id'], $L);
            $items[] = ['@type' => 'ListItem', 'position' => $k + 1, 'name' => $t['name'], 'url' => SITIO . ruta_pagina($seo, $b['id'], $L)];
        }
        $html = preg_replace('#"numberOfItems": \d+#', '"numberOfItems": ' . $n, $html, 1);
        $html = preg_replace_callback('#("itemListElement": )(\[.*?\])(\}</script>)#s', fn($x) => $x[1] . json_espaciado($items) . $x[3], $html, 1);
    }
    // 3. conteos en textos
    $html = preg_replace('#\b\d+( experiencias| experiences| experiências)#u', $n . '$1', $html);
    $html = preg_replace('#(Ver los |See all |Ver os )\d+( tours| passeios)#u', '${1}' . $n . '$2', $html);
    return $html;
}

if (PHP_SAPI === 'cli' && ($argv[1] ?? '') === 'probar-regiones') {
    $dir = dirname(__DIR__);
    [$sitio, $ui, $seo] = cargar($dir);
    $raiz = $argv[2];
    $it = new RecursiveIteratorIterator(new RecursiveDirectoryIterator($raiz, FilesystemIterator::SKIP_DOTS));
    $ok = 0; $mal = 0; $tocadas = 0;
    foreach ($it as $f) {
        if (substr($f->getFilename(), -5) !== '.html') continue;
        $rel = ltrim(substr($f->getPathname(), strlen($raiz)), '/');
        $viejo = file_get_contents($f->getPathname());
        if (!str_contains($viejo, 'fMontana')) continue;
        $nuevo = regiones_ld_y_conteos($sitio, $ui, $seo, aplicar_regiones($dir, $sitio, $ui, $seo, $viejo, lang_de_ruta($rel)), lang_de_ruta($rel));
        if ($nuevo === $viejo) { $ok++; continue; }
        $mal++;
        if ($mal <= 4) {
            $i = 0; $n = min(strlen($nuevo), strlen($viejo));
            while ($i < $n && $nuevo[$i] === $viejo[$i]) $i++;
            echo "DIFF $rel byte $i\n  nuevo: " . substr($nuevo, max(0, $i - 60), 200) . "\n  viejo: " . substr($viejo, max(0, $i - 60), 200) . "\n";
        }
    }
    echo "iguales $ok, distintas $mal\n";
}
