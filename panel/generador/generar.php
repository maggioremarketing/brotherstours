<?php
// Generador de paginas de paseo de brotherstours.cl a partir de datos (JSON).
// Uso CLI de prueba:  php generar.php probar <raiz_public_html>
// Lo usa tambien el panel (PHP en el hosting) para publicar.

const SITIO = 'https://brotherstours.cl';
const LANGS = ['es', 'en', 'pt'];

function raiz_web(string $dir): string { return $GLOBALS['RAIZ'] ?? ($dir . '/../public_html'); }

function cargar(string $dir): array {
    $sitio = json_decode(file_get_contents("$dir/datos/sitio-datos.json"), true);
    $ids = json_decode(file_get_contents("$dir/datos/idiomas-seo.json"), true);
    return [$sitio, $ids['ui'], $ids['seo']];
}

function h(string $s): string { return str_replace(['&', '<', '>'], ['&amp;', '&lt;', '&gt;'], $s); }
function ha(string $s): string { return str_replace(['&', '<', '>', '"'], ['&amp;', '&lt;', '&gt;', '&quot;'], $s); }

/** Port de u(id, lang) del script de la pagina: mezcla datos base + textos del idioma. */
function tour_en_idioma(array $sitio, array $ui, string $id, string $L): array {
    $base = null;
    foreach ($sitio['tours'] as $t) if ($t['id'] === $id) $base = $t;
    $i = $ui[$L] ?? $ui['es'];
    $o = ($i['tours'] ?? [])[$id] ?? [];
    $s = array_merge($base, is_array($o) ? $o : []);
    foreach (['name','groupLabel','tagline','intro','meetShort','notes','highlights','includes','notIncluded','pickup'] as $k) {
        $v = $base[$k] ?? null;
        if (is_array($v) && array_key_exists('es', $v)) $s[$k] = $v[$L] ?? $v['es'];
    }
    if (empty($o['catLabel']) && $L !== 'es') {
        $cl = ($i['cats'] ?? [])[$base['cat']] ?? null;
        if ($cl === null) foreach ($sitio['categories'] as $c) if ($c['id'] === $base['cat']) $cl = $c['label'];
        $s['catLabel'] = $cl;
    }
    $s['altLabel'] = $base['altLabel'];
    $s['season'] = ($i['seasons'] ?? [])[$base['season']] ?? $base['season'];
    if ($L === 'en') $s['coords'] = preg_replace('/O$/', 'W', $base['coords']);
    return $s;
}

function T(array $ui, string $L, string $k): string {
    return $ui[$L]['ui'][$k] ?? $ui['es']['ui'][$k] ?? (['crumbs.home' => 'Inicio', 'crumbs.aria' => 'Ruta de navegación', 'nav.tours' => 'Tours', 'tp.moreEyebrow' => 'Más experiencias', 'tp.more' => 'Otros tours desde Santiago'][$k] ?? $k);
}

function ruta_pagina(array $seo, string $id, string $L): string {
    $s = $seo[$id];
    if ($L === 'es') return '/' . $s['slug'] . '/';
    return "/$L/" . $s[$L]['slug'] . '/';
}

function seo_en(array $seo, string $id, string $L): array {
    return $L === 'es' ? $seo[$id] : $seo[$id][$L];
}

function precio(array $p, array $ui, string $L): array {
    return ['US$' . $p['from'], T($ui, $L, $p['per'] === 'group' ? 'js.perGroup' : 'js.perAdult')];
}

function plantilla(string $dir, string $nombre): string { return file_get_contents("$dir/plantillas/$nombre.html"); }

function titulo_final(string $t): string {
    if (mb_strlen(h($t)) > 60) $t = preg_replace('/\s*[|·]\s*Brothers Tours$/u', '', $t);
    return $t;
}

function otros(array $sitio, array $seo, string $id): array {
    $con_pagina = array_filter($sitio['tours'], fn($t) => isset($seo[$t['id']]) && empty($t['retirado']) && $t['id'] !== $id);
    $cat = null;
    foreach ($sitio['tours'] as $t) if ($t['id'] === $id) $cat = $t['cat'];
    $mismos = array_values(array_filter($con_pagina, fn($t) => $t['cat'] === $cat));
    $resto = array_values(array_filter($con_pagina, fn($t) => $t['cat'] !== $cat));
    return array_slice(array_merge($mismos, $resto), 0, 3);
}

