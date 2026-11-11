# Fuente de calor LibreIncu — contacto resistencia ↔ budinera (handoff 2026-11-10)

Estado: diseño propuesto y aceptado por Pablo ("perfecto hasta aquí"). Falta: medir la base real,
fabricar, ensayar. Marcas: **[V]** verificado en archivo/fuente · **[U]** dato del usuario ·
**[S]** supuesto · **[E]** estimación a mano (no medida).

## 1. Fuentes en disco [V]

| Qué | Ruta |
|---|---|
| BOM: "Resistencia calefactora, 1, 200W (tipo panchera industrial)" | `/home/pablo/repos/Proyecto-Incubadora/HardWare/Electro/libreincu_BOM.csv` (línea 9) |
| Manual viejo: resistencia 200 W "en la bandeja budinera", TRIAC | `/home/pablo/repos/2Incubadora/Manual_Montaje.md` §6.2 (líneas 214–221) |
| Ensayo térmico 07/11/2026 (CSV `;`, 719 filas, 13:56:26–14:56:19, cada ~5 s, S1–S7) | `/home/pablo/repos/2Incubadora/Rediseno/Caracterización térmica/libreincu_·_caracterización_térmica_libreincu_·_caracterización_térmica.csv` (+ `.ods`/`.xls`) |
| Capturas del tablero del ensayo | misma carpeta: `Screenshot_20261107_145941.png`, `Screenshot_20261107_150117.png` |
| CAD de la bandeja (para modelar el módulo) | `/home/pablo/repos/2Incubadora/Rediseno/chapa_bandeja.FCStd` |

**Discrepancia de pin del TRIAC [V]:** `Manual_Montaje.md` dice GPIO25; los docs de la rama
`LibreIncu-150` (`docs/instalacion-electrica.md`, `docs/troubleshooting.md`) dicen GPIO14. Sin resolver.

## 2. Ensayo del 07/11 [V]

- Cámara 100 × 50 × 50 cm; ventilador arriba, deflector, resistencia + humidificador abajo; consigna 37,5 °C.
- Tablero (ventana 13:59–14:59): media 7 sensores 37,02 °C; diferencia máx. 3,02 °C; mayor desvío 1,71 °C; σ espacial 0,95 °C.
- Calculado por mí desde 14:14 (post calentamiento):
  - S7 centro: mín 36,59 · máx 38,15 · media 37,48 · σ 0,43 °C.
  - Picos de S7 (suavizado): 14:23:41, 14:31:32, 14:41:49, 14:51:49 → **período ≈ 10 min, ±0,8 °C**.
  - Medias por sensor: S1 sup-puerta 36,67 · S2 sup-fondo 34,84 (más frío) · S3 medio-puerta 36,88 ·
    S4 medio-fondo 38,85 (más caliente) · S5 inf-puerta 36,19 · S6 inf-fondo 36,00 · S7 37,48.
  - Pico a pico por sensor ≈ 4–5 °C (tablero).
- Interpretación [E]: oscilación lenta = fuente con mucho retardo/calor almacenado + control on/off.
  Mejorar el contacto ayuda pero no elimina la oscilación: el control también hay que cambiarlo.

## 3. Componentes

- **Resistencia [U]: plana, 6,5 × 18 cm, 200 W 220 V.** Publicación ML (MLA913201449) **no se pudo leer (403)**.
  **[S] Tipo mica con envolvente de chapa** (lo más común) — **confirmar con foto**. Si fuera manta de
  silicona: se pega (adhesivo silicona alta temp. de curado neutro), sin contraplaca.
  Densidad: 200 W / 117 cm² ≈ 1,7 W/cm² (bajo para mica apretada).
- **Budinera [U]: "budín inglés Nº 6", fondo plano, 30 × 12 × 6 cm.**
  [S] esas medidas son de la boca. [E] base ≈ 27 × 9–10 cm; fondo plano útil ≈ 25 × 7,5–8 cm.
  Material y espesor: **no informados** (pedir: aluminio u hojalata, espesor).

## 4. Diseño acordado: módulo calefactor fijo, budinera apoyada por peso

No se perfora la budinera (lleva agua); se saca para limpiarla (sarro/algas).

