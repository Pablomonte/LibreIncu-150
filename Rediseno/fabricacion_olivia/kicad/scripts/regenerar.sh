#!/bin/sh
# Olivia v0.2.1 — rehace el diseño y el paquete de producción desde el diseño
# original v0.2 de Proyecto-Incubadora (que no se modifica).
#
# Uso: sh regenerar.sh [dir_original_v0.2]
set -e
HERE=$(dirname "$(readlink -f "$0")")
BASE=$(readlink -f "$HERE/../..")                     # fabricacion_olivia/
# diseño original: en el fork, Rediseno/ está dentro de Proyecto-Incubadora;
# en el árbol local, Rediseno/ y Proyecto-Incubadora/ son hermanos
if [ -n "$1" ]; then
    SRC=$1
elif [ -d "$BASE/../../HardWare/Electro/Olivia_control/v0.2" ]; then
    SRC=$BASE/../../HardWare/Electro/Olivia_control/v0.2
else
    SRC=$BASE/../../Proyecto-Incubadora/HardWare/Electro/Olivia_control/v0.2
fi
[ -f "$SRC/v0.2.kicad_pcb" ] || { echo "no encuentro el diseño original en $SRC" >&2; exit 1; }
P=$BASE/kicad/olivia_v0.2.1

# 1. copia del original con el nombre de proyecto nuevo
mkdir -p "$P/lib"
cp "$SRC/v0.2.kicad_pro" "$P/olivia_v0.2.1.kicad_pro"
cp "$SRC/v0.2.kicad_sch" "$P/olivia_v0.2.1.kicad_sch"
cp "$SRC/v0.2.kicad_pcb" "$P/olivia_v0.2.1.kicad_pcb"
for f in "$SRC"/lib/*; do
    case "$f" in *.bak) ;; *) cp "$f" "$P/lib/" ;; esac
done
sed -i 's/(project "v0.2"/(project "olivia_v0.2.1"/g' "$P/olivia_v0.2.1.kicad_sch"
sed -i 's/(sheetfile "v0.2.kicad_sch")/(sheetfile "olivia_v0.2.1.kicad_sch")/g' "$P/olivia_v0.2.1.kicad_pcb"
sed -i 's/"filename": "v0.2.kicad_pro"/"filename": "olivia_v0.2.1.kicad_pro"/; s/"step": "v0.2.step"/"step": "olivia_v0.2.1.step"/' "$P/olivia_v0.2.1.kicad_pro"
rm -rf "$P/lib/Olivia.pretty"

# 2. borneras, campos, valores y DNP (PCB y esquemático)
python3 "$HERE/actualizar_pcb.py" "$P"
python3 "$HERE/actualizar_sch.py" "$P"

# 3. paquete de producción + verificación de coherencia
python3 "$HERE/exportar_produccion.py" "$P" "$BASE/produccion"
