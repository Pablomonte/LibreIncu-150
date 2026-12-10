# Roadmap LibreIncu v3

Manual de fabricación, plantillas de armado, capacitación y par piloto.
Cierre: antes de fin de 2026. Ejecuta: Pablo. Participan: socios de El Armadero (capacitación y armado piloto).

Última actualización: 13/11/2026.

## 1. Hitos

| Hito | Actividad a facturar | Entregable | Fecha | Estado |
|---|---|---|---|---|
| H0 | — | Diseño v3 congelado (FCStd de referencia) | vie 20/11 | pendiente |
| H1 | 1. Finalización del manual de fabricación v3 | Manual de fabricación v3 (sitio + PDF) | vie 4/12 | pendiente |
| H2 | 2. Diseño y fabricación de las plantillas de armado | Plantillas de armado en El Armadero | vie 4/12 | pendiente |
| H3 | 3. Capacitación de los socios | Capacitación realizada, con registro de asistencia | jue 10 – vie 11/12 | pendiente |
| H4 | 4. Acompañamiento del par piloto y ajuste final | Versión final del manual, ajustada según el armado piloto | mié 23/12 | pendiente |

Colchón: 28–30/12.
Feriados a confirmar: lun 23/11, lun 7/12, mar 8/12, vie 25/12.

## 2. Calendario

```mermaid
gantt
    title LibreIncu v3
    dateFormat YYYY-MM-DD
    axisFormat %d/%m
    excludes weekends

    section Arranque
    Fechas con El Armadero y compras       :a0, 2026-11-11, 2026-11-14
    Llegada de materiales (límite)         :milestone, 2026-12-11, 0d

    section 1 Manual v3
    1.1 Cerrar diseño                      :a11, 2026-11-11, 2026-11-21
    Diseño congelado                       :milestone, h0, 2026-11-20, 0d
    1.2 Estructura del manual              :a12, 2026-11-16, 2026-11-21
    1.3 Lista de materiales                :a13, 2026-11-16, 2026-11-26
    1.4 Etapas y tiempos estimados         :a14, 2026-11-23, 2026-11-28
    1.5 Checklist de conformidad           :a15, 2026-11-23, 2026-12-03
    1.6 Figuras, STEP y PDF                :a16, 2026-11-30, 2026-12-04
    H1 Manual v3 publicado                 :milestone, h1, 2026-12-04, 0d

    section 2 Plantillas
    2.1 Definir plantillas                 :a21, 2026-11-16, 2026-11-21
    2.2 Diseño y DXF                       :a22, 2026-11-23, 2026-11-28
    2.3 Fabricación                        :a23, 2026-11-27, 2026-12-03
    2.4 Prueba y entrega                   :a24, 2026-12-03, 2026-12-05
    H2 Plantillas en El Armadero           :milestone, h2, 2026-12-04, 0d

    section 3 Capacitación
    3.1 Programa y materiales              :a31, 2026-12-01, 2026-12-05
    3.2 Jornadas                           :a32, 2026-12-10, 2026-12-12
    H3 Capacitación realizada              :milestone, h3, 2026-12-11, 0d

    section 4 Par piloto
    4.1 Armado acompañado                  :a41, 2026-12-14, 2026-12-19
    4.2 Checklist y ensayo térmico         :a42, 2026-12-17, 2026-12-19
    4.3 Ajuste de manual y plantillas      :a43, 2026-12-21, 2026-12-23
    H4 Manual final                        :milestone, h4, 2026-12-23, 0d
```

## 3. Punto de partida (11/11/2026)