```
 budinera (agua)                    ← se apoya por peso, removible
 ─ pasta térmica SIN silicona, capa fina ─
 difusor Al 6061/6063, 70 × 240 × 6 mm, cara sup. lijada plana (220→400 sobre vidrio)
 ─ grafito flexible 0,3 mm, 65 × 180 ─
 resistencia mica 65 × 180, centrada (30 mm libres por punta, 2,5 mm por lado)
 contraplaca acero 1,5–2 mm, 70 × 240, plegada en U (pestañas 10 mm hacia abajo)
 lana cerámica 15–25 mm + chapa de cierre; separadores de baja conducción al soporte
```

- Tornillos: 4 × M5 inox **solo en las puntas** (no entra nada al costado), 2 por punta, a 15 mm del
  borde de la resistencia, separados 40 mm, roscados en el difusor, arandela Belleville inox. Apriete en cruz.
- Agujeros ovalados en una punta de la contraplaca (Al dilata ~2× el acero: ~0,2 mm en 240 mm con ΔT 100 K).
- Klixon/fusible térmico 120–150 °C sobre el difusor, punta de terminales, en serie, independiente del firmware.
- Tierra a difusor y budinera. 4 topes en el soporte para centrar la budinera.
- Si el contacto por peso no alcanza: 2 resortes del borde enrollado de la budinera al soporte.
- **Verificación antes de cortar:** huella real de la base apoyada en una mesa ≥ 75 × 250 mm.
  Si es menor, difusor = huella − 5 mm por lado (la resistencia entra en cualquier base > 70 mm).

**Descartado:** aplastar/doblar/perforar la resistencia; soldar con estaño; grasas siliconadas o
siliconas acéticas cerca de lo caliente (volátiles con embriones); galvanizado contra superficies calientes;
atornillar la resistencia directo a la budinera (chapa fina → contacto solo en bordes).

## 5. Estimaciones [E] (cuentas a mano, no medidas)

- Difusor ≈ 270 g ≈ 245 J/K vs 1 L agua ≈ 4.200 J/K → +6 % de inercia.
- Al 100 % con agua a 40–50 °C: mica ≈ 60–80 °C (salto dominante ≈ 15 K fondo→agua).
- Sin agua la budinera no disipa 200 W: el klixon corta (deseado). Si alguna etapa (p. ej. eclosión)
  opera sin agua, el firmware debe limitar la potencia o el klixon cortará en uso normal.
- Acople: la misma fuente calienta aire y agua → temperatura y humedad acopladas. Si cuesta controlar
  humedad: placa para aire + resistencia chica aparte para el agua.

## 6. Próximos pasos

1. Medir huella de la base; confirmar tipo de resistencia (foto) y material/espesor de la budinera.
2. (Ofrecido, no hecho) modelar módulo en FreeCAD junto a `chapa_bandeja.FCStd` y sacar DXF.
3. Fabricar y armar.
4. Repetir ensayo de 7 puntos + termocuplas K en mica y difusor; escalón 100 % 20 min y corte.
   Comparar contra 07/11 (S7 ±0,8 °C, ~10 min).
5. Después del montaje nuevo: PID con ventana corta (2–10 s) sobre el TRIAC.

## 7. Referencias consultadas

- Omega, heater app note (canal ≤ diámetro, apriete): https://br.omega.com/omegaFiles/heaters/pdf/HEATER_APP_NOTE_REF.pdf
- Chromalox, instalación (apriete parejo): https://manualshive.com/manual/chromalox/poo400-7/2605503
- Chromalox, perfil plano de fábrica: https://www.chromalox.com/en/products-and-technologies/component-technologies/round-and-pressed-tubular-heaters/pressed-tubular-heaters/flat-cross-section-heaters
- Tempco, tracks de aluminio: https://www.tempco.com/Tempco/Resources/Individual-Catalog-Pages/1-80.pdf
- Ficha resistencias planas de mica: https://www.hellopro.fr//documentation/pdf_prod/6/8/8/127319_787402a2ec84895a1060ab4eeaccc7e0.pdf
- No se encontró tabla confiable de medidas para budinera inglesa Nº 6.

## 8. Dibujo en FreeCAD (2026-11-11)

- Generador: `/home/pablo/repos/2Incubadora/Rediseno/fuente_calor.py` (parámetros arriba; `add_to_document()` y `build_standalone()`).
- El módulo está agregado como `fuente_calor` (29 piezas) en `LibreIncu_Rediseno_Despiece.FCStd`, centro en x=235, y=105 desde el fondo, sobre el piso **[E]** (ver §9; antes estaba en y=250).
  Estado anterior: `LibreIncu_Rediseno_Despiece.20261022-174021.FCBak`. `LibreIncu_Rediseno_Despiece.py` ya lo incluye al regenerar (no se volvió a correr).
