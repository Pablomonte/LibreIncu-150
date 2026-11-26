# Prompt para el dibujante: completar los planos de la v3

Sos el dibujante de la incubadora LibreIncu 150 v3, con mueble de cajón superior. El CAD, las plantillas de perforación y el manual ya están en este diseño. Falta completar los planos: agregar en los que ya están el texto, las cotas y los detalles previstos, y dibujar los que faltan. Medidas en mm. Ejes del CAD: X ancho, Y profundidad desde el fondo, Z altura desde el piso de la cámara. Visto desde la puerta, el lateral del husillo (X = `CHAMBER_WIDTH`) es el izquierdo.

## 1. Fuentes

| Qué | Dónde |
|---|---|
| CAD (fuente de las cotas) | `Rediseno/LibreIncu_Rediseno_Despiece.py` y `fuente_calor.py` → `LibreIncu_Rediseno_Despiece.FCStd` |
| Plantillas de perforación | `plantillas_perforacion.py` → `plantillas/` (P-01 a P-06) |
| Planos | `planos/fuentes/planos_v3.py` (mueble, puerta y cajón) y `planos/fuentes/chapa_ranurada.py` (03-02) → `planos/CC-…/` |
| Lista, código, rótulo, decisiones y pendientes | `Rediseno/PLANOS_V3.md` |
| Árbol de planos | `planos/README.md` |
| Despiece | `despiece_v3_xlsx.py` → `LibreIncu_Despiece_v3.xlsx`; `inventario_md.py` → `docs/inventario.md` del manual |
| Manual | `~/repos/LibreIncu-150-manual`, rama `manual-v3`; procedimiento en `Rediseno/herramientas/README.md` y `fuentes/README.md` |
| Mueble | `~/repos/LibreIncu-150-manual/fuentes/mueble-cortes.pdf` |
| Planos del INTI (piezas que se mantienen) | `Proyecto-Incubadora/HardWare/Mecanica/ALT-INC001-*.pdf`, solo lectura |

Las cotas se leen de las constantes de los generadores: no se copian a mano. Las fijaciones del mueble y de la puerta (tarugos, tornillos del fondo, bisagras, cierre y patas) no están en el CAD: se definen como constantes al principio de `planos_v3.py`.

## 2. Diseño vigente

**Mueble.** MDF melamina de 18. Los laterales van entre las tapas; el techo y el frente del cajón, entre los laterales; el fondo, atornillado por detrás.

| Pieza | Cant. | Medida | Fijación |
|---|---|---|---|
| Lateral | 2 | 1104 × 500 | Tarugos a la tapa inferior, al techo y al frente del cajón |
| Tapa superior | 1 | 500 × 518 | Dos bisagras ficha 63 × 50 atrás, a 80 de cada costado; sin tarugos |
| Tapa inferior | 1 | 500 × 500 | Cuatro patas Ø40 × 20, a 40 de los cantos |
| Techo (divisor) | 1 | 464 × 500 | Cara superior a 112 del borde de los laterales; agujero pasante Ø28 del motor; pases Ø25 (cables) y Ø14 (manguera) |
| Frente del cajón | 1 | 464 × 112 | Fijo, sobre el techo y al ras del frente |
| Fondo | 1 | 500 × 1122 | 18 tornillos 4 × 40 a laterales, tapa inferior y techo; pase Ø20 del desagote |
| Puerta | 1 | 500 × 1010 | Bisagras ficha 63 × 50 del lado del husillo [S] y cierre de tracción en el lateral opuesto [S]; burlete D de 18 (2 × 464 + 2 × 974) |

Cámara 464 × 500 × 974. Cajón 464 × 482 × 112. Exterior 500 × 536 × 1140.

**Cajón.**
- **Caja del tablero:** IP65 437 × 285 × 108, centrada a lo ancho, a 2 del frente del cajón.
- **Motorreductor SP 8-18:** en la esquina del husillo y el fondo.
- **Caja de bomba y electroválvula:** IP65 de 300 × 180 × 110 [S], a 8 del lateral opuesto y del fondo [S]. Adentro van la bomba de 98 × 169 acostada (el tercer lado, 98, es [S]) y la electroválvula de 1/2" (85 × 45 × 70 [S]).