- **Manual publicado:** `/home/pablo/repos/LibreIncu-150-manual/docs/index.md`. Dice "v1", solo cubre montaje. Las páginas `antes-de-fabricar.md`, `compra-y-corte.md`, `inventario.md`, `montaje-mecanico.md`, `instalacion-electrica.md`, `puesta-en-marcha.md` y `anexos.md` existen pero están vacías.
- **CAD de referencia:** `LibreIncu_Rediseno_Despiece_conHumidificador.FCStd`. Tiene la misma geometría que `LibreIncu_Rediseno_Despiece.FCStd` regenerado. (12/11: la fuente de v3 pasa a ser `LibreIncu_Rediseno_Despiece.FCStd`.)
  - Deflector (definido por Pablo, 11/11): pliegues de 50° y 20°. La parte superior va paralela al fondo de la carcasa y la inferior inclinada 20° hacia abajo. Su punto más bajo queda a 300 mm del piso, justo por encima de la chapa de impacto del agua (borde superior a 298 mm).
  - Corregido el 11/11 en `LibreIncu_Rediseno_Despiece_v3.FCStd` (generado por `LibreIncu_Rediseno_Despiece.py` + `fuente_calor.py`): z=300–446 mm, paño vertical a 60 mm del fondo, 4 mm sobre la chapa de impacto; la bandeja inferior pasa a 9,4 mm como mínimo en todo el recorrido. El original `_conHumidificador.FCStd` no se tocó. La inclinación de 20° del manual se mantiene; los pliegues todavía figuran como 60° y 30°.
- **Lista de materiales:** `LibreIncu nuevo - Despiece V1.csv`. Total con precio: 646.497 $ por incubadora. Le falta:
  - piezas del rediseño: contraplaca del calefactor, perfiles L, chapa del deflector, chapa de impacto;
  - fusible térmico: sin cantidad ni precio (va 1 KSD301 NC 175 °C con orejas, + 2 remaches pop 3,2 × 8);
  - sección Carcasa: sin cantidades ni precios;
  - carro corredera, aluminio 3 mm, tornillería, mangueras, cables: sin datos;
  - cantidades a revisar contra el CAD: soporte KFL08 figura 3 (el CAD tiene 6), KP08 figura 1 (van 2), finales de carrera no figuran;
  - columnas de material/medida de corte y etapa de fabricación.
- **Plantillas:** solo `Stencil Fabricacion.FCStd`, con un boceto.
- **Tiempos por etapa y checklist de conformidad:** no existen.
- **Diseño sin cerrar** (`FUENTE_CALOR_HANDOFF.md` §10–§13):
  - módulo calefactor sin fabricar ni ensayar. De lo propuesto en el handoff queda solo la contraplaca; se descartan difusor, grafito, bujes y bulones. Montaje (Pablo, 11/11): la budinera se remacha a 2 perfiles L a lo ancho; su labio apoya en ellos y los L apoyan en los 2 soportes laterales de la bandeja nacedora (ALT-INC001-02-02 partido en dos). Dibujado en `_v3.FCStd`;
  - medidas pendientes: base real de la bandeja, espesor de la resistencia, espesor y largo de los perfiles L;
  - las orejas del carro entran 1,7 mm en el lateral;
  - pin del TRIAC: GPIO25 en un documento, GPIO14 en otro.

## 4. Arranque (11–14/11)

- [ ] Acordar con El Armadero las fechas de capacitación (10–11/12) y de armado piloto (14–18/12), y cuántos socios participan.
- [ ] Lanzar la compra de materiales para 2 incubadoras y para las plantillas. Deben llegar antes del 11/12.
- [ ] Listar las decisiones de diseño abiertas, con fecha límite cada una.

## 5. Actividad 1: Manual de fabricación v3 (11/11 – 4/12)

Entregable: manual v3 con lista de materiales, tiempos por etapa y checklist de conformidad.

### 1.1 Cerrar diseño (11–20/11)