- Salidas en `/home/pablo/repos/2Incubadora/Rediseno/fuente_calor/`: `fuente_calor_modulo.FCStd`, `fuente_calor_modulo.step`, `difusor.dxf`, `contraplaca_desarrollo.dxf`.
- Cambios que salieron al dibujar (respecto del §4):
  - Tornillos M5 separados **48 mm** (no 40), para que el klixon entre en medio. M5x12: no asoma arriba del difusor.
  - **4 bujes limitadores** Ø10 x 4,1 mm en los tornillos (alto = resistencia + grafito − 0,2). Sin ellos, las puntas de la contraplaca se doblan sobre el borde de la resistencia. El alto depende del espesor real de la resistencia (4 mm **[S]**).
  - Klixon KSD301 atornillado (2 x M3 ciegos) a la cara inferior del difusor, punta de terminales; ventana Ø18 en la contraplaca.
  - Apoyo rígido: 2 tacos de silicato de calcio o fibrocemento de 20 mm bajo las pestañas; chapa de cierre 300 x 120 con borde de 15 y 4 patas de 10 mm. La fijación del apilado a la chapa queda sin definir.
  - Desarrollo de la contraplaca: 240 x 84,6 mm (radio interior 1,5 y K=0,4 **[S]**; ajustar a la plegadora).
- Medido en el modelo: alto total 111,3 mm; distancia mínima al deflector 43,7 mm (en la posición del §9); sin interferencias entre piezas.
- El modelo de la cámara mide 470 x 500 x 970 mm; el tablero del ensayo dice 100 x 50 x 50 cm.
- Bridge del MCP: `/home/pablo/Escritorio/FreeCAD_1.1.3-Linux-x86_64-py311.AppImage /home/pablo/repos/MCP-FreeCad/freecad/RobustMCPBridge/freecad_mcp_bridge/startup_bridge.py` (XML-RPC 9875, token en `~/.config/freecad-mcp/bridge-token`).

## 9. Planos y fotos revisados (2026-11-11)

- Planos del INTI (OT 216-7256, 17/6/2025, relevamiento de la unidad original): `/home/pablo/repos/Proyecto-Incubadora/HardWare/Mecanica/ALT-INC001-*.pdf`.
  - `ALT-INC001-12-00` "Conjunto humidificador": bandeja de aluminio comercial 340 x 130 x 62 mm; placa resistencia 200 W 220 V **debajo de la bandeja, sostenida por 2 soportes en U** (`12-01`: aluminio 2 mm, 25 mm de ancho, 120 int., 42 de alto, agujeros Ø3) atornillados a los costados de la bandeja con autoperforantes 4,2 x 13, a 50 y 110 mm de una punta. Encima van la chapa de impacto del agua (`12-02`, aluminio 2 mm, desarrollo 435 x 275) y el pico de niebla Ø6 TW4010 con su soporte (`12-03`). 9 autoperforantes en total.
  - `ALT-INC001-00` (conjunto general, corte A-A): el conjunto humidificador va **al fondo**, con el largo a lo ancho de la cámara, al lado de la "bandeja piso" (`11-00`). **[E]** a escala: centro a ~105 mm del fondo, base a ~45 mm del piso.
- Manual LibreIncu 150: `/home/pablo/repos/LibreIncu-150-manual/docs/index.md` y fotos en `docs/img/manual/` (`incubadora-interior.png`, `deflector-instalado.png`). Cámara 470 x 500 x 970 mm; deflector a 300 mm de la base y 70 mm del fondo. La figura 18 da otra chapa de impacto (50 x 25, pliegues de 23 a 9,5; sin unidad, parecen cm). El manual no describe el montaje de la resistencia.
- Consecuencias:
  - El montaje actual aprieta la resistencia solo con dos flejes de 25 mm: coincide con el mal contacto.
  - La bandeja del plano (340 x 130 x 62) no es la budinera Nº 6 (300 x 120 x 60) **[U]**; vale el dato de Pablo.
  - La budinera lleva atornillados la chapa de impacto y el soporte del pico: para sacarla hay que soltar la manguera (conector rápido). No están dibujados en el módulo: en la foto no se distingue su orientación.
  - El módulo mide 51,3 mm bajo la budinera, contra ~45 mm **[E]** de la bandeja original: revisar el apoyo actual (travesaño de la foto).