function render(string $dir, array $sitio, array $ui, array $seo, string $id, string $L): string {
    $t = tour_en_idioma($sitio, $ui, $id, $L);
    $S = seo_en($seo, $id, $L);
    $bokun = !empty($t['bokun']);
    $url = SITIO . ruta_pagina($seo, $id, $L);
    $url_es = SITIO . ruta_pagina($seo, $id, 'es');
    $titulo = titulo_final($S['title']);
    $name = $t['name'];

    // ---------- head ----------
    $out = plantilla($dir, "$L-head-a");
    $out .= '<title>' . h($titulo) . '</title>';
    $out .= '<meta name="description" content="' . ha($S['desc']) . '">';
    $out .= '<meta name="theme-color" content="#0e2a47">';
    $out .= '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">' . "\n";
    $out .= '<link rel="canonical" href="' . $url . '">';
    $out .= '<link rel="alternate" hreflang="es" href="' . $url_es . '">';
    $out .= '<link rel="alternate" hreflang="en" href="' . SITIO . ruta_pagina($seo, $id, 'en') . '">';
    $out .= '<link rel="alternate" hreflang="pt-BR" href="' . SITIO . ruta_pagina($seo, $id, 'pt') . '">';
    $out .= '<link rel="alternate" hreflang="x-default" href="' . $url_es . '">';
    $loc = ['es' => 'es_CL', 'en' => 'en_US', 'pt' => 'pt_BR'];
    $out .= '<meta property="og:site_name" content="Brothers Tours"><meta property="og:type" content="website">';
    $out .= '<meta property="og:url" content="' . $url . '"><meta property="og:title" content="' . ha($S['title']) . '">';
    $out .= '<meta property="og:description" content="' . ha($S['desc']) . '">';
    $out .= og_image_tags($dir, $t['img'], $S['h1']);
    $out .= '<meta property="og:locale" content="' . $loc[$L] . '">';
    foreach (LANGS as $o) if ($o !== $L) $out .= '<meta property="og:locale:alternate" content="' . $loc[$o] . '">';
    $out .= '<meta name="twitter:card" content="summary_large_image">' . og_twitter_tag($dir, $t['img']) . '<link rel="icon" href="/favicon.png">';
    $out .= '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin="">';
    $out .= '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@600;700;800&family=IBM+Plex+Mono:wght@400;500&family=Onest:wght@400;500;600&display=swap">';

    // ---------- FAQ ----------
    $tf = fn($k) => T($ui, $L, $k);
    $rep = fn($s, $a) => strtr($s, $a);
    $faq = [];
    $a = $rep($tf('tf.aDur'), ['{duration}' => $t['duration']]);
    if (!empty($t['drive'])) $a .= $rep($tf('tf.aDrive'), ['{drive}' => $t['drive'], '{km}' => (string)$t['km']]);
    if (!empty($t['meetShort'])) $a .= $rep($tf('tf.aMeet'), ['{meet}' => $t['meetShort']]);
    $faq[] = [$rep($tf('tf.qDur'), ['{tour}' => $name]), $a];
    if (!empty($t['pickup'])) $faq[] = [$rep($tf('tf.qPick'), ['{tour}' => $name]), $t['pickup']];
    $a = $rep($tf('tf.aIncl'), ['{list}' => implode('; ', $t['includes'])]);
    if (!empty($t['notIncluded'])) $a .= ' ' . $rep($tf('tf.aNot'), ['{list}' => implode('; ', $t['notIncluded'])]);
    $faq[] = [$rep($tf('tf.qIncl'), ['{tour}' => $name]), $a];
    [$pr, $per] = precio($t['price'], $ui, $L);
    $faq[] = [$rep($tf('tf.qPrice'), ['{tour}' => $name]), $rep($tf('tf.aPrice'), ['{price}' => $pr, '{per}' => $per])];
    $who = [];
    if (!empty($t['ages'])) $who[] = $rep($tf('tf.aAges'), ['{ages}' => $t['ages']]);
    if (!empty($t['groupMax'])) $who[] = $rep($tf('tf.aGroup'), ['{n}' => (string)$t['groupMax']]);
    if (!empty($t['langs'])) $who[] = $rep($tf('tf.aLangs'), ['{langs}' => $t['langs']]);
    if (!empty($t['notes'])) $who[] = $t['notes'];
    if ($who) $faq[] = [$rep($tf('tf.qWho'), ['{tour}' => $name]), implode(' ', $who)];
    $faq[] = [$rep($tf('tf.qSeason'), ['{tour}' => $name]), $rep($tf('tf.aSeason'), ['{season}' => $t['season']])];
    $faq[] = [$rep($tf('tf.qCancel'), ['{tour}' => $name]), $tf('tf.aCancel')];

    // ---------- JSON-LD ----------
    $imgs = [SITIO . $t['img']];
    foreach ($t['gallery'] ?? [] as $g) $imgs[] = SITIO . $g;
    $reserva_url = $bokun ? $sitio['bokun'] . $t['bokun'] . '?lang=' . $L . '&currency=' . ['es'=>'CLP','en'=>'USD','pt'=>'BRL'][$L] : ($t['ta'] ?? null);
    $it = [];
    foreach ($t['highlights'] as $n => $x) $it[] = ['@type' => 'ListItem', 'position' => $n + 1, 'name' => $x];
    $ld = ['@context' => 'https://schema.org', '@graph' => [
        ['@type' => 'TouristTrip', '@id' => $url . '#trip', 'name' => $S['h1'], 'description' => $S['desc'], 'url' => $url,
         'inLanguage' => ['es'=>'es-CL','en'=>'en','pt'=>'pt-BR'][$L], 'image' => $imgs, 'touristType' => $t['catLabel'],
         'itinerary' => ['@type' => 'ItemList', 'itemListElement' => $it],
         'offers' => ['@type' => 'Offer', 'price' => $t['price']['from'], 'priceCurrency' => 'USD', 'url' => $reserva_url ?? $url,
                      'availability' => 'https://schema.org/InStock', 'seller' => ['@id' => SITIO . '/#agency']],
         'provider' => ['@type' => 'TravelAgency', '@id' => SITIO . '/#agency', 'name' => 'Brothers Tours', 'url' => SITIO . '/']],
        ...(($vo = video_ld($dir, $t, $S, $L, $url)) ? [$vo] : []),
        ['@type' => 'FAQPage', 'inLanguage' => ['es'=>'es-CL','en'=>'en','pt'=>'pt-BR'][$L],
         'mainEntity' => array_map(fn($q) => ['@type' => 'Question', 'name' => $q[0], 'acceptedAnswer' => ['@type' => 'Answer', 'text' => $q[1]]], $faq)],
        ['@type' => 'BreadcrumbList', 'itemListElement' => [
            ['@type' => 'ListItem', 'position' => 1, 'name' => T($ui, $L, 'crumbs.home'), 'item' => SITIO . ($L === 'es' ? '/' : "/$L/")],
            ['@type' => 'ListItem', 'position' => 2, 'name' => T($ui, $L, 'nav.tours'), 'item' => SITIO . ($L === 'es' ? '/' : "/$L/") . '#tours'],
            ['@type' => 'ListItem', 'position' => 3, 'name' => $S['h1'], 'item' => $url]]],
    ]];
    $out .= '<script type="application/ld+json">' . json_encode($ld, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) . '</script>';
    $hb = plantilla($dir, "$L-head-b");
    if (!$bokun) $hb = str_replace('<link rel="stylesheet" href="/_astro/reserva.6yBNk8Po.css">', '', $hb);
    $out .= $hb;

    // ---------- cuerpo ----------
    $pre = plantilla($dir, "$L-pre");
    $out .= strtr($pre, ['{{PAGE}}' => 'tour-' . $id, '{{CTA}}' => $bokun ? '#reserva' : ($L === 'es' ? '/#contacto' : "/$L/#contacto")]);

    $svg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5" /></svg>';
    $home = $L === 'es' ? '/' : "/$L/";
    $m = '<main id="contenido" data-tour-page="' . $id . '"><section class="page-hero post-hero" data-photo="" style="--photo:url(\'' . $t['img'] . '\')"><div class="wrap page-hero-inner">';
    $m .= '<nav class="crumbs" aria-label="' . ha(T($ui, $L, 'crumbs.aria')) . '" data-i18n-attr="aria-label:crumbs.aria"><a href="' . $home . '" data-i18n="crumbs.home">' . h(T($ui, $L, 'crumbs.home')) . '</a><span aria-hidden="true">/</span><a href="' . $home . '#tours">Tours</a></nav>';
    $m .= '<p class="eyebrow">' . h($t['catLabel'] . ' · ' . $t['season']) . '</p><h1 class="display">' . h($S['h1']) . '</h1><p class="lede" data-tf="tagline">' . h($t['tagline']) . '</p></div>';
    $m .= '<svg class="page-ridge" viewBox="0 0 1440 56" preserveAspectRatio="none" aria-hidden="true"><path d="M0 56V36l90-12 70 9 110-27 80 20 95-14 85 17 120-26 90 22 75-9 110 15 95-24 85 18 100-12 95 16 90-10 50 5V56Z"></path></svg></section>';
    $m .= '<section class="section" style="padding-top:clamp(2.5rem, 5vw, 4rem)"><div class="wrap post-layout tp-layout"><div class="tp-main">';
    $m .= '<p class="tp-intro" data-tf="intro">' . h($t['intro']) . '</p>';
    $lista = fn($arr) => implode('', array_map(fn($x) => '<li>' . $svg . '<span>' . h($x) . '</span></li>', $arr));
    $m .= '<h2 data-i18n="js.live">' . h(T($ui, $L, 'js.live')) . '</h2><ul class="checks" data-tf-list="highlights">' . $lista($t['highlights']) . '</ul>';
    $m .= '<h2 data-i18n="js.incl">' . h(T($ui, $L, 'js.incl')) . '</h2><ul class="checks" data-tf-list="includes">' . $lista($t['includes']) . '</ul>';
    $x = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M7 7l10 10M17 7 7 17" /></svg>';
    if (!empty($t['notIncluded'])) $m .= '<h2 data-i18n="js.notIncl">' . h(T($ui, $L, 'js.notIncl')) . '</h2><ul class="checks is-out" data-tf-list="notIncluded">' . implode('', array_map(fn($y) => '<li>' . $x . '<span>' . h($y) . '</span></li>', $t['notIncluded'])) . '</ul>';
    if (!empty($t['pickup'])) $m .= '<h2 data-i18n="js.pickup">' . h(T($ui, $L, 'js.pickup')) . '</h2><p data-tf="pickup">' . h($t['pickup']) . '</p>';
    if (!empty($t['notes'])) $m .= '<p class="meta-line" data-tf="notes">' . h($t['notes']) . '</p>';
    // galeria
    $fotos = array_merge([$t['img']], $t['gallery'] ?? []);
    $g = '<div class="tp-gallery">';
    foreach ($fotos as $n => $f) {
        $alt = $S['h1'] . ' · ' . ($L === 'es' ? mb_strtolower(T($ui, $L, 'js.photo')) : T($ui, $L, 'js.photo')) . ' ' . ($n + 1);
        $w800 = preg_replace('/\.webp$/', '-800.webp', $f);
        $tiene800 = is_file(raiz_web($dir) . $w800);
        $g .= '<img src="' . $f . '"' . ($tiene800 ? ' srcset="' . $w800 . ' 800w, ' . $f . ' 1600w" sizes="(min-width: 1000px) 400px, 100vw"' : '') . ' alt="' . ha($alt) . '" loading="' . ($n === 0 ? 'eager' : 'lazy') . '" decoding="async" width="800" height="600">';
    }
    $m .= $g . '</div>';
    $m .= video_html($dir, $t, $S, $L);
    $m .= '<h2 id="tp-faq-title" data-i18n="tp.faq">' . h(T($ui, $L, 'tp.faq')) . '</h2><div class="faq tp-faq" data-tour-faq="">';
    foreach ($faq as $n => $q) $m .= '<details' . ($n === 0 ? ' open=""' : '') . '><summary>' . h($q[0]) . '</summary><p>' . h($q[1]) . '</p></details>';
    $m .= '</div>';
    if ($L === 'es') {
        $bl = json_decode(file_get_contents("$dir/datos/blog-por-paseo.json"), true)[$id] ?? null;
        if ($bl) {
            $m .= '<div class="tp-blog" data-es-only=""><h2>' . h(T($ui, 'es', 'tp.blog')) . '</h2><ul>';
            foreach ($bl as $e) $m .= '<li><a href="' . $e[0] . '">' . h($e[1]) . '</a></li>';
            $m .= '</ul></div>';
        }
    }
    $m .= '</div>';
    $fecha = $bokun ? '28/10/2026' : '11/09/2026';
    $aria = $L === 'es' ? 'Reserva' : T($ui, $L, 'js.book');
    $m .= '<aside class="post-aside tp-aside" aria-label="' . ha($aria) . '" data-i18n-attr="aria-label:js.book"><div class="sheet-price"><div class="tour-price"><span data-i18n="js.from">' . h(T($ui, $L, 'js.from')) . '</span><b>' . $pr . '</b><span data-i18n="js.' . ($t['price']['per'] === 'group' ? 'perGroup' : 'perAdult') . '">' . h($per) . '</span></div>';
    $kp = $bokun ? 'js.priceSrcBokun' : 'js.priceSrc';
    $m .= '<p><span data-i18n="' . $kp . '">' . h(T($ui, $L, $kp)) . '</span>';
    if (!empty($t['ta'])) $m .= ' <a href="' . ha($t['ta']) . '" target="_blank" rel="noopener" data-i18n="js.seeTa">' . h(T($ui, $L, 'js.seeTa')) . '</a>';
    $m .= '</p></div><dl class="facts"><div><dt data-i18n="js.alt">' . h(T($ui, $L, 'js.alt')) . '</dt><dd>' . h($t['altLabel']) . '</dd></div><div><dt data-i18n="js.duration">' . h(T($ui, $L, 'js.duration')) . '</dt><dd>' . h($t['duration']) . '</dd></div>';
    if (!empty($t['drive'])) $m .= '<div><dt data-i18n="js.drive">' . h(T($ui, $L, 'js.drive')) . '</dt><dd>' . h($t['drive']) . '<small>' . $t['km'] . ' km</small></dd></div>';
    else $m .= '<div><dt data-i18n="js.meet">' . h(T($ui, $L, 'js.meet')) . '</dt><dd data-tf="meetShort">' . h($t['meetShort']) . '</dd></div>';
    $m .= '</dl>';
    if (!empty($t['langs']) || !empty($t['groupMax']) || !empty($t['ages'])) {
        $m .= '<p class="meta-line"><span data-i18n="js.langs">' . h(T($ui, $L, 'js.langs')) . '</span> ' . h($t['langs']) . ' · <span data-i18n="js.groupMax">' . h(T($ui, $L, 'js.groupMax')) . '</span> ' . $t['groupMax'] . ' · <span data-i18n="js.ages">' . h(T($ui, $L, 'js.ages')) . '</span> ' . h($t['ages']) . '</p>';
    }
    if ($reserva_url) $m .= '<a class="btn btn-primary" id="tpBook" href="' . ha($reserva_url) . '" target="_blank" rel="noopener" data-i18n="' . ($bokun ? 'js.book' : 'js.bookTa') . '">' . h(T($ui, $L, $bokun ? 'js.book' : 'js.bookTa')) . '</a>';
    $wa = strtr(rawurlencode(strtr(T($ui, $L, 'js.waTour'), ['{tour}' => $name])), ['%21' => '!', '%27' => "'", '%28' => '(', '%29' => ')', '%2A' => '*']);
    $m .= '<a class="btn btn-wa" id="tpAsk" href="https://wa.me/' . $sitio['whatsapp'] . '?text=' . $wa . '" target="_blank" rel="noopener" data-i18n="js.ask">' . h(T($ui, $L, 'js.ask')) . '</a></aside>';
    $m .= '</div></section>';
    if ($bokun) {
        $cur = ['es'=>'CLP','en'=>'USD','pt'=>'BRL'][$L];
        $m .= '<section class="section tp-book" id="reserva" aria-labelledby="reserva-title" data-loader="https://widgets.bokun.io/assets/javascripts/apps/build/BokunWidgetsLoader.js?bookingChannelUUID=6faef011-bc86-4875-a059-bf962205fca1" hidden><div class="wrap"><div class="section-head"><h2 id="reserva-title" class="display" tabindex="-1" data-i18n="js.book">' . h(T($ui, $L, 'js.book')) . '</h2></div><div class="tp-book-frame"><div class="bokunWidget" data-src="https://widgets.bokun.io/online-sales/6faef011-bc86-4875-a059-bf962205fca1/experience-calendar/' . $t['bokun'] . '?lang=' . $L . '&amp;currency=' . $cur . '"></div></div></div></section>';
    }
    $m .= '<section class="section tp-more" aria-labelledby="tp-more-title"><div class="wrap"><div class="section-head"><p class="eyebrow" data-i18n="tp.moreEyebrow">' . h(T($ui, $L, 'tp.moreEyebrow')) . '</p><h2 id="tp-more-title" class="display" data-i18n="tp.more">' . h(T($ui, $L, 'tp.more')) . '</h2></div><div class="tp-others">';
    foreach (otros($sitio, $seo, $id) as $o) {
        $to = tour_en_idioma($sitio, $ui, $o['id'], $L);
        [$pro, ] = precio($o['price'], $ui, $L);
        $m .= '<a class="mini-tour" href="' . ruta_pagina($seo, $o['id'], $L) . '"><img src="' . $o['img'] . '" alt="" width="96" height="72" loading="lazy" decoding="async"><span><strong data-tour="' . $o['id'] . '">' . h($to['name']) . '</strong><small><span data-i18n="js.from">' . h(T($ui, $L, 'js.from')) . '</span> ' . $pro . '</small></span></a>';
    }
    $m .= '</div></div></section>';
    $out .= $m . '</main>';
    $out .= strtr(plantilla($dir, "$L-post"), ['{{RESERVA_JS}}' => $bokun ? '<script src="/_astro/reserva.k1YIzQzf.js" defer></script>' : '']);
    return $out;
}