- [ ] Medir la base real de la bandeja, el espesor de la resistencia y los perfiles L.
- [x] Carro: chapa original con los cuellos de las orejas torcidos 90°; en planta las orejas quedan en el plano de la ranura, sobre el husillo.
- [x] Finales de carrera por posición del rodillo (40 mm del fondo; 350 y 110 mm del techo): conmutan a +31,6° y −24,3° con el perno del carro en la planchuela (antes +19,6° y −37,8°).
- [ ] Confirmar el modelo de palanca del V-156-1C25 (rodillo, carrera) contra la pieza comprada.
- [x] Giro: lo limitan los finales de carrera, a −24,3° y +31,6° (13/11, perno del carro 40 mm sobre el eje).
- [x] Cunas: muñones de barra Ø8 soldados en el centro de cada brazo, casi en el borde inferior del ala, que terminan dentro de los KFL08 (salen 25 y 35 mm); los pernos de la varilla son la misma barra y salen 30 mm. El eje no atraviesa la bandeja.
- [x] Perno del carro soldado a una planchuela de 10 mm en el brazo de la cuna superior, 40 mm sobre el eje.
- [x] KFL08 de catálogo: brida de dos orejas, agujeros a 37 mm (el CAD tenía 34,8).
- [x] Reed en el CAD, en las posiciones medidas: A a 210 mm del fondo y 210 mm del techo, inclinado −30°; B a 210 y 305 mm, en línea con el eje. Sobre tacos de 10 mm; imán en la cuna superior, a 55 mm del eje hacia el fondo.
- [ ] Confirmar la altura de los agujeros de la cuna (4,5 mm del borde inferior del ala) y el espesor de la planchuela del perno (3,2 mm).
- [ ] La bandeja inferior toca el deflector entre 10° y 12°: su larguero del fondo pisa los 3,5 mm de arriba del paño vertical. Ya pasaba antes del cambio de las cunas. Definir la corrección.
- [ ] Verificar que cada reed conmute antes que su final de carrera: en el ángulo de conmutación el imán queda a unos 25 mm del reed A y 22 mm del B.
- [x] Pin del TRIAC: GPIO14 (`src/embedded/libs/credentials.lua`). El GPIO25 venía de la tabla §8.3 del `Manual_Montaje.md` viejo, que tiene otros pines desactualizados.
- [x] Ajustar el deflector en el CAD: pliegues de 50° y 20°, parte superior paralela al fondo, parte inferior inclinada 20° hacia abajo, punto más bajo a 300 mm del piso.
- [x] Distancia del deflector al fondo: 60 mm (paño vertical).
- [x] Sacar del módulo calefactor el difusor, el grafito, los bujes, los bulones y el klixon; dibujar budinera remachada a los L y soportes de la nacedora.
- [x] Contraplaca: pestañas de 20 mm hacia arriba remachadas a los costados de la budinera (aceptado por ahora).
- [x] Soportes laterales de la nacedora a 55 mm del piso: la contraplaca queda a 5,5 mm del piso.
- [x] Fusible térmico contra la punta de la budinera, a ~20 mm de la base.
- [x] Fusible térmico remachado en la punta +X de la budinera (solo junta goteo).
- [ ] Verificar las medidas del fusible comprado contra el dibujo (KSD301A A313 de catálogo).
- [x] Pasar los cambios a los generadores (`LibreIncu_Rediseno_Despiece.py`, `fuente_calor.py`): regenerar reproduce `_v3.FCStd`.
- [x] Fuente de v3: `LibreIncu_Rediseno_Despiece.FCStd` (salida del generador, versionada en git desde el 11/11). `_v3.FCStd` y `_conHumidificador.FCStd` quedan desactualizados (paredes de referencia adentro).

Terminado cuando: el FCStd no tiene interferencias y cada pendiente del handoff está resuelto o anotado como fuera de v3.

### 1.2 Estructura del manual (16–20/11)

- [x] Repartir `index.md` en las páginas por etapa que ya existen (rama `manual-v3` del repo del manual, sin publicar).
- [x] Renombrar a v3 en `mkdocs.yml`, títulos y PDF.
- [x] Rehacer la sección del deflector con la geometría nueva: desarrollo, pliegues de 50° y 20° (hoy dice 60° y 30° en la tabla de dimensiones y en el paso 4) y altura de 300 mm.
- [x] Agregar las secciones que faltan: resistencia con contraplaca, carro plegado, chapa de impacto. Los datos sin confirmar quedan en recuadros "Pendiente".

Terminado cuando: la navegación de `mkdocs.yml` sigue el orden de fabricación.

