#!/bin/bash
# Crea panel/config.php con la clave del panel. Se corre en tu Mac; la clave no se muestra ni se guarda en claro.
cd "$(dirname "$0")" || exit 1
read -r -p "Usuario del panel (por ejemplo philippe): " U
read -r -s -p "Clave nueva (minimo 12 caracteres): " P1; echo
read -r -s -p "Repite la clave: " P2; echo
[ "$P1" = "$P2" ] || { echo "No coinciden."; exit 1; }
[ ${#P1} -ge 12 ] || { echo "Muy corta."; exit 1; }
export PANEL_U="$U" PANEL_P="$P1"
KEY_LINE=""
php -r '
$h = password_hash(getenv("PANEL_P"), PASSWORD_DEFAULT);
$cfg = "<?php\nreturn [\n  \"usuario\" => " . var_export(getenv("PANEL_U"), true) . ",\n  \"clave_hash\" => " . var_export($h, true) . ",\n  \"anthropic_key\" => \"\", // opcional: clave de API para la traduccion automatica\n];\n";
file_put_contents("config.php", $cfg); chmod("config.php", 0600);
'
unset PANEL_U PANEL_P P1 P2
echo "Listo: panel/config.php creado. Subelo al hosting junto al panel."