## 10. Correcciones de Pablo y rediseño del montaje (2026-11-11) — reemplaza lo que contradiga en §3, §4, §8 y §9

Datos **[U]**:
- Las medidas del conjunto humidificador son las de los planos del INTI: bandeja 340 x 130 x 62 mm (no 300 x 120 x 60), chapa de impacto `ALT-INC001-12-02`.
- El aspersor va en una mensulita sobre la carcasa, no sobre la bandeja.
- Los cables de la resistencia salen centrados en los dos lados cortos y van con enchufe a una toma en la carcasa.
- El módulo queda suspendido de 2 perfiles L plegados de 20 x 20 mm, que apoyan en los soportes de la bandeja nacedora a 55 mm del piso.
- Foto de referencia: https://pablomonte.github.io/LibreIncu-150/img/manual/deflector-instalado.png (igual a `docs/img/manual/deflector-instalado.png` del manual).

Diseño dibujado (`fuente_calor.py`, 28 piezas en `fuente_calor`):
- Perfiles L a lo ancho de la cámara, ala horizontal en z=55..57, ala vertical hacia arriba por fuera (guía lateral de la bandeja). Espesor 2 mm y largo 470 mm **[S]**. Luz entre alas: 85 mm.
- La bandeja apoya por peso sobre el difusor, que sube entre las alas y queda 1 mm por encima (z=58). La altura se regula con las tuercas de los tensores.
- Difusor 280 x 70 x 6 mm (antes 240): el klixon va atornillado debajo, en la punta, fuera de la contraplaca (x=128 desde el centro).
- Contraplaca 240 x 70, acero 1,5 mm, con un paso de cable de 12 x 16 mm en cada punta, entre la resistencia y los tornillos. Desarrollo 240 x 84,6 mm.
- Tornillos M5x12 separados 48 mm, bujes Ø10 x 4,1, igual que en §8.
- Cuna colgante: chapa 370 x 120 con borde de 15, 2 tacos rígidos, lana cerámica de 20 mm. Cuelga de 4 tensores M4 inox desde las alas de los L, en x=±175 (fuera del largo de la bandeja), y=±52,5.
- Sin patas ni topes.
- Apilado (z desde el piso): cuna 16,7 · lana 17,7 · pestañas 37,7 · alma 46,2 · resistencia 47,7 · difusor 52 · base de la bandeja 58 · borde 120.
- Chapa de impacto dibujada según `12-02`, respaldo en la punta derecha, alas de 175 mm hacia la izquierda; borde superior en z=298.

Verificado en el modelo:
- Sin interferencias entre piezas del módulo.
- Luz al piso bajo la cuna: 16,7 mm.
- La chapa de impacto roza el deflector (solape 213 mm3): llega a z=298 y ocupa y=7..223, con el deflector a 300 mm de la base. Depende de la distancia al fondo (centro en y=115 **[E]**) y del espesor de los L.

Pendiente: base real de la bandeja (325 x 115 **[E]**), espesor de la resistencia, espesor y largo de los L, distancia al fondo, posición de la toma y de la mensulita del aspersor.

## 11. Regeneración completa y deflector (2026-11-11, 02:09) — corrige el dato del deflector del §10

- Se corrió `LibreIncu_Rediseno_Despiece.py` completo: regeneró `LibreIncu_Rediseno_Despiece.FCStd` y `LibreIncu_Rediseno_Layout_Preciso.step`. Estado anterior: `LibreIncu_Rediseno_Despiece.antes-de-regenerar-20261111.FCStd`.
- El deflector lo arma `make_deflector()` en el generador: forma de bandeja, paño de 115 mm abajo a 20° (borde del fondo a 300 mm de la base y 70 mm del fondo), paños de 60 y 50 mm suben desde ese borde, lengüetas hacia arriba. El subconjunto `deflector_inferior_bandejas_0p5mm` va con Placement identidad.
  - El archivo viejo tenía ese subconjunto con un Placement a mano (base 0, 180, 600; giro ~160° sobre X) que corregía la geometría de la plantilla. **No aplicarlo sobre `make_deflector()`**: lo deja mal.
  - Las verificaciones contra el deflector de los §8 a §10 usaron la geometría de plantilla sin ese Placement: no valen.