### 1.3 Lista de materiales (16–25/11)

Planilla: `LibreIncu_Despiece_v3.xlsx`, hoja "Despiece v3", generada por `despiece_v3_xlsx.py` desde `LibreIncu nuevo.xlsx`. Total con precio (13/11): 866.105 $ por incubadora.

- [x] Agregar las piezas del rediseño al despiece.
- [x] Completar la sección Carcasa (planos del INTI).
- [x] Corregir cantidades contra el CAD: 6 KFL08, 2 KP08, 2 finales de carrera V-156-1C25 (seguridad) + 2 reed (posición).
- [ ] Completar precios y enlaces faltantes: 39 filas sin precio y 9 sin cantidad (13/11). Los averigua Pablo. 23 precios son de tiendas web, no de ML.
- [x] Agregar columnas: material/medida de corte, etapa de fabricación.
- [x] Volcar a `inventario.md` con `inventario_md.py`.
- [x] Pasar al despiece los cambios del 13/11: eje como 6 muñones Ø8 en lugar de 3 barras de 490 mm, planchuela del perno del carro, tacos de los reed, autoperforantes de las fijaciones propuestas en las plantillas y pestaña de la chapa del ventilador.

Terminado cuando: cada pieza del CAD tiene fila y el total por incubadora no tiene filas en 0.

### 1.4 Etapas y tiempos estimados (23–27/11)

- [x] Definir las etapas: compra y corte, plegado, mueble, mecánica de rotación, fuente de calor, humidificación, tablero eléctrico, puesta en marcha.
- [x] Estimar tiempo, personas y herramientas por etapa (13/11, en `antes-de-fabricar.md`).
- [x] Dejar una columna "medido" vacía para el armado piloto.

Terminado cuando: hay una tabla etapa / tiempo estimado / personas / herramientas en el manual.

### 1.5 Checklist de conformidad (23/11 – 2/12)

- [ ] Controles por etapa: cotas críticas con tolerancia.
- [ ] Seguridad eléctrica: tierra, disyuntor, térmicas, fusible térmico.
- [ ] Rotación: recorrido completo, reed y finales de carrera.
- [ ] Ensayo térmico de 7 puntos con criterio de aceptación.
- [ ] Planilla imprimible con valor esperado, valor medido y firma.

Terminado cuando: la planilla se puede completar sin consultar otro documento.

### 1.6 Figuras, STEP y PDF (30/11 – 3/12)

- [x] Traer la carpeta `scripts/` del repo del manual (`git sparse-checkout add scripts`).
- [x] Regenerar capturas y STEP desde el FCStd congelado (`fuentes/LibreIncu_Rediseno_Despiece.FCStd`, SHA-256 `06c0d883…` desde el 13/11), por el bridge MCP: `herramientas/README.md`. Se agregan vistas y STEP del deflector, la fuente de calor y el carro, y desarrollos acotados del deflector, la contraplaca y el carro (DXF publicados en `docs/cad/`).
- [x] Actualizar `fuentes/cad-exportacion.json` con los SHA-256.
- [x] Generar el PDF con `docs/build_doc.py` (36 páginas, rama `manual-v3`, sin publicar).

Terminado cuando: el PDF está generado y los SHA-256 coinciden.

### 1.7 Publicar v3 (4/12)

- [ ] Publicar sitio y PDF.
- [ ] Marcar la versión.

## 6. Actividad 2: Plantillas de armado (16/11 – 4/12)

Entregable: plantillas de armado en El Armadero.

### 2.1 Definir las plantillas (16–20/11)

Candidatas:

- [x] Perforado de laterales: 6 soportes de bandeja a 120 mm entre ejes.
- [x] Perforado del husillo: 2 KP08 (el soporte del motor queda afuera: no tiene medidas en el CAD).
- [x] Posición de sensores reed y finales de carrera.
- [x] Posición del deflector.
- [x] Posición de los soportes de la nacedora, donde apoyan los perfiles L del módulo calefactor.
- [x] Perforado de las cunas: muñones, pernos de la varilla, planchuela del perno del carro e imán de los reed.
- [x] Paso del acople por el techo.
- [ ] Plegado del deflector y de la chapa de impacto.
- [ ] Corte y plegado de la contraplaca.
- [ ] Torsión de los cuellos de las orejas del carro (90°).

