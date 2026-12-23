# Placa Olivia v0.2.1: fabricación

Diseño y paquete de producción de la placa de control Olivia, con los conectores que realmente se montan. Consolidado el 23/12/2026.

## Qué mandar al proveedor

`produccion/olivia_v0.2.1_produccion.zip` (también descomprimido en `produccion/`):

| Archivo | Contenido |
|---|---|
| `gerber/`, `drill/` | Gerber RS-274X, Excellon en mm y mapas de agujeros |
| `olivia_v0.2.1_BOM.xlsx` / `.csv` | 21 líneas y 42 piezas por placa, con fabricante y MPN; al final, las posiciones que no se montan |
| `olivia_v0.2.1_CPL.csv` | Posiciones para pick and place (solo lo que se monta) |
| `ensamble_superior.pdf`, `ensamble_inferior.pdf` | Planos de ensamble, con las posiciones DNP tachadas |
| `esquematico.pdf` | Esquemático |
| `PCB_specs.txt` | 2 capas, FR-4, 90 × 100 mm, 1,6 mm, 1 oz, 10/10 mil, agujero mínimo 0,2 mm, verde/blanco, HASL sin plomo |
| `LEEME_ensamble.txt` | DNP, polaridades y orientación de borneras (español e inglés) |
| `BR1_polaridad.png`, `foto_referencia.jpg` | Polaridad de BR1 y foto de la placa en uso |

Gerber, BOM, CPL y planos salen del mismo diseño y coinciden entre sí (ver Verificación).

## Qué se monta

- **Borneras:** J2–J5 KEFA KF128-2.54-2P, J6 KF128-2.54-3P, J9 y J11 KF128-2.54-4P; J14–J16 Phoenix MKDS 5/2-7,62 (1868076).
- **Headers:** J1 (2×3) y J7 (1×2).
- **No se montan (DNP):** J8, J10, J12, J13 (sin conector), U6 (header y módulo los pone AlterMundi), PS1 y U5.
- **Componentes con sustituto o aclaración:**
  - U4: OCIC CYTLP181(GB-TP), con alternativa Everlight EL357N(C)(TA)-G. El TLP181 de Toshiba está discontinuado.
  - U2/U3: MOC3041SM.
  - C9: TAJC476K020RNJ (20 V, sobre la red de 12 V).
  - F1: 0466.500NRHF.
  - Q1/Q2: Slkor BTA16-800B, con alternativa ST BTA16-800BWRG.
- **Polaridad:** BR1 lleva el "+" en el pad conectado a R11 (red 380V). En C9/C11, la marca "|" es el positivo.
- **Entrada de cable:** en las KF128, del lado de la doble línea de la serigrafía. En J14–J16, hacia el borde.

La fuente única de valores, fabricantes, MPN, DNP y orientación de borneras es `kicad/scripts/olivia_bom.json`.

## Diseño: `kicad/olivia_v0.2.1/`

Es una copia del diseño de `Proyecto-Incubadora/HardWare/Electro/Olivia_control/v0.2` (md5 `8f3dc64c…` / `dd8f6e9a…`; ese repo no se tocó). Sobre esa copia:

- **Footprints nuevos** en `lib/Olivia.pretty`: KF128-2.54 (2, 3 y 4 polos) y MKDS 5/2-7,62.
  - Usan **exactamente los mismos pads** que los Molex SL y GMSTBA originales, así que el cobre es el de la placa ya fabricada y probada.
  - Cambian la serigrafía, la capa Fab y el courtyard.
  - Cada bornera tiene una variante según hacia dónde va la entrada de cable (`_WireEntryTop` / `_WireEntryBottom`).
- **Esquemático y PCB:** campos `Manufacturer` y `MPN` y valores actualizados (U2/U3, U4, C9, C11).
- **DNP:** se marca en el PCB, que es de donde salen el CPL y las cruces de los planos de ensamble, y en la BOM, que filtra según `olivia_bom.json`. El esquemático no tacha esas posiciones.
- **Formato KiCad 9:** abre también en KiCad 10. Proyecto, tablas de librerías y símbolos propios (`lib/`) incluidos.

### Regenerar

```sh
sh kicad/scripts/regenerar.sh
```

El script rehace todo desde el diseño original v0.2:
- copia el diseño y le cambia el nombre de proyecto;
- `actualizar_pcb.py` modifica en el `.kicad_pcb` borneras, campos y DNP (edición de texto, sin tocar los pads);
- `actualizar_sch.py` hace lo mismo en el `.kicad_sch`;
- `exportar_produccion.py` arma `produccion/` con kicad-cli (flatpak), verifica la coherencia entre BOM, CPL, esquemático y PCB, y genera el zip.

Para cambiar un MPN, un DNP o la orientación de una bornera, se edita `olivia_bom.json` y se corre de nuevo. `comparar_cobre.py` compara dos exportaciones de Gerber y drill.

## Verificación (23/12/2026)

- **Cobre idéntico:** F/B Cu, máscara, pasta, contorno y agujeros PTH/NPTH del paquete coinciden exactamente con los del diseño original (`kicad/scripts/comparar_cobre.py`). Solo cambia la serigrafía inferior.
- **Esquemático = PCB:** `kicad-cli pcb drc --schematic-parity` da los mismos 42 avisos inofensivos que el original (campo Datasheet "~" contra "", logos REF**).
  - Suma 7 avisos de "No rellenar difiere" (J8, J10, J12, J13, U6, PS1, U5), esperados porque el DNP no se marca en el esquemático.
  - No hay otras diferencias.
- **DRC:** sin violaciones nuevas.
  - Los avisos de footprint distinto de la librería bajan de 44 a 35, y las 10 borneras coinciden con su librería.
  - Los de serigrafía quedan iguales al original.
- **ERC:** los mismos 5 errores del original (pin_to_pin y power_pin_not_driven, que vienen del diseño).
  - Como ahora el proyecto encuentra sus librerías propias, desaparecen los 2 avisos de librería no encontrada y los de símbolo distinto de la librería pasan de 1 a 2.
- **BOM contra CPL y PCB:** las 42 referencias montadas están en el CPL, sin DNP, con MPN y con el mismo footprint en esquemático y PCB.
- **Planos revisados contra la foto de uso:** borneras y entradas de cable del lado correcto, posiciones DNP tachadas.

## Carpetas

```
produccion/               paquete para enviar (se regenera con exportar_produccion.py)
kicad/olivia_v0.2.1/      diseño KiCad
kicad/scripts/            olivia_bom.json, scripts y archivos fijos del paquete (produccion_estatico/)
```

Las cotizaciones, la correspondencia con proveedores y los archivos de la primera tanda quedan fuera del repositorio.

## Fuera de esta carpeta

`HardWare/Electro/Olivia_control/v0.2` de Proyecto-Incubadora sigue con Gerbers de ago-2025 (sin contorno), una BOM vieja y especificaciones con máscara púrpura: para fabricar, usar `produccion/`.