- Con el deflector nuevo: la chapa de impacto (borde superior z=298, y=7..223) se mete 104 mm3 en el paño de 115 mm (z=260..300, y=70..178). El resto del módulo no lo toca.
- Posiciones puestas a mano en el archivo viejo que el generador no conoce y se volvieron a aplicar después de regenerar:
  - `dos_finales_de_carrera_pieza_001`: base (450.779, 10.55, 640.042); `_pieza_002`: base (448.841, 9.126, 886.624). El generador los deja en (438, 182, 145) y (438, 182, 815).
  - `plenum_superior_ventilador_pieza_002` (ventilador): base (235, 224.8584, 848.4938), giro Q (0.353668, 0, 0, 0.935371). El generador lo deja en (235, 250, 820).
- El archivo viejo tenía además un `Body` con un `Sketch` vacío fuera del despiece; no se regeneró.
- Sin confirmar: de qué lado de la bandeja va la chapa de impacto (está en +X).

## 12. Carro plegado del husillo (2026-11-11)

- Referencia **[U]**: foto de la unidad real (carro con corredera horizontal, tuerca de bronce arriba, perno del brazo de la bandeja en la ranura).
- `make_carriage()` en `LibreIncu_Rediseno_Despiece.py` reemplaza las 5 piezas de plantilla de `carro_plegado_corredera_perno`: toma la chapa plana de `carro_portatuercas_corredera.FCStd` (3,2 mm), pliega las dos orejas 90° hacia el husillo y agrega una tuerca T8 y el perno Ø7,8.
- Montado sobre la bandeja 3 (eje z=715), bandeja horizontal: alma en x=437,8..441, ranura horizontal hasta y=115,5, orejas en z=680,8..684 y 746..749,2, tuerca sobre la oreja superior.
- **[S]**: líneas de plegado a ±31 mm del eje de la ranura; perno a 180 mm del eje de la bandeja (y=80); una sola tuerca, arriba.
- Verificado en el modelo:
  - Las orejas entran 1,7 mm en el lateral (x hasta 471,7 con la pared en 470): el husillo está a 15 mm del lateral y la punta de la oreja queda a 16,7 mm del eje.
  - Con el perno a 180 mm, la oreja inferior toca el KP08 inferior (z=612) al inclinar más de ~22° hacia abajo.
- Aplicado al `.FCStd` abierto sin regenerar todo; `LibreIncu_Rediseno_Layout_Preciso.step` reexportado.


- Corrección **[U]**: la tuerca es antijuego en dos mitades; la segunda va en la oreja inferior. Dibujada con la brida hacia abajo **[S]**, sin resorte. Con ella, el contacto con el KP08 inferior pasa a ~21° de inclinación.

## 13. Ajustes de Pablo en el generador y visor de animación (2026-11-11, 03:05)

- Ajustes del dibujo de Pablo llevados al generador: deflector (`DEFLECTOR_INCLINATION = 1.0`, `DEFLECTOR_BACK_GAP = 78.52`, `DEFLECTOR_REAR_Z = 333.35`), `HAND_PLACEMENTS` (finales de carrera y ventilador), `CHAMBER_OMIT_LEFT_WALL`; en `fuente_calor.py`: `L_SUPPORT_Z = 25.0`, `WITH_CRADLE = False` (sin cuna, lana, tensores ni tacos), `SPLASH_EDGE_Z = 61.0`.
- Regenerado en una instancia aparte de FreeCAD (sin ventana, bridge en 9885): `LibreIncu_Rediseno_Despiece.FCStd`, `LibreIncu_Rediseno_Layout_Preciso.step`, `fuente_calor/`. Comparado contra `LibreIncu_Rediseno_Despiece_conHumidificador.FCStd` (guardado por Pablo 02:52): 231 piezas en ambos; solo difieren redondeos de 0,1 mm, numeración de paredes y agujeros de tensores.
- Visor: `animacion/rotacion_bandejas.html` (3,2 MB, three.js r128 embebido). Lo generan `animacion_exportar.py` + `animacion_plantilla.html`. Parámetros de URL: `?angulo=-30&vista=carro`.
- Recorrido calculado: de −30° (tope del plano del INTI; carro +90 mm) a +20,9° (la tuerca inferior llega al KP08 de abajo; carro −64 mm). Perno del carro a 180 mm del eje **[S]**.
- **Sin verificar**: el visor no se abrió todavía en un navegador.
- Con el apilado 30 mm más abajo la contraplaca queda a 7,7 mm del piso; la chapa de impacto queda 32 mm sobre el fondo de la bandeja.