Terminado cuando: hay una lista con operación, material y método de fabricación de cada plantilla.

### 2.2 Diseño y DXF (23–27/11)

- [x] Dibujar cada plantilla con las cotas del CAD: `plantillas_perforacion.py` lee las constantes de `LibreIncu_Rediseno_Despiece.py` y escribe en `plantillas/` un PDF 1:1, el mismo dibujo en hojas A4 y un DXF por plantilla. Son plantillas de papel impresas (decisión del 13/11).
- [x] Incluir referencias de apoyo (canto, esquina) y rótulo.
- [x] Exportar un DXF por plantilla.

### 2.3 Fabricación (27/11 – 2/12)

- [ ] Cortar las plantillas.
- [ ] Rotular cada una con nombre, cara y versión.

### 2.4 Prueba y entrega (3–4/12)

- [ ] Probar cada plantilla sobre un mueble y medir las posiciones resultantes.
- [ ] Agregar al manual un anexo con foto y uso de cada plantilla.
- [ ] Entregar en El Armadero, con foto o acta.

Terminado cuando: las posiciones marcadas con plantilla están dentro de tolerancia.

## 7. Actividad 3: Capacitación de los socios (1–11/12)

Entregable: capacitación realizada, con registro de asistencia.

### 3.1 Preparación (1–4/12)

- [ ] Armar el programa de las jornadas.
- [ ] Imprimir manual, lista de materiales y checklist.
- [ ] Preparar la planilla de asistencia.
- [ ] Enviar el programa a El Armadero.

### 3.2 Jornadas (10–11/12)

- [ ] Recorrido del manual y de la lista de materiales.
- [ ] Práctica con las plantillas.
- [ ] Tablero eléctrico y seguridad.
- [ ] Uso del checklist de conformidad.
- [ ] Planilla de asistencia firmada y fotos.

### 3.3 Cierre (11/12)

- [ ] Registrar dudas y errores del manual detectados, como entrada de la actividad 4.

## 8. Actividad 4: Par piloto y ajuste final (14–23/12)

Entregable: versión final del manual, ajustada según el armado piloto.

### 4.1 Armado acompañado (14–18/12)

- [ ] Acompañar el armado de las 2 unidades.
- [ ] Cronometrar cada etapa.
- [ ] Registrar cada desvío: paso del manual, problema, foto, corrección.

### 4.2 Conformidad (17–18/12)

- [ ] Aplicar el checklist a las 2 unidades.
- [ ] Ensayo térmico de 7 puntos en ambas.

### 4.3 Ajuste (21–22/12)

- [ ] Corregir el manual según el registro de desvíos.
- [ ] Reemplazar tiempos estimados por tiempos medidos.
- [ ] Corregir lista de materiales y plantillas si hizo falta.

Terminado cuando: cada desvío está cerrado o justificado.

### 4.4 Versión final (23/12)

- [ ] Publicar el PDF final con historial de cambios respecto de v3.

## 9. Camino crítico

Diseño congelado (20/11) → plantillas (4/12) → capacitación (10/12) → armado piloto (14/12) → manual final (23/12).

Las compras corren en paralelo desde el 11/11.

## 10. Riesgos

| Riesgo | Qué se hace |
|---|---|
| La resistencia con contraplaca no llega fabricada y ensayada al 20/11 | Se congela el diseño dibujado. El ensayo térmico pasa a la tarea 4.2 y el manual v3 lo marca "a validar en piloto". |
| Los materiales del par piloto no llegan antes del 11/12 | Comprar esta semana. Si falta algo, el armado piloto se corre al 21–23/12 y el manual final al 28–30/12. |
| Actividades 1 y 2 superpuestas tres semanas con una sola persona | Prioridad a 2.1 y 2.2 (tienen plazo de fabricación) sobre 1.6. |
| Feriados y disponibilidad de los socios en diciembre | Confirmar fechas con El Armadero esta semana. |
| Los tiempos por etapa de v3 son estimados | Decirlo explícito en el entregable 1. Los medidos entran en la versión final. |