// ---------- CLI de prueba ----------
if (PHP_SAPI === 'cli' && ($argv[1] ?? '') === 'probar') {
    $dir = dirname(__DIR__);
    [$sitio, $ui, $seo] = cargar($dir);
    $raiz = $argv[2];
    $ok = 0; $mal = 0;
    foreach ($seo as $id => $_) foreach (LANGS as $L) {
        $ruta = ruta_pagina($seo, $id, $L);
        $f = $raiz . $ruta . 'index.html';
        $nuevo = render($dir, $sitio, $ui, $seo, $id, $L);
        $viejo = file_get_contents($f);
        if ($nuevo === $viejo) { $ok++; continue; }
        $mal++;
        $i = 0; $n = min(strlen($nuevo), strlen($viejo));
        while ($i < $n && $nuevo[$i] === $viejo[$i]) $i++;
        echo "DIFF $id $L en byte $i\n  nuevo: " . substr($nuevo, max(0, $i - 40), 140) . "\n  viejo: " . substr($viejo, max(0, $i - 40), 140) . "\n";
        if (($argv[3] ?? '') === 'uno') break 2;
    }
    echo "iguales $ok, distintas $mal\n";
}

function video_meta(string $dir, ?string $id): ?array {
    if (!$id || !preg_match('/^[A-Za-z0-9_-]{6,20}$/', $id)) return null;
    $f = "$dir/datos/videos.json";
    $m = is_file($f) ? (json_decode(file_get_contents($f), true) ?: []) : [];
    return $m[$id] ?? [];
}