## 14. Diseño v3 (2026-11-11) — reemplaza §3–§13 donde se contradigan

Datos **[U]** de Pablo:
- Sin difusor, grafito, bujes, tornillos M5 ni klixon. De lo propuesto queda solo la contraplaca.
- La budinera se remacha a 2 perfiles L a lo ancho; su labio apoya en ellos. Los L apoyan en 2 soportes laterales de la bandeja nacedora (ítem 2 de `ALT-INC001-02-00`, plano `02-02`, partido en dos), con el ala horizontal a **55 mm del piso**.
- Contraplaca en U con pestañas hacia arriba remachadas a los costados de la budinera (aceptada "por ahora").
- Fusible térmico (despiece: protector NC 175 °C) contra la budinera.
- Deflector: paño de 115 mm a 20° hacia abajo, pliegues de 50° y 20°, paño de 50 mm vertical a **60 mm del fondo**, punto más bajo a **300 mm del piso**.

Generadores actualizados (respaldos `*.antes-v3.py.bak`):
- `LibreIncu_Rediseno_Despiece.py`: `DEFLECTOR_LOWEST_Z`, `DEFLECTOR_UPRIGHT_GAP`, `DEFLECTOR_BENDS`; `deflector_datum()` calcula el borde del fondo (REAR_Z 339,80, BACK_GAP 81,02).
- `fuente_calor.py`: reescrito. Apilado desde el piso: contraplaca 8,5 · resistencia 10 · base budinera 14 · ala de los L 55–75 · labio 76. Contraplaca a 5,5 mm del piso. Pestañas plegadas a 83°, desarrollo 240 × 156,7 mm.
- `libreincu_redesign.py` / `Deflector_Aire.dxf.py`: solo pliegues 50/20 para el texto del desarrollo; su geometría 3D del deflector es obsoleta.
- Regenerar con el generador da las mismas 223 piezas que `LibreIncu_Rediseno_Despiece_v3.FCStd` (comparado pieza por pieza; solo cambia la numeración de una pared de la cámara de referencia).

Salidas: `fuente_calor/` regenerada; las anteriores (incluido `difusor.dxf`) en `fuente_calor/antes-v3/`.
Pendiente: sujeción del fusible sin perforar bajo el nivel del agua; huella real de la base; espesor de la resistencia y del perfil L.
Conocido, no corregido: las lengüetas del deflector (500 mm) se meten en el lateral de la cámara de referencia (paredes dibujadas dentro de los 470 mm).

### 14.1 Fusible térmico remachado (2026-11-11)

- **[U]** Va en la punta +X (lado de la chapa de impacto), remachado a la budinera: el nivel de agua no sube, la budinera recibe aspersión y solo junta goteo. La referencia de agua del modelo bajó de 35 a 5 mm.
- Dibujado como KSD301A con orejas fijas, modelo A313 del catálogo American Zettler: cápsula Ø16, orejas de 30,3 con agujeros ovalados 5 × 3,4 a 23 mm, 20,3 mm hasta la punta de los faston 6,3. Cuerpo Ø15 y ancho de oreja 10 son **[S]**. Verificar contra el fusible comprado.
- Eje a z=35 (21 mm sobre la base), cara sensora apoyada en la pared inclinada. 2 remaches pop Al 3,2 × 8; agujeros Ø3,2 en la budinera; 24 mm de luz a la chapa de impacto.
- `v3_correcciones.py` borrado: el generador reproduce `LibreIncu_Rediseno_Despiece_v3.FCStd` (225 piezas). Estado previo del v3: `LibreIncu_Rediseno_Despiece_v3.antes-fusible.FCStd.bak`.

### 14.2 Limpieza de los generadores (2026-11-11)

- `LibreIncu_Rediseno_Despiece.py`: el deflector se ubica directo con `DEFLECTOR_LOWEST_Z` y `DEFLECTOR_UPRIGHT_GAP` (ya no existen `DEFLECTOR_REAR_Z`, `DEFLECTOR_BACK_GAP` ni `deflector_datum()`); las descripciones salen de las constantes; sin el respaldo a `*.FCBak` como plantilla (solo `vendor/despiece_base.FCStd`).
- `fuente_calor.py`: `MODULE_X` y los laterales salen de `CHAMBER_WIDTH`/`CHAMBER_WALL`; el generador principal corta si su ancho de cámara no coincide.
- Verificado: los generadores de antes y de después producen los mismos 468 objetos, con igual geometría, etiquetas y propiedades.