## 11. Bitácora

| Fecha | Cambio |
|---|---|
| 11/11/2026 | Versión inicial del roadmap. |
| 11/11/2026 | Calefactor: solo se agrega la contraplaca (sin difusor, grafito, bujes ni bulones). Deflector: pliegues de 50° y 20°, parte superior paralela al fondo, inferior inclinada 20° hacia abajo, punto más bajo a 300 mm del piso. |
| 11/11/2026 | CAD v3 en archivo aparte (`LibreIncu_Rediseno_Despiece_v3.FCStd`): deflector a 60 mm del fondo; calefactor sin difusor y budinera remachada a los L sobre los soportes de la nacedora. Reemplaza a `_conHumidificador_deflector50-20.FCStd`. |
| 11/11/2026 | Confirmados: contraplaca con pestañas remachadas a la budinera y soportes de la nacedora a 55 mm. Fusible térmico agregado contra la budinera en `_v3.FCStd`. |
| 11/11/2026 | Fusible térmico redibujado (KSD301A A313) y remachado en la punta +X de la budinera; agua de referencia a 5 mm (goteo). |
| 11/11/2026 | `Rediseno/` en git. Generador único (también escribe `Deflector_Aire.dxf`). Paredes de referencia por fuera del interior: se va el solape del deflector, la contraplaca queda a 8,5 mm del piso. Pin del TRIAC: GPIO14. |
| 11/11/2026 | Carro nuevo: alma en el plano del husillo, orejas torcidas hacia el fondo; recorrido −30° a +18°. Falta reubicar los finales de carrera. |
| 11/11/2026 | Finales de carrera según la foto de Pablo: contra el lateral, los pisan los dedos del carro (+10,6° abajo, −30° arriba). |
| 11/11/2026 | Carro: vuelve la chapa original, con torsión de las orejas. Finales de carrera por posición del rodillo: conmutan a +19,6° y −37,8°. |
| 12/11/2026 | Fuente de v3: `LibreIncu_Rediseno_Despiece.FCStd`. Lista de materiales v3 en `LibreIncu_Despiece_v3.xlsx`. Rotación: 2 reed para posición + 2 V-156-1C25 para seguridad. |
| 12/11/2026 | Manual v3 por etapas en la rama `manual-v3`: fuente CAD congelada, STEP, capturas, desarrollos DXF y PDF regenerados. Chapa de impacto con autoperforantes o remaches; final de carrera A arriba (IN1, giro a la derecha), B abajo (IN2, giro a la izquierda). |
| 12/11/2026 | Carro: agujeros de la brida de Ø3 para tornillos autorroscantes de 2,9 mm (8 en la lista de materiales). El sólido del carro pasa a ser el Pad del sketch, igual al DXF: se quitan los redondeos 3D rotos. Despiece, STEP, capturas, desarrollo y PDF regenerados. |
| 13/11/2026 | Plantillas de perforación en papel (`plantillas_perforacion.py`): laterales en dos mitades (contra techo y contra piso, siempre con el fondo), techo y cunas. Fijaciones propuestas con autoperforantes de 4,2 mm; pestaña de la chapa del ventilador plegada hacia arriba. |
| 13/11/2026 | CAD: KFL08 de catálogo (agujeros a 37 mm), muñones soldados dentro de los KFL08, perno del carro en planchuela 40 mm sobre el eje (los finales conmutan a −24,3° y +31,6°), reed en las posiciones medidas y STEP con colores. Animación, STEP, capturas, inventario y PDF del manual regenerados. Despiece: 6 muñones en lugar de 3 ejes, planchuela del perno, tacos de los reed, 18 autoperforantes de las plantillas; total 866.105 $ por incubadora. |