function video_poster(string $dir, string $id): string {
    $loc = '/assets/video/' . $id . '.webp';
    return is_file(raiz_web($dir) . $loc) ? $loc : 'https://i.ytimg.com/vi/' . $id . '/hqdefault.jpg';
}

function video_ld(string $dir, array $t, array $S, string $L, string $url): ?array {
    $id = $t['video'] ?? null; $m = video_meta($dir, $id);
    if ($m === null || empty($m['date']) || empty($m['dur'])) return null;
    $poster = video_poster($dir, $id);
    $d = ['@type' => 'VideoObject', '@id' => $url . '#video', 'name' => $S['h1'], 'description' => $S['desc'],
          'thumbnailUrl' => (strpos($poster, 'http') === 0 ? $poster : SITIO . $poster),
          'uploadDate' => $m['date'], 'duration' => $m['dur'],
          'embedUrl' => 'https://www.youtube.com/embed/' . $id,
          'inLanguage' => ['es'=>'es-CL','en'=>'en','pt'=>'pt-BR'][$L],
          'publisher' => ['@id' => SITIO . '/#agency']];
    return $d;
}

function video_html(string $dir, array $t, array $S, string $L): string {
    $id = $t['video'] ?? null;
    if (video_meta($dir, $id) === null) return '';
    $tit = ['es' => 'El tour en video', 'en' => 'The tour on video', 'pt' => 'O passeio em vídeo'][$L];
    $play = ['es' => 'Reproducir video', 'en' => 'Play video', 'pt' => 'Reproduzir vídeo'][$L];
    $poster = video_poster($dir, $id);
    $o = '<h2>' . h($tit) . '</h2><div class="tp-video"><button type="button" class="tp-video-btn" data-yt="' . ha($id) . '" aria-label="' . ha($play . ': ' . $S['h1']) . '">';
    $o .= '<img src="' . $poster . '" alt="' . ha($S['h1']) . '" loading="lazy" decoding="async" width="960" height="540"><span class="tp-video-play" aria-hidden="true"></span></button></div>';
    $o .= '<style>.tp-video{position:relative;aspect-ratio:16/9;margin-top:1rem;border-radius:var(--r-md);overflow:hidden;background:#111}.tp-video-btn,.tp-video iframe{position:absolute;inset:0;width:100%;height:100%;border:0;padding:0;background:none;cursor:pointer}.tp-video-btn img{width:100%;height:100%;object-fit:cover;display:block}.tp-video-play{position:absolute;left:50%;top:50%;width:72px;height:72px;margin:-36px 0 0 -36px;border-radius:50%;background:rgba(0,0,0,.62);box-shadow:0 0 0 2px #fff}.tp-video-play:after{content:"";position:absolute;left:29px;top:21px;border-left:22px solid #fff;border-top:15px solid transparent;border-bottom:15px solid transparent}.tp-video-btn:hover .tp-video-play,.tp-video-btn:focus-visible .tp-video-play{background:rgba(0,0,0,.82)}.tp-video-btn:focus-visible{outline:3px solid #fff;outline-offset:-6px}</style>';
    $o .= '<script>document.addEventListener("click",function(e){var b=e.target.closest&&e.target.closest(".tp-video-btn");if(!b)return;var f=document.createElement("iframe");f.src="https://www.youtube-nocookie.com/embed/"+b.dataset.yt+"?autoplay=1&rel=0";f.allow="autoplay; encrypted-media; picture-in-picture; fullscreen";f.allowFullscreen=true;f.title=b.getAttribute("aria-label");b.parentNode.replaceChild(f,b)});</script>';
    return $o;
}

function og_url(string $dir, string $img): array {
    $b = preg_replace('/\.webp$/', '', basename($img));
    $og = '/assets/og/' . $b . '.jpg';
    return is_file(raiz_web($dir) . $og) ? [SITIO . $og, true] : [SITIO . $img, false];
}

function og_image_tags(string $dir, string $img, string $alt): string {
    [$u, $ok] = og_url($dir, $img);
    $o = '<meta property="og:image" content="' . $u . '">';
    if ($ok) $o .= '<meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="' . ha($alt) . '">';
    return $o;
}

function og_twitter_tag(string $dir, string $img): string {
    return '<meta name="twitter:image" content="' . og_url($dir, $img)[0] . '">';
}