### 14.3 Git y generador único (2026-11-11)

- La carpeta `Rediseno/` tiene git desde el commit `5686e5c` (estado inicial, con respaldos incluidos). No se versionan `Incubadora-Final.*`, `LibreIncu.stl`, `LibreIncu.FCStd`, `*.FCBak`, `__cadgen__/`.
- `Deflector_Aire.dxf` lo escribe `export_deflector_dxf()` de `LibreIncu_Rediseno_Despiece.py` (también al correr `build()`).
- Borrados (recuperables del primer commit): `libreincu_redesign.py` y sus envoltorios, `Deflector_Aire*.step`, los respaldos `*.antes-v3*`, `fuente_calor/antes-v3/` y `_conHumidificador_deflector50-20.FCStd`. Las referencias a esos archivos en §14–§14.1 son históricas.
- Quedan del generador anterior, sin fuente: `LibreIncu_Rediseno.step` y `LibreIncu_Rediseno_Layout.step` (diseño previo a v3).

### 14.4 Paredes de referencia (2026-11-11)

- `make_chamber()` dibuja fondo, puerta, laterales y piso de 3 mm **por fuera** de 0..470 × 0..500 × 0..970; la plantilla los tenía hacia adentro. `fuente_calor.py` apoya soportes y perfiles L en X = 0 y 470.
- Desaparece el solape de las lengüetas del deflector. La contraplaca queda a 8,5 mm del piso.
- Único choque restante: las orejas del carro entran 1,7 mm en el lateral derecho (husillo a 15 mm del lateral, punta de la oreja a 16,7 mm del eje). Falta medir la unidad real.
- Pin del TRIAC: GPIO14 según `Proyecto-Incubadora/src/embedded/libs/credentials.lua` (resuelve la discrepancia del §1).

### 14.5 Carro nuevo (2026-11-11)

- **[U]** Alma en el plano del husillo (ranura alineada) y orejas hacia el fondo para que los dedos pisen los finales de carrera.
- `make_carriage()` ya no usa `carro_portatuercas_corredera.FCStd`. Desarrollo en `carro_desarrollo.dxf` (`export_carriage_dxf()`): alma u 90–118 × ±46, brazo de la ranura u 70–90 × ±12, ranura de 8 con el perno entre u 78 y 110, orejas de 22 mm con eje en v = ±35, torsión de 90° entre u 90 y 52 (38 mm), anillo de la T8 en u = 40 (agujero Ø10,5 + 4 × Ø2 en cuadro de 12,8), dedos de 7 mm hasta u = 15. Cotas de la chapa **[S]** salvo las del anillo, que vienen de la chapa anterior.
- Verificado: carro en un solo sólido, volumen igual al del desarrollo; 3,9 mm de luz al lateral; sin choques salvo el perno anclado en la cuna de la bandeja 3 (como antes).
- Recorrido: −30° (tope del plano) a +18° (tuerca inferior contra el KP08 de abajo; antes +20,9°). El carro sube 90 mm y baja 56 mm.
- Finales de carrera (foto de Pablo): V-156-1C25 de plano contra el lateral derecho, detrás del husillo (y 0,5–16,4). Cuerpo de la serie V-15 (10,3 × 15,9 × 27,8); palanca, rodillo Ø4,8, 7 mm de rodillo libre y 2 mm de carrera hasta conmutar son **[S]**. `make_limit_switches()` reemplaza las posiciones a mano.
  - Dedos de 7 mm corridos 7,5 mm hacia el lateral (sobre el rodillo) y alargados hasta y = 4.
  - Abajo: cuerpo 1 mm sobre la base del KP08 inferior; conmuta con el carro 33 mm abajo (bandeja a +10,6°, el tope mecánico es +18°).
  - Arriba: conmuta en el tope de −30° del plano del INTI (carro 90 mm arriba).
  - Verificado: en cada punto de conmutación el dedo pisa el rodillo 2 mm.
- La animación (`animacion_exportar.py`) toma la ranura de `CARRIAGE_SLOT`; no se volvió a exportar.