**Motor y acople**, en Z:
| Elemento | Medida |
|---|---|
| KP08 superior | Centro a 30 del techo (944); cuerpo hasta 951,5 |
| Husillo | Termina a 10 bajo el techo (964) |
| Acople Ø24 × 32 | De 952 a 984: 0,5 sobre el KP08 y adentro del agujero Ø28 del techo |
| Techo | De 974 a 992 |
| Brida | Chapa de 0,5 sobre el techo |
| Motor | 110 sobre la brida; quedan 1,5 libres hasta la tapa superior |
| Eje Ø8 h5 | 28 [S] bajo la cara de apoyo; su extremo queda a 0,5 del husillo y hay 8,5 de eje libre sobre el acople |
| Motor y brida supuestos | Ø37 [S], eje corrido 7 hacia adentro [S]; brida ovalada 60 × 37 [S] con agujeros a 48 [S] |

Montaje: el acople se aprieta al eje en el banco, baja con el motor por el agujero y la brida lo tapa. El prisionero de abajo se aprieta desde la cámara.

**Cámara.**
- Ejes de bandeja a 260 del fondo y a 255, 375 y 495 del techo.
- Cuna a 20 del lateral opuesto y a 36 del lateral del husillo; muñones de 22 y 38, a 1,2 de cada lateral.
- Husillo a 15 del lateral del husillo y 40 del fondo.
- Deflector de 494 × 215, con paños de 115, 60 y 40 y pliegues de 50° y 20°; paño vertical a 60 del fondo, punto más bajo a 300 del piso.
- Chapa del ventilador de 494 × 227 (464 y pestañas de 15 hacia arriba), inclinada 41°. El ventilador va corrido 11 del centro de la chapa hacia el borde bajo.
- Soportes de la nacedora de 420, con la cara superior a 55 del piso.
- Perfiles L de la budinera de 462, con 1 de juego por punta [S].

En el CAD no hay interferencias entre componentes. La bandeja inferior pasa a 1,9 mm del deflector como mínimo.

## 3. Convenciones de los planos

1. **Código, rótulo y nombre** según `PLANOS_V3.md`. Revisión R00 con la fecha del día. Una escala por hoja, de la serie 1:1, 1:2, 1:5 o 1:10.
2. **Archivos.** Cada plano va en PDF y en DXF R12. En el DXF, las vistas van en tamaño real, con el rótulo escalado y las capas CONTORNO, OCULTAS, EJES, COTAS, REFERENCIA, AGUJEROS, CORTE, TEXTO y ROTULO. El DXF del 03-02 es la excepción: es el DXF de corte de la tira.
   - Un detalle a otra escala va en otra hoja con su propio código de hoja, o dibujado en tamaño real en el DXF y escalado solo en el PDF. Elegir un criterio, aplicarlo en todos los planos y anotarlo en `PLANOS_V3.md`.
3. **Orientación de las vistas.**
   - **Laterales:** vistos desde adentro de la cámara, con coordenadas desde el canto trasero y el inferior. El canto trasero va a la derecha en el lateral del husillo y a la izquierda en el opuesto.
   - **Plantas:** frente abajo, fondo arriba, lateral del husillo a la izquierda.
   - **Frentes:** vistos desde la puerta.
   - **Fondo:** visto desde atrás, con el lateral opuesto a la izquierda.
4. **Agujeros.** Cada agujero lleva cruz de centro y una marca. La tabla da, por marca: las dos coordenadas desde los cantos de la vista, el agujero (Ø × profundidad) y para qué es.
   - Marcas: K (KFL08), P (KP08), F (final de carrera), R (reed), V (chapa del ventilador), N (soporte de la nacedora), D (deflector), T (tarugo en la cara), C (tarugo en el canto), S (tornillo del fondo), M (motor), PC, PM y DG (pases).
   - Las mismas marcas y cotas que las plantillas.
5. **Texto.**
   - La única nota general es «Cotas en mm».
   - Junto a cada vista o tabla va lo necesario para fabricar: título de la vista, canto de referencia, cara o canto de cada agujero, qué se marca con la pieza y qué plano o plantilla se usa.
   - Sin historia ni estados, sin [S] y sin «pendiente» en el plano: lo que falta va en `PLANOS_V3.md`.
6. **Generador.**
   - `chapa_ranurada.py` importa `Sheet`, `View`, `fmt`, `GREY`, `PLANOS` y `RED` de `planos_v3.py`: no cambiar sus firmas.
   - Después de tocar `planos_v3.py`, correr los dos generadores y comprobar que el 03-02 salga igual.
   - Un conjunto nuevo puede ir en su propio archivo dentro de `planos/fuentes/` importando lo mismo.

