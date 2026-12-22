<?php
declare(strict_types=1);
require_once __DIR__ . '/lib.php';

ini_set('display_errors', '0');
$cfgFile = __DIR__ . '/config.php';
$cfg = is_file($cfgFile) ? require $cfgFile : null;

session_set_cookie_params(['lifetime' => 0, 'path' => '/panel/', 'secure' => !empty($_SERVER['HTTPS']), 'httponly' => true, 'samesite' => 'Strict']);
session_name('bt_panel');
session_start();
if (empty($_SESSION['csrf'])) $_SESSION['csrf'] = bin2hex(random_bytes(16));
$csrf = $_SESSION['csrf'];

function e(?string $s): string { return htmlspecialchars((string)$s, ENT_QUOTES, 'UTF-8'); }
function redir(string $q = ''): void { header('Location: ./' . $q); exit; }
function aviso(string $tipo, $msg): void { $_SESSION['aviso'] = [$tipo, $msg]; }

$raiz = raiz_publica();
$autenticado = !empty($_SESSION['ok']);

// ---------------- acciones ----------------
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $a = $_POST['a'] ?? '';
    if ($a === 'login') {
        usleep(600000);
        if ($cfg && hash_equals($cfg['usuario'], (string)($_POST['u'] ?? '')) && password_verify((string)($_POST['p'] ?? ''), $cfg['clave_hash'])) {
            session_regenerate_id(true); $_SESSION['ok'] = true; $_SESSION['csrf'] = bin2hex(random_bytes(16)); redir();
        }
        aviso('err', 'Usuario o clave incorrectos.'); redir();
    }
    if (!$autenticado || !hash_equals($csrf, (string)($_POST['csrf'] ?? ''))) { http_response_code(403); exit('Sesión vencida. Vuelve a entrar.'); }
    try {
        if ($a === 'salir') { session_destroy(); redir(); }
        [$sitio, $ui, $seo] = datos_cargar();

        if ($a === 'guardar') {
            $nuevo = ($_POST['nuevo'] ?? '') === '1';
            [$err, $s2, $u2, $q2] = aplicar_formulario($sitio, $ui, $seo, $_POST, $nuevo);
            if ($err) { $_SESSION['borrador'] = $_POST; aviso('err', $err); redir($nuevo ? '?v=nuevo' : '?v=editar&id=' . urlencode((string)$_POST['id'])); }
            $id = $nuevo ? strtolower(trim($_POST['id'])) : $_POST['id'];
            $resp = respaldar($raiz, 'antes-de-' . $id);
            datos_guardar($s2, $u2, $q2);
            try {
                $res = regenerar_todo(__DIR__, $raiz, $s2, $u2, $q2, [$id]);
            } catch (Throwable $ex) {
                restaurar_respaldo($raiz, basename($resp));
                throw new Exception('No se pudo publicar y el sitio volvió al estado anterior: ' . $ex->getMessage());
            }
            unset($_SESSION['borrador']);
            aviso('ok', 'Publicado. Revisa: ' . implode(' · ', array_map(fn($L) => ruta_pagina($q2, $id, $L), LANGS)));
            redir();
        }
        if ($a === 'retirar' || $a === 'reactivar') {
            $id = (string)$_POST['id']; $cambio = false;
            foreach ($sitio['tours'] as $i => $t) if ($t['id'] === $id) {
                if ($a === 'retirar') $sitio['tours'][$i]['retirado'] = true; else unset($sitio['tours'][$i]['retirado']);
                $cambio = true;
            }
            if (!$cambio) throw new Exception('No encontré ese paseo');
            $resp = respaldar($raiz, ($a === 'retirar' ? 'retirar-' : 'reactivar-') . $id);
            datos_guardar($sitio, $ui, $seo);
            try { regenerar_todo(__DIR__, $raiz, $sitio, $ui, $seo, [$id]); }
            catch (Throwable $ex) { restaurar_respaldo($raiz, basename($resp)); throw new Exception('No se pudo aplicar y el sitio volvió al estado anterior: ' . $ex->getMessage()); }
            aviso('ok', $a === 'retirar' ? 'Paseo retirado. Sus direcciones antiguas llevan ahora a la página de tours.' : 'Paseo reactivado.');
            redir();
        }
        if ($a === 'restaurar') {
            $resp = respaldar($raiz, 'antes-de-restaurar');
            restaurar_respaldo($raiz, (string)$_POST['respaldo']);
            [$sitio, $ui, $seo] = datos_cargar();
            regenerar_todo(__DIR__, $raiz, $sitio, $ui, $seo);
            aviso('ok', 'Sitio restaurado desde ' . basename((string)$_POST['respaldo']) . '.');
            redir('?v=respaldos');
        }
        if ($a === 'imagen') {
            header('Content-Type: application/json');
            $r = subir_imagen($_FILES['imagen'] ?? [], $raiz, (string)($_POST['nombre'] ?? 'imagen'));
            echo json_encode(['ruta' => $r[0]]); exit;
        }
        if ($a === 'traducir') {
            header('Content-Type: application/json');
            if (empty($cfg['anthropic_key'])) { http_response_code(400); echo json_encode(['error' => 'La traducción automática no está activada: falta la clave de API en config.php.']); exit; }
            $es = json_decode((string)($_POST['es'] ?? '{}'), true) ?: [];
            echo json_encode(['en' => traducir_con_api($cfg['anthropic_key'], $es, 'en'), 'pt' => traducir_con_api($cfg['anthropic_key'], $es, 'pt')]); exit;
        }
    } catch (Throwable $ex) {
        if (in_array($a, ['imagen', 'traducir'], true)) { http_response_code(500); header('Content-Type: application/json'); echo json_encode(['error' => $ex->getMessage()]); exit; }
        aviso('err', $ex->getMessage()); redir();
    }
    redir();
}

