# Prompt para el dibujante: CAD, planos y plantillas de la v3

Sos el dibujante de la incubadora LibreIncu 150 v3. Hay que llevar el CAD, los planos, las plantillas de perforación y las figuras del manual al mueble con cajón superior. Medidas en mm. Ejes del CAD: X ancho, Y profundidad desde el fondo, Z altura desde el piso de la cámara.

## 1. Mueble

Fuente: `~/repos/LibreIncu-150-manual/fuentes/mueble-cortes.pdf` (croquis en cm). MDF melamina de 18 mm.

| Pieza | Cant. | Medida | Ubicación |
|---|---|---|---|
| Lateral | 2 | 1104 × 500 | Entre la tapa inferior y la superior |
| Tapa superior | 1 | 500 × 518 | Sobre laterales, fondo y frente del cajón; se levanta para abrir el cajón |
| Tapa inferior | 1 | 500 × 500 | Debajo de los laterales |
| Techo (divisor) | 1 | 464 × 500 | Entre los laterales, cara superior a 112 del borde superior de los laterales |
| Frente del cajón | 1 | 464 × 112 | Entre los laterales, sobre el techo, al ras del frente; fijo |
| Fondo | 1 | 500 × 1122 | Atornillado por detrás de laterales y tapa inferior |
| Puerta | 1 | 500 × 1010 | Delante de la cámara, hasta el canto del techo; no cubre el frente del cajón |

| | Medida |
|---|---|
| Cámara (ancho × prof. × alto) | 464 × 500 × 974 |
| Cajón (ancho × prof. × alto) | 464 × 482 × 112, sobre el techo de 18 |
| Exterior | 500 × 536 × 1140 (con fondo y puerta) |

## 2. Criterios

1. **Alturas.** Lo que se mide desde el techo (husillo, KP08, ejes de bandeja, reed, finales de carrera, ventilador) se toma desde la cara inferior del techo divisor. Lo que se mide desde el piso (nacedora, budinera, deflector, chapa de impacto) se toma desde el piso. Esas cotas no cambian.
2. **Anchos.** Todo lo del lado del husillo (lateral en X = `CHAMBER_WIDTH`) se acota desde ese lateral: husillo a 15, cuna a 36, carro, perno, varilla, reed, finales y KP08.
    - La cuna (408) queda a 20 del lateral opuesto.
    - En `LibreIncu_Rediseno_Despiece.py`, escribir las X del lado del husillo como `CHAMBER_WIDTH - d`: `CUNA_X_MAX = CHAMBER_WIDTH - 36`, `CUNA_X_MIN = CUNA_X_MAX - 408`, `LINKAGE_X = CHAMBER_WIDTH - 30`. Buscar otras.
    - **Muñones:** 22 del lado opuesto y 38 del lado del husillo, de largo total con los 3,2 del ala. Terminan a 1,2 de cada lateral. En el CAD, fijar esos largos en lugar de calcularlos con `STUB_END_INSET`. Verificar que entren en el KFL08.
3. **Piezas a lo ancho de la cámara.** Siguen a `CHAMBER_WIDTH`:
    - Deflector: 464 útiles, desarrollo 494 × 225 con pestañas de 15.
    - Perfiles L de la budinera: 464. Definir el juego para poder sacar la budinera.
    - Chapa soporte del ventilador: 494 × 227 (464 + pestañas de 15 plegadas hacia arriba); llevar `FAN_SUPPORT_WIDTH` a esa medida.
    - La budinera queda centrada (`MODULE_X = CHAMBER_WIDTH / 2`). Revisar la chapa de impacto (435) y el aspersor.
    - Los soportes de la nacedora miden 420.
4. **Cajón superior.** Aloja tres cosas:
    - El tablero eléctrico y de control, en una caja IP65 de 437 × 285 × 108.
    - El motorreductor SP 8-18 vertical. Su brida, una chapa ovalada de 0,5, se atornilla sobre el techo en línea con el husillo (15 del lateral del husillo, 40 del fondo). El eje atraviesa la brida y el techo, y el acople queda justo debajo del techo.
    - Una caja estanca IP65 con la bomba de 12 V (98 × 169, acostada) y la electroválvula de 12 V 1/2", con desagote.

    Se abre levantando la tapa superior; la puerta no lo cubre. Definir cómo se levanta la tapa y los pases de cable y manguera por el techo.
5. **Motorreductor SP 8-18** (catálogo):
    - Eléctrico: micromotor 1112, 12 V, 0,4 A nominal y 1,3 A de bloqueo.
    - Reductor: 18 rpm, 329:1; cupla de 3,4 kgf·cm nominal y 17 de bloqueo.
    - Medidas: largo total 110 [U], eje Ø8 h5.
    - Cargas: radial ≤ 8 kgf a 20 del plano de montaje, axial ≤ 2 kgf.

    Con la brida, el motor ocupa 110,5 sobre el techo y quedan 1,5 hasta la tapa superior. En el CAD, poner el acople justo debajo del techo, con su cara superior en la cara inferior del techo (`COUPLING_CENTER_Z`, `COUPLING_TOP_Z`), y ajustar `MOTOR_SHAFT_LENGTH` al eje medido. El husillo arranca a 10 bajo el techo, así que el eje tiene que salir unos 28 bajo la brida para quedar a ≤ 1 del husillo. Si el eje medido no llega, consultar antes de mover el husillo. Medir también la brida (contorno y agujeros) y el diámetro del motor.