## 4. Tareas

**A. Completar los planos hechos.**

| Plano | Texto, cotas y detalles que faltan |
|---|---|
| 01-00 Conjunto mueble | Planta con las bisagras de la tapa. Detalles de unión: tarugo cara-canto (Ø8 × 13 en la cara y Ø8 × 28 en el canto) y tornillo del fondo avellanado. Globos de las posiciones 9 a 12. Una isométrica, si se puede generar sin FreeCAD o exportar del FCStd |
| 01-01 y 01-02 Laterales | En la vista, además de la tabla, las cotas de referencia de cada grupo, desde el techo, el fondo y el piso, como en las plantillas: <br>• ejes de bandeja (260; 255, 375 y 495) <br>• husillo (40) y KP08 (30 y 365) <br>• finales de carrera (110 y 350) y reed (210/210 y 210/305) <br>• cara superior de la nacedora (55) <br>• deflector (60 y 300) <br>• chapa del ventilador (250 y 80 de la puerta; 150 del techo) <br>Detalle de la zona del husillo (KP08, finales y reed) a escala mayor. Tornillo de los KFL08 y KP08: tipo y largo (bulón pasante con tuerca o tornillo para madera); el despiece los lista como M4 [S] |
| 01-03 Tapa superior | Corte por la junta trasera con la bisagra montada. Agujeros de las bisagras, una vez medida la bisagra |
| 01-04 Tapa inferior | Tornillo de las patas. Pre-agujero en el canto trasero para los tornillos del fondo, si se decide |
| 01-05 Techo | Agujeros de la brida y contorno del motor, una vez medido. Recordatorio de perforar M con la plantilla del techo (P-05) |
| 01-06 Frente del cajón | Salidas al exterior, una vez decididas |
| 01-07 Fondo | Avellanado (diámetro y ángulo) y largo del tornillo |
| 02-00 Conjunto puerta | Detalles de la bisagra montada y del cierre de tracción; corte del burlete con la puerta cerrada; perfiles U de la puerta |
| 02-01 Placa puerta | Agujeros de las bisagras y del gancho del cierre, una vez medidas las piezas. Ventana, si se decide |
| 07-00 Cajón y tablero | Prensacables de la caja del tablero (PG13,5) y por qué cara salen; recorrido de cables y mangueras; fijación de las cajas al techo; ventilación, si se decide |

**B. Dibujar los que faltan,** por prioridad, con el contenido de la lista de `PLANOS_V3.md`.
1. **Prioridad 1:**
   - 04-02 Montaje del motor: necesita las medidas del motor.
   - 06-06 Caja de bomba y electroválvula: necesita la caja elegida y las medidas de la bomba y la electroválvula.
2. **Prioridad 2:**
   - 00 Conjunto general;
   - 03-00, 03-01, 03-04 y 03-06 (bandejas);
   - 04-00 y 04-01 (rotación);
   - 05-00, 05-01 y 05-02 (aire);
   - 06-00, 06-01, 06-02 y 06-05 (calor y humedad).
   - Fuentes: las constantes del CAD, los DXF de la raíz (`Deflector_Aire.dxf`, `carro_portatuercas_corredera-Body.dxf`, `fuente_calor/contraplaca_desarrollo.dxf`) y el FCStd para las posiciones.
   - La cuna (03-01) lleva las mismas cotas que la plantilla de cunas. Las chapas plegadas van con su desarrollo acotado y sus pliegues.
3. **Prioridad 3:**
   - AP (árbol de planos);
   - 01-08 y 02-02 (perfiles de chapa);
   - 03-03 y 03-05 (malla y fleje);
   - 04-03 (piezas chicas de la rotación);
   - 06-03 y 06-04 (contraplaca y chapa de impacto);
   - 07-01 (gabinete de Olivia, desde `gabinete placa.FCStd`).

**C. Integrar.**
1. Actualizar `planos/README.md` y, en `PLANOS_V3.md`, las decisiones y los pendientes que se resuelvan.
2. Revisar que las cantidades de fijaciones de los planos coincidan con el despiece (`despiece_v3_xlsx.py`). Si cambian, regenerar el xlsx y `inventario.md`, con `uv run --no-project --with openpyxl` y la propia planilla como fuente (copiada a un temporal).
3. **Manual.**
   - Miniaturas de los planos en `docs/img/planos/v3/`, lista en Anexos y registro en `fuentes/README.md`.
   - Renumerar las figuras si se agregan.
   - Regenerar el PDF con `docs/build_doc.py` y compilar con `mkdocs build --strict`.