// ---------------- vistas ----------------
$av = $_SESSION['aviso'] ?? null; unset($_SESSION['aviso']);
$vista = $_GET['v'] ?? 'lista';
header('Cache-Control: no-store');
?><!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>Panel de paseos · Brothers Tours</title>
<style>
:root{--azul:#0e2a47;--tinta:#1d2733;--gris:#5b6773;--linea:#d9dee3;--fondo:#f5f3ef;--ok:#1d6b3a;--mal:#a32020}
*{box-sizing:border-box}body{margin:0;font:16px/1.5 system-ui,-apple-system,Segoe UI,sans-serif;color:var(--tinta);background:var(--fondo)}
header{background:var(--azul);color:#fff;padding:.9rem 1.2rem;display:flex;gap:1.2rem;align-items:center;flex-wrap:wrap}
header a{color:#fff;text-decoration:none}header .t{font-weight:700;margin-right:auto}header form{margin:0}
main{max-width:1000px;margin:0 auto;padding:1.4rem 1.2rem 4rem}
h1{font-size:1.5rem;margin:.2rem 0 1rem}h2{font-size:1.15rem;margin:1.8rem 0 .6rem;border-bottom:1px solid var(--linea);padding-bottom:.3rem}
table{width:100%;border-collapse:collapse;background:#fff}th,td{text-align:left;padding:.6rem .7rem;border-bottom:1px solid var(--linea);vertical-align:middle}th{font-size:.85rem;color:var(--gris)}
.btn,button{font:inherit;border:1px solid var(--azul);background:var(--azul);color:#fff;padding:.5rem .9rem;border-radius:4px;cursor:pointer;text-decoration:none;display:inline-block}
.btn.sec,button.sec{background:#fff;color:var(--azul)}button.mal{border-color:var(--mal);background:#fff;color:var(--mal)}
.aviso{padding:.8rem 1rem;margin-bottom:1rem;border-left:4px solid var(--ok);background:#fff}.aviso.err{border-color:var(--mal)}.aviso ul{margin:.3rem 0 0 1.1rem;padding:0}
label{display:block;font-weight:600;margin:.8rem 0 .2rem;font-size:.92rem}label small{font-weight:400;color:var(--gris)}
input[type=text],input[type=number],select,textarea{width:100%;font:inherit;padding:.5rem .6rem;border:1px solid #b9c1c9;border-radius:4px;background:#fff}
textarea{min-height:5.2rem}.fila{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:0 1rem}
.idioma{background:#fff;border:1px solid var(--linea);padding:.2rem 1rem 1rem;margin-top:.8rem}
.tabs{display:flex;gap:.4rem;margin-top:1rem}.tabs button{background:#fff;color:var(--azul)}.tabs button.on{background:var(--azul);color:#fff}
.nota{color:var(--gris);font-size:.88rem}.acciones{display:flex;gap:.6rem;flex-wrap:wrap;margin-top:1.4rem}
.login{max-width:340px;margin:12vh auto;background:#fff;padding:1.4rem;border:1px solid var(--linea)}
.estado-retirado{color:var(--gris)}
</style></head><body>
<?php if (!$autenticado): ?>
<div class="login"><h1>Panel de paseos</h1>
<?php if (!$cfg): ?><p class="aviso err">El panel aún no tiene clave configurada.</p>
<?php else: ?>
<?php if ($av): ?><p class="aviso err"><?= e(is_array($av[1]) ? implode(' ', $av[1]) : $av[1]) ?></p><?php endif; ?>
<form method="post"><input type="hidden" name="a" value="login">
<label>Usuario</label><input type="text" name="u" autocomplete="username" required autofocus>
<label>Clave</label><input type="password" name="p" autocomplete="current-password" required style="width:100%;font:inherit;padding:.5rem .6rem;border:1px solid #b9c1c9;border-radius:4px">
<div class="acciones"><button>Entrar</button></div></form>
<?php endif; ?></div></body></html>
<?php exit; endif;

[$sitio, $ui, $seo] = datos_cargar();
?>
<header><span class="t">Panel de paseos · Brothers Tours</span>
<a href="./">Paseos</a><a href="./?v=nuevo">Agregar paseo</a><a href="./?v=respaldos">Respaldos</a><a href="/" target="_blank" rel="noopener">Ver el sitio</a>
<form method="post"><input type="hidden" name="a" value="salir"><input type="hidden" name="csrf" value="<?= e($csrf) ?>"><button class="sec">Salir</button></form></header>
<main>
<?php if ($av): ?><div class="aviso <?= $av[0] === 'err' ? 'err' : '' ?>"><?php if (is_array($av[1])): ?><strong>Falta corregir:</strong><ul><?php foreach ($av[1] as $m): ?><li><?= e($m) ?></li><?php endforeach; ?></ul><?php else: ?><?= e($av[1]) ?><?php endif; ?></div><?php endif; ?>

<?php if ($vista === 'lista'): ?>
<h1>Paseos</h1>
<table><tr><th>Paseo</th><th>Categoría</th><th>Desde</th><th>Estado</th><th></th></tr>
<?php foreach ($sitio['tours'] as $t): if (!isset($seo[$t['id']])) continue; $n = tour_en_idioma($sitio, $ui, $t['id'], 'es'); $ret = !empty($t['retirado']); ?>
<tr class="<?= $ret ? 'estado-retirado' : '' ?>"><td><?= e($n['name']) ?></td><td><?= e($t['catLabel']) ?></td><td>US$<?= (int)$t['price']['from'] ?></td>
<td><?= $ret ? 'Retirado' : 'Publicado' ?></td>
<td style="white-space:nowrap"><a class="btn sec" href="?v=editar&id=<?= e(urlencode($t['id'])) ?>">Editar</a>
<?php if (!$ret): ?><a class="btn sec" target="_blank" rel="noopener" href="<?= e(ruta_pagina($seo, $t['id'], 'es')) ?>">Ver</a><?php endif; ?>
<form method="post" style="display:inline" onsubmit="return confirm('<?= $ret ? 'Reactivar este paseo' : 'Retirar este paseo: su página dejará de existir y sus direcciones llevarán a Tours' ?>. ¿Continuar?')">
<input type="hidden" name="a" value="<?= $ret ? 'reactivar' : 'retirar' ?>"><input type="hidden" name="id" value="<?= e($t['id']) ?>"><input type="hidden" name="csrf" value="<?= e($csrf) ?>"><button class="<?= $ret ? 'sec' : 'mal' ?>"><?= $ret ? 'Reactivar' : 'Retirar' ?></button></form></td></tr>
<?php endforeach; ?></table>
<p class="nota">Cada cambio se publica al guardarlo y deja un respaldo del sitio completo. Si algo sale mal, restáuralo desde Respaldos.</p>

<?php elseif ($vista === 'respaldos'): ?>
<h1>Respaldos</h1><p class="nota">Se crea uno antes de cada publicación. Se guardan los 20 más recientes.</p>
<table><tr><th>Respaldo</th><th>Tamaño</th><th></th></tr>
<?php foreach (lista_respaldos() as $r): ?><tr><td><?= e($r['nombre']) ?></td><td><?= $r['mb'] ?> MB</td><td>
<form method="post" onsubmit="return confirm('Volver el sitio al estado de este respaldo. ¿Continuar?')"><input type="hidden" name="a" value="restaurar"><input type="hidden" name="respaldo" value="<?= e($r['nombre']) ?>"><input type="hidden" name="csrf" value="<?= e($csrf) ?>"><button class="sec">Restaurar</button></form></td></tr>
<?php endforeach; ?></table>

<?php elseif ($vista === 'editar' || $vista === 'nuevo'):
    $nuevo = $vista === 'nuevo';
    $id = $nuevo ? '' : (string)($_GET['id'] ?? '');
    $bor = $_SESSION['borrador'] ?? null;
    if ($nuevo) { $F = ['base' => ['cat' => 'montana', 'season' => 'Todo el año', 'price' => ['from' => '', 'per' => 'adult']], 'L' => array_fill_keys(LANGS, array_fill_keys(['name','tagline','intro','meetShort','notes','pickup','highlights','includes','notIncluded','slug','title','h1','desc'], ''))]; }
    else { $F = paseo_para_formulario($sitio, $ui, $seo, $id); if (!$F['base']) { echo '<p>No existe ese paseo.</p></main></body></html>'; exit; } }
    $b = $F['base'];
    $v = fn($k, $d = '') => e((string)($bor[$k] ?? ($b[$k] ?? $d)));
    $vl = fn($L, $k) => e((string)($bor["{$L}_$k"] ?? $F['L'][$L][$k]));
    $idiomas = ['es' => 'Español', 'en' => 'Inglés', 'pt' => 'Portugués'];
?>
<h1><?= $nuevo ? 'Agregar paseo' : 'Editar: ' . e($F['L']['es']['name']) ?></h1>
<form method="post" id="form" novalidate>
<input type="hidden" name="a" value="guardar"><input type="hidden" name="csrf" value="<?= e($csrf) ?>"><input type="hidden" name="nuevo" value="<?= $nuevo ? '1' : '0' ?>">
<?php if ($nuevo): ?><label>Dirección en español <small>(minúsculas, números y guiones; ej. tour-cajon-del-maipo. No se puede cambiar después)</small></label><input type="text" name="id" value="<?= e($bor['id'] ?? '') ?>" required>
<?php else: ?><input type="hidden" name="id" value="<?= e($id) ?>"><p class="nota">Dirección: <?= e(ruta_pagina($seo, $id, 'es')) ?></p><?php endif; ?>

<h2>Datos del paseo</h2>
<div class="fila">
<div><label>Categoría</label><select name="cat"><?php foreach (CATEGORIAS as $k => $n): ?><option value="<?= $k ?>" <?= ($bor['cat'] ?? $b['cat']) === $k ? 'selected' : '' ?>><?= e($n) ?></option><?php endforeach; ?></select></div>
<div><label>Temporada</label><select name="season"><?php foreach (['Todo el año', 'Invierno', 'Primavera a otoño'] as $n): ?><option <?= ($bor['season'] ?? $b['season']) === $n ? 'selected' : '' ?>><?= e($n) ?></option><?php endforeach; ?></select></div>
<div><label>Precio desde (US$)</label><input type="number" name="price_from" min="1" value="<?= e((string)($bor['price_from'] ?? $b['price']['from'])) ?>"></div>
<div><label>Precio por</label><select name="price_per"><option value="adult" <?= ($bor['price_per'] ?? $b['price']['per']) === 'adult' ? 'selected' : '' ?>>adulto</option><option value="group" <?= ($bor['price_per'] ?? $b['price']['per']) === 'group' ? 'selected' : '' ?>>grupo</option></select></div>
<div><label>Duración <small>(ej. 10 h)</small></label><input type="text" name="duration" value="<?= $v('duration') ?>"></div>
<div><label>Altitud, texto <small>(ej. ≈ 2.500 m)</small></label><input type="text" name="altLabel" value="<?= $v('altLabel') ?>"></div>
<div><label>Altitud en metros <small>(para el mapa)</small></label><input type="number" name="alt" value="<?= $v('alt', '0') ?>"></div>
<div><label>Longitud oeste <small>(ej. 70.08, para el mapa)</small></label><input type="text" name="lon" value="<?= $v('lon') ?>"></div>
<div><label>Coordenadas <small>(ej. 33°40′S 70°05′O)</small></label><input type="text" name="coords" value="<?= $v('coords') ?>"></div>
<div><label>Traslado desde Santiago <small>(ej. ≈ 2 h 30; vacío si es a pie)</small></label><input type="text" name="drive" value="<?= $v('drive') ?>"></div>
<div><label>Kilómetros</label><input type="number" name="km" value="<?= $v('km', '0') ?>"></div>
<div><label>Idiomas del guía <small>(ej. ES · EN · PT)</small></label><input type="text" name="langs" value="<?= $v('langs') ?>"></div>
<div><label>Grupo máximo</label><input type="number" name="groupMax" value="<?= $v('groupMax') ?>"></div>
<div><label>Edades <small>(ej. 5–80)</small></label><input type="text" name="ages" value="<?= $v('ages') ?>"></div>
<div><label>Código de Bókun <small>(solo números; vacío si no reserva en línea)</small></label><input type="text" name="bokun" value="<?= $v('bokun') ?>"></div>
<div><label>Enlace de TripAdvisor <small>(opcional)</small></label><input type="text" name="ta" value="<?= $v('ta') ?>"></div>
<div><label>Video de YouTube <small>(código, opcional)</small></label><input type="text" name="video" value="<?= $v('video') ?>"></div>
</div>
<label>Imagen principal <small>(ruta; usa el botón para subir una imagen nueva)</small></label>
<div style="display:flex;gap:.6rem"><input type="text" name="img" id="img" value="<?= $v('img') ?>"><input type="file" id="subir" accept="image/jpeg,image/png,image/webp"></div>
<label>Más fotos <small>(una ruta por línea; las subidas aparecen aquí)</small></label><textarea name="gallery" id="gallery"><?= e((string)($bor['gallery'] ?? implode("\n", $b['gallery'] ?? []))) ?></textarea>
<label><input type="checkbox" name="featured" value="1" <?= !empty($bor ? ($bor['featured'] ?? '') : ($b['featured'] ?? '')) ? 'checked' : '' ?>> Destacado en la portada</label>

<div class="tabs"><?php foreach ($idiomas as $L => $n): ?><button type="button" class="<?= $L === 'es' ? 'on' : '' ?>" data-tab="<?= $L ?>"><?= $n ?></button><?php endforeach; ?><button type="button" class="sec" id="traducir" style="margin-left:auto">Proponer inglés y portugués desde el español</button></div>
<?php foreach ($idiomas as $L => $n): ?>
<div class="idioma" data-pane="<?= $L ?>" <?= $L !== 'es' ? 'hidden' : '' ?>>
<h2><?= $n ?></h2>
<label>Nombre del paseo</label><input type="text" name="<?= $L ?>_name" value="<?= $vl($L, 'name') ?>">
<label>Frase corta</label><input type="text" name="<?= $L ?>_tagline" value="<?= $vl($L, 'tagline') ?>">
<label>Introducción</label><textarea name="<?= $L ?>_intro"><?= $vl($L, 'intro') ?></textarea>
<label>Lo que vas a vivir <small>(una línea por punto)</small></label><textarea name="<?= $L ?>_highlights"><?= $vl($L, 'highlights') ?></textarea>
<label>Incluye <small>(una línea por punto)</small></label><textarea name="<?= $L ?>_includes"><?= $vl($L, 'includes') ?></textarea>
<label>No incluye <small>(opcional)</small></label><textarea name="<?= $L ?>_notIncluded"><?= $vl($L, 'notIncluded') ?></textarea>
<label>Recogida <small>(opcional)</small></label><input type="text" name="<?= $L ?>_pickup" value="<?= $vl($L, 'pickup') ?>">
<label>Notas <small>(opcional)</small></label><input type="text" name="<?= $L ?>_notes" value="<?= $vl($L, 'notes') ?>">
<label>Punto de encuentro <small>(solo si no hay traslado)</small></label><input type="text" name="<?= $L ?>_meetShort" value="<?= $vl($L, 'meetShort') ?>">
<h2>Cómo se ve en Google</h2>
<?php if ($L !== 'es'): ?><label>Dirección en <?= $n ?> <small><?= $nuevo ? '(minúsculas y guiones; no se puede cambiar después)' : '(fija)' ?></small></label><input type="text" name="<?= $L ?>_slug" value="<?= $vl($L, 'slug') ?>" <?= $nuevo ? '' : 'readonly' ?>><?php endif; ?>
<label>Título para Google <small>(hasta 60 caracteres)</small></label><input type="text" name="<?= $L ?>_title" value="<?= $vl($L, 'title') ?>">
<label>Título de la página</label><input type="text" name="<?= $L ?>_h1" value="<?= $vl($L, 'h1') ?>">
<label>Descripción para Google <small>(entre 70 y 160 caracteres)</small></label><textarea name="<?= $L ?>_desc"><?= $vl($L, 'desc') ?></textarea>
</div>
<?php endforeach; ?>
<div class="acciones"><button>Guardar y publicar</button><a class="btn sec" href="./">Cancelar</a></div>
<p class="nota">Al publicar se crea un respaldo del sitio, se regeneran las páginas del paseo, la portada, el mapa, el sitemap y las redirecciones.</p>
</form>
<script>
const csrf = <?= json_encode($csrf) ?>;
document.querySelectorAll('[data-tab]').forEach(b => b.addEventListener('click', () => {
  document.querySelectorAll('[data-tab]').forEach(x => x.classList.toggle('on', x === b));
  document.querySelectorAll('[data-pane]').forEach(p => p.hidden = p.dataset.pane !== b.dataset.tab);
}));
document.getElementById('subir').addEventListener('change', async ev => {
  const f = ev.target.files[0]; if (!f) return;
  const fd = new FormData(); fd.append('a', 'imagen'); fd.append('csrf', csrf); fd.append('imagen', f);
  fd.append('nombre', (document.querySelector('[name=id]').value || 'paseo') + '-' + Date.now().toString(36));
  const r = await fetch('./', { method: 'POST', body: fd }); const j = await r.json();
  if (j.error) { alert(j.error); return; }
  const img = document.getElementById('img');
  if (!img.value) img.value = j.ruta; else { const g = document.getElementById('gallery'); g.value = (g.value ? g.value + '\n' : '') + j.ruta; }
  alert('Imagen subida: ' + j.ruta);
});
document.getElementById('traducir').addEventListener('click', async () => {
  const q = n => document.querySelector('[name=es_' + n + ']').value;
  const es = {name: q('name'), tagline: q('tagline'), intro: q('intro'), highlights: q('highlights').split('\n').filter(Boolean), includes: q('includes').split('\n').filter(Boolean), notIncluded: q('notIncluded').split('\n').filter(Boolean), pickup: q('pickup'), notes: q('notes'), meetShort: q('meetShort'), title: q('title'), h1: q('h1'), desc: q('desc')};
  const fd = new FormData(); fd.append('a', 'traducir'); fd.append('csrf', csrf); fd.append('es', JSON.stringify(es));
  const r = await fetch('./', { method: 'POST', body: fd }); const j = await r.json();
  if (j.error) { alert(j.error); return; }
  for (const L of ['en', 'pt']) for (const k in j[L]) { const el = document.querySelector('[name=' + L + '_' + k + ']'); if (el) el.value = Array.isArray(j[L][k]) ? j[L][k].join('\n') : j[L][k]; }
  alert('Propuesta lista en inglés y portugués. Revísala antes de publicar.');
});
</script>
<?php endif; ?>
</main></body></html>