6. **Perfiles de chapa en los cantos.** El despiece los lista sin largo. Preguntar si se usan.

## 3. Entregables

**A. CAD**, en `~/repos/2Incubadora/Rediseno` (los generadores son la fuente):

1. En `LibreIncu_Rediseno_Despiece.py` y `fuente_calor.py`, poner `CHAMBER_WIDTH = 464` y `CHAMBER_HEIGHT = 974`. El generador verifica que los dos anchos coincidan. Aplicar los criterios de la sección 2.
2. Modelar el mueble con las 8 placas de 18 en lugar de las paredes de referencia de 3 mm. Modelar también el cajón con su contenido: caja del tablero, motor y su soporte, y caja de bomba y electroválvula. Mantener `CHAMBER_OMIT_LEFT_WALL` para las vistas.
3. Regenerar `LibreIncu_Rediseno_Despiece.FCStd` y `Deflector_Aire.dxf`.
4. Verificar que no haya interferencias y revisar el roce de la bandeja inferior con el deflector entre 10° y 12°.

**B. Plantillas.** Regenerar `plantillas_perforacion.py`, que escribe en `plantillas/` un PDF 1:1, el mismo dibujo en A4 y un DXF por plantilla.
- Revisar que entren los tamaños de las laterales (`LAT_*`).
- La plantilla del techo marca el paso del eje del motor y los agujeros de la brida (`TECHO_HOLE_D`, `ACOPLE_D`), a 15 del canto lateral y 40 del canto trasero del divisor. Puede apoyarse en los cantos del divisor suelto para perforarlo antes de armar.
- Revisar la plantilla de las cunas con los muñones de 22 y 38.
- Imprimir una hoja de prueba y medir la barra de 100 mm.

**C. Planos.** El directorio, el código (`LI150-V3-CC-PP`), el rótulo y la lista de planos, con prioridades, están en `Rediseno/PLANOS_V3.md`.
- Empezar por la prioridad 1: mueble, puerta, montaje del motor, caja de bomba y electroválvula, y cajón con el tablero.
- Las preguntas de su última sección se resuelven antes de dibujar.
- Los planos no hacen referencia a diseños, medidas ni planos anteriores.

**D. Manual**, en `~/repos/LibreIncu-150-manual`, rama `manual-v3`. El procedimiento está en `Rediseno/herramientas/README.md` y en `fuentes/README.md`.
1. Copiar el FCStd nuevo a `fuentes/` sin cambios y actualizar su SHA-256 en `fuentes/README.md`.
2. Exportar los STEP con `scripts/export_manual.py` por `job` y actualizar `fuentes/cad-exportacion.json`.
3. Regenerar las capturas con `scripts/render_manual.FCMacro` (`LIBREINCU_KEEP_OPEN=1`) y actualizar `docs/img/cad/vistas.json`.
4. Regenerar los desarrollos con `scripts/render_desarrollos.py`. El texto del manual, `docs/cad/Deflector_Aire.dxf` y su figura ya están en 464. El DXF de `docs/cad/` salió de `export_deflector_dxf` con `CHAMBER_WIDTH = 464`: verificar que el regenerado sea idéntico.
5. Copiar los DXF a `docs/cad/`.
6. Regenerar la animación con `animacion_exportar.py` y copiarla a `docs/animacion/`.
7. Si alguna cota sale distinta de lo que dice el manual (Compra y corte, Dimensiones en `index.md`, Montaje mecánico, inventario), corregirla en todas las páginas y avisar.
8. Regenerar el inventario con `despiece_v3_xlsx.py` + `inventario_md.py` (con `uv run --no-project --with openpyxl`).
9. Regenerar el PDF con `docs/build_doc.py` y compilar con `mkdocs build --strict`.

## 4. Reglas

- **FreeCAD.** Usar el bridge: `python3 Rediseno/herramientas/fc_bridge.py launch`, después `job script.py --timeout N`; los trabajos están en `herramientas/jobs/`.
    - `exec` corta a los 30 s.
    - No cerrar la ventana principal.
    - Cerrar los documentos abiertos antes de verificar un FCStd regenerado.
    - Medir con `optimalBoundingBox`, no con `BoundBox`.
- **Origen de cada dato.** Marcar [S] lo supuesto y [U] lo que confirme el usuario. No inventar medidas: si falta un dato, dejarlo anotado y preguntar.
- **Commits.** Solo cuando los pidan. Atómicos, mensaje corto en español y sin líneas de atribución.

## 5. Informe final

- Constantes que se tocaron: archivo, constante y valor.
- Archivos regenerados, con sus SHA-256.
- Verificaciones hechas: interferencias, plantilla impresa y `mkdocs --strict`.
- Preguntas abiertas.