4. **Publicación** en `HardWare/Mecanica/v3/` de `Pablomonte/LibreIncu-150`: solo con el pedido explícito del usuario.

**D. Si una respuesta cambia una cota del diseño:**
1. Cambiarla en el generador.
2. Regenerar el FCStd con `herramientas/jobs/regenerar_despiece.py`.
3. Verificar con `herramientas/jobs/interferencias.py` (unos 7 min).
4. Regenerar las plantillas y los planos.
5. Seguir el procedimiento de `herramientas/README.md` para el manual: FCStd y su SHA-256, STEP, capturas, desarrollos (`scripts/render_desarrollos.py` tiene fijos los paños del deflector), DXF, animación, inventario y PDF.
6. Corregir la cota en todas las páginas del manual y avisar.

## 5. Preguntas que se resuelven antes de dibujar

| Pregunta | Destraba |
|---|---|
| Medidas del motor: brida (contorno y agujeros), diámetro y largo del eje bajo la cara de apoyo. Un cuerpo coaxial con el husillo tiene que medir Ø29 o menos; con Ø37, el eje va corrido 7 o más. La brida tiene que tapar el agujero Ø28, que queda a 1 del lateral | 04-02, 01-05, 07-00 |
| Caja de bomba y electroválvula: modelo, medidas, fijación al techo | 06-06, 07-00 |
| Bisagra ficha 63 × 50: la hoja (≈ 25) es más ancha que el canto de 18. Verificar con la pieza o elegir otra | 01-03, 02-00, 02-01 |
| Tornillos de los KFL08 y KP08 | 01-01, 01-02 |
| Perfiles de chapa: cantos y largos. El canto delantero del techo no admite un perfil U | 01-08, 02-02 |
| Salidas del cajón (cable de alimentación, entrada de agua) y ventilación | 01-06, 07-00 |
| Ventana de la puerta | 02-01 |
| Posiciones supuestas de los planos: tarugos, tornillos del fondo, bisagras de la puerta, cierre, patas y pases (detalle en `PLANOS_V3.md`) | 01-*, 02-* |

Lo que el usuario pueda contestar se pregunta de una vez al empezar. Lo que dependa de medir piezas queda anotado y se sigue con el resto.

## 6. Reglas

- **FreeCAD.**
  - Usar el bridge: `python3 Rediseno/herramientas/fc_bridge.py launch`, después `job script.py --timeout N`. Los trabajos están en `herramientas/jobs/`.
  - Todo job que importe los generadores agrega `RED` a `sys.path`.
  - `exec` corta a los 30 s. No cerrar la ventana principal. Cerrar los documentos abiertos antes de verificar un FCStd regenerado. Medir con `optimalBoundingBox`, no con `BoundBox`.
- **Planos sin FreeCAD:** `python3 -I planos/fuentes/planos_v3.py`.
- **Origen de cada dato.** En el código, [S] lo supuesto y [U] lo que confirme el usuario. No inventar medidas de piezas compradas: si falta un dato, anotarlo en `PLANOS_V3.md` y preguntar.
- **Documentos sin historia.** Los planos, el manual y `PLANOS_V3.md` describen solo el diseño vigente.
- **Commits.** Solo cuando los pidan. Atómicos, con mensaje corto en español y sin líneas de atribución.

## 7. Verificaciones

1. Pasar cada PDF a PNG y revisarlo: textos que no pisen agujeros ni cotas, cotas fuera de la pieza, tablas dentro del marco y rótulo completo.
2. Auditar cada DXF con `uv run --no-project --with ezdxf` (recover/audit) y comprobar el tamaño real: el contorno y la distancia entre dos agujeros conocidos.
3. Contrastar las cotas del plano con las del CAD y con las plantillas.
4. Correr `chapa_ranurada.py` y comprobar que el 03-02 no cambie.
5. Si se tocó el manual, `mkdocs build --strict`.

## 8. Informe final

- Planos completados y nuevos: código, hoja, escala y SHA-256 del PDF y del DXF.
- Constantes que se tocaron: archivo, constante y valor.
- Verificaciones hechas.
- Preguntas abiertas y qué planos quedan bloqueados.
