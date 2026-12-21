# Planos de la v3: directorio y lista

Planos de fabricación de la LibreIncu 150 v3. Cotas en mm.

## Directorio

| Uso | Ubicación |
|---|---|
| Trabajo: fuentes y salidas | `Rediseno/planos/` (git de `Rediseno`), junto a `plantillas/` |
| Publicación: PDF y DXF de corte | `docs/planos/v3/` (y `corte/`) del repo `Pablomonte/LibreIncu-150` (rama `LibreIncu-150`) |
| Manual | Miniaturas en `docs/img/planos/v3/` y lista en Anexos |

```
Rediseno/planos/
├── README.md               árbol de planos: código, título, revisión
├── fuentes/                generadores de los planos (todos.py los corre): leen las cotas del CAD
├── LI150-V3-AP_arbol.pdf
├── LI150-V3-00_conjunto-general.pdf
├── 01-mueble/
├── 02-puerta/
├── 03-bandejas/
├── 04-rotacion/
├── 05-aire/
├── 06-calor-humedad/
├── 07-tablero/
└── corte/                  DXF de corte de cada pieza, a 1:1
```

Cada plano se entrega en PDF con el nombre `LI150-V3-CC-PP_nombre`. Cada pieza que se corta tiene además su DXF de corte a 1:1, `corte/LI150-V3-CC-PP_nombre_corte.dxf`. Uso: `python3 -I planos/fuentes/todos.py`.

## Código y rótulo

**Código.** `LI150-V3-CC-PP`: `CC` es el conjunto y `PP` la pieza; `00` es el plano de conjunto.

**Rótulo.** Una sola fila en la esquina inferior derecha, sin logos ni firmas. La única nota general es «Cotas en mm».

```
┌────────────────┬─────────────────────┬───────────┬──────┬───────┬────────────────┐
│ LI150-V3-01-01 │ Lateral del husillo │ MDF 18 mm │ 1 u  │ 1:10  │ R00 25/11/2026 │
└────────────────┴─────────────────────┴───────────┴──────┴───────┴────────────────┘
  código           título                material    cant.  escala  revisión y fecha
```

## Lista

Prioridad: **1** para cortar y armar el mueble y el cajón; **2** piezas de la cámara; **3** el resto.

| Código | Título | Contenido | P |
|---|---|---|:-:|
| LI150-V3-AP | Árbol de planos | Lista y relación de todos los planos | 3 |
| LI150-V3-00 | Conjunto general | Vistas y lista de partes con su plano | 2 |
| **01 Mueble** | | | |
| LI150-V3-01-00 | Conjunto mueble | Frente, corte y planta con las bisagras de la tapa, lista de partes, uniones y orden de armado. H2: uniones a 1:1 (tarugo, tornillo del fondo y pata). H3: despiece isométrico | 1 |
| LI150-V3-01-01 | Lateral del husillo | 1104 × 500; agujeros de KP08, KFL08, finales de carrera, reed, soporte de la nacedora, deflector, chapa del ventilador, tarugos y tornillos del fondo; cotas de referencia desde techo, piso, fondo y puerta. H2: zona del husillo a 1:2 | 1 |
| LI150-V3-01-02 | Lateral opuesto | 1104 × 500; KFL08, soporte de la nacedora, deflector, chapa del ventilador, tarugos y tornillos del fondo | 1 |
| LI150-V3-01-03 | Tapa superior | 500 × 518; dos bisagras de libro de 101 atrás, a 80 de cada costado; sin tarugos | 1 |
| LI150-V3-01-04 | Tapa inferior | 500 × 500; tarugos, patas y tornillos del fondo | 1 |
| LI150-V3-01-05 | Techo (divisor) | 464 × 500; agujero pasante Ø28 del eje del motor y el acople, en línea con el husillo (15 del lateral del husillo, 40 del fondo), que tapa la brida; pases Ø25 de cables y Ø14 de la manguera; tarugos | 1 |
| LI150-V3-01-06 | Frente del cajón | 464 × 112, fijo; tarugos; sin agujeros en las caras | 1 |
| LI150-V3-01-07 | Fondo | 500 × 1122; 18 tornillos 4 × 40 avellanados; pases Ø20 del desagote, Ø14 del cable de alimentación y Ø22 del pasamuro de 1/2" de la entrada de agua | 1 |
| LI150-V3-01-08 | Perfiles de chapa de los cantos | Perfil U 0,5: cantos delanteros de los laterales (1104) y de la tapa inferior (500); corte y desarrollo | 3 |
| **02 Puerta** | | | |
| LI150-V3-02-00 | Conjunto puerta | Bisagras de libro de 101, perilla, cadena y burlete Diler 20 × 10 (2 × 464 + 2 × 974); sin cierre | 1 |
| LI150-V3-02-01 | Placa puerta | 500 × 1010; bisagras y perilla; sin ventana | 1 |
| LI150-V3-02-02 | Perfil U de la puerta | 1010 y 500, alas a 45°; corte y desarrollo | 3 |
| **03 Bandejas** | | | |
| LI150-V3-03-00 | Conjunto bandeja | Cuna, tiras ranuradas, malla y fleje; grilla de 8 × 8 | 2 |
| LI150-V3-03-01 | Cuna | Perfil L 10 × 10 × 3,2; agujeros Ø8 a 4,5 del borde para los muñones y Ø4,5 a 6,8 para el tornillo de la varilla; muñones de 22 y 38, a 1,2 del lateral; tornillo M4 × 25 de la varilla con tuerca y autofrenante. Variante superior con planchuela del perno del carro e imán. H2: brazos a 1:2 | 2 |
| LI150-V3-03-02 | Tira ranurada de bandeja | Tira de plástico de 390 × 35, 7 ranuras de 18 cada 48,75, de ancho igual al espesor más 0,2; 14 por bandeja, encastradas. DXF de corte `tira_ranurada_bandeja.dxf` | 2 |
| LI150-V3-03-03 | Malla de bandeja | Malla electrosoldada a medida de la bandeja | 3 |
| LI150-V3-03-04 | Varilla de vínculo | Planchuela 20 × 3,2 × 260, 3 agujeros Ø12,7 con rulemanes R3ZZ a presión | 2 |
| LI150-V3-03-05 | Fleje une cunas | Desde `fleje-une-cunas.stl` | 3 |
| LI150-V3-03-06 | Bandeja nacedora (piso) | Chapa lateral 0,9 y fondo 0,3; apoyo en la cámara de 464 | 2 |
| **04 Rotación** | | | |
| LI150-V3-04-00 | Conjunto rotación | Husillo, KP08, acople, motorreductor SP 8-18 vertical, carro, finales de carrera y reed, acotados desde techo, fondo y lateral del husillo | 2 |
| LI150-V3-04-01 | Carro | Desarrollo (`carro_portatuercas_corredera-Body.dxf`), torsión de los cuellos y plegado de las orejas | 2 |
| LI150-V3-04-02 | Montaje del motor | SP 8-18 vertical con su brida ovalada de chapa de 0,5 atornillada sobre el techo: 110,5 sobre el techo, 1,5 libres hasta la tapa superior. Eje Ø8 h5 que atraviesa brida y techo y queda a 0,5 del husillo. El acople se aprieta al eje en el banco, con 8,5 de eje libre, y baja con el motor por el agujero Ø28 del techo; queda 0,5 sobre el KP08. Carga radial ≤ 8 kgf a 20 del plano de montaje, axial ≤ 2 kgf | 1 |
| LI150-V3-04-03 | Perno del carro, planchuela y tacos de los reed | Piezas chicas de la rotación | 3 |
| **05 Aire** | | | |
| LI150-V3-05-00 | Conjunto aire | Ventilador, chapa soporte y deflector, con posiciones | 2 |
| LI150-V3-05-01 | Chapa soporte del ventilador | 494 × 227, pestañas de 15, inclinada 41° | 2 |
| LI150-V3-05-02 | Deflector | 494 × 215, paños de 115, 60 y 40, pliegues de 50° y 20° (`Deflector_Aire.dxf`) | 2 |
| **06 Calor y humedad** | | | |
| LI150-V3-06-00 | Conjunto calor y humedad | Budinera, resistencia, contraplaca, perfiles L, fusible, chapa de impacto y aspersor | 2 |
| LI150-V3-06-01 | Soporte de la nacedora | Perfil L 20 × 20 × 3,2 × 420; 3 agujeros | 2 |
| LI150-V3-06-02 | Perfil L de la budinera | 462: 1 de juego contra cada lateral, para sacar la budinera | 2 |
| LI150-V3-06-03 | Contraplaca | Desde `contraplaca_desarrollo.dxf` | 3 |
| LI150-V3-06-04 | Chapa de impacto del agua | 435 × 275, respaldo trapezoidal de 95 abajo y 210 arriba | 3 |
| LI150-V3-06-05 | Ménsula del aspersor | Boquilla Ø6 apuntando a la chapa de impacto | 2 |
| LI150-V3-06-06 | Caja de bomba y electroválvula | Caja IP65 en el cajón: bomba de 12 V (98 × 169) acostada y electroválvula de 12 V 1/2"; fijación, desagote afuera por el fondo (Ø20) y manguera por el techo (Ø14); alto ≤ 112 | 1 |
| **07 Tablero** | | | |
| LI150-V3-07-00 | Cajón y tablero eléctrico y de control | Disposición en el cajón (464 × 482 × 112): caja del tablero IP65 437 × 285 × 108, motor, caja de bomba y electroválvula, pases por el techo y el fondo, prensacables, recorridos de cables y mangueras, fijación de las cajas | 1 |
| LI150-V3-07-01 | Gabinete de la placa Olivia | Desde `gabinete placa.FCStd` | 3 |

Las plantillas de perforación siguen en `Rediseno/plantillas/` (`plantillas_perforacion.py`). En el árbol figuran como `LI150-V3-P-01` a `P-07`: laterales del husillo superior e inferior, laterales opuestos superior e inferior, techo, cunas y chapa soporte del ventilador.

## Convenciones de dibujo

- **Detalles a otra escala.** Van en otra hoja del mismo plano, con el código seguido de H2, H3: `LI150-V3-01-01 H2`, archivo `LI150-V3-01-01-H2_nombre`. La hoja 1 no lleva sufijo. Cada hoja tiene una sola escala y su DXF, en tamaño real.
- **Marcas de agujeros.** K (KFL08), P (KP08), F (final de carrera), R (reed), V (chapa del ventilador), N (soporte de la nacedora), D (deflector), T (tarugo en la cara), C (tarugo en el canto), S (tornillo del fondo), M (motor), PC y PM (pases del techo), DG, PA y PE (pases del fondo: desagote, cable de alimentación y entrada de agua), A (pata), B (bisagra de la puerta) y PL (perilla).
- **Cotas de referencia.** En los laterales y los conjuntos, por coordenadas desde el techo, el piso y el fondo, como en las plantillas. Lo que se ubica desde el frente lleva una cota común.
- **Generadores.** `planos_v3.py` (hoja, mueble, puerta y cajón), `planos_perfiles.py` (01-08 y 02-02), `planos_camara.py` (piezas de la cámara), `planos_conjuntos.py` (00, 04-00, 05-00, 06-00 y AP), `chapa_ranurada.py` (03-02) y `dxf_corte.py` (DXF de corte de cada pieza, en `planos/corte/`). `todos.py` corre todos.
- **DXF de corte.** Una pieza a 1:1 por archivo, con una capa por operación (contorno, plegados, agujeros por diámetro y profundidad, cantos, marcas) y las cotas en su propia capa, con líneas y textos, sin rellenos. Detalle de las capas en `planos/README.md`.

## Decisiones

- **Tapa superior.** Dos bisagras de libro de 101 atrás, entre su canto trasero y la cara trasera del fondo, a 80 de cada costado.
- **Techo.** Agujero pasante Ø28 para el eje del motor y el acople. El acople se aprieta al eje del motor en el banco, baja con el motor por el agujero y la brida lo tapa; el prisionero de abajo se aprieta desde la cámara.
- **Perfiles de chapa.** Perfil U de 0,5 (18 de luz, alas de 18) en los cuatro cantos de la puerta, con las alas a 45° en las esquinas, y en los cantos delanteros de los laterales (1104) y de la tapa inferior (500). El del lateral lleva cortada el ala interior en los 130 de arriba, donde apoyan el techo y el frente del cajón; el de la tapa inferior, el ala de arriba en las puntas (18), donde apoyan los laterales. El canto delantero del techo no lleva.
- **Salidas del cajón.** El cable de alimentación (PA) y la entrada de agua (PE) salen por el fondo, sobre el techo; el frente del cajón no lleva agujeros. Sin ventilación: las dos cajas son IP65.
- **Desagote de la caja de bomba.** Afuera, por un pase de Ø20 en el fondo.
- **Lugar en el cajón.** Entran la caja del tablero contra el frente, el motor en la esquina del husillo y el fondo, y la caja de bomba en la esquina del lateral opuesto y el fondo (LI150-V3-07-00). Los prensacables PG13,5 van en la cara trasera de la caja del tablero, entre la caja de bomba y el motor.
- **Tornillos de los KFL08 y KP08.** Para madera, cabeza tanque: 4 × 20 en los KFL08 y 4 × 16 en los KP08, con pre-agujero Ø3 × 12 en el lateral.
- **Varilla de vínculo.** Un rulemán R3ZZ (4,76 × 12,7 × 4,98) a presión en cada agujero de la planchuela, sobre un tornillo Allen M4 × 25 ajustado al brazo de la cuna con tuerca M4; una autofrenante M4 lo retiene. El agujero del tornillo va a 6,8 del borde de abajo del ala para que la cabeza apoye sobre el ala horizontal.
- **Carro.** Tuerca T8 con tornillos M3 × 12 y tuerca, agujeros de Ø3,4 en las orejas. El perno del carro lleva del otro lado una arandela plana M8 y una arandela de retención a presión Ø8.
- **Puerta.** Sin ventana.

## Para decidir

1. **Motor.** Medir la brida (contorno y agujeros), el diámetro del motor y el largo del eje bajo la cara de apoyo. Con un eje de 28, el extremo queda a 0,5 del husillo. Un cuerpo coaxial con el husillo, que está a 15 del lateral, tiene que medir Ø29 o menos; con Ø37, el eje tiene que estar corrido 7 o más hacia adentro. La brida tiene que tapar el agujero de Ø28, que queda a 1 del lateral. Con estas medidas se dibujan el 04-02 y los agujeros de la brida en el 01-05.
2. **Caja de bomba y electroválvula.** Elegir la caja (en el CAD, 300 × 180 × 110) y medir el tercer lado de la bomba y la electroválvula. Con eso se dibuja el 06-06.
3. **Bisagras de libro de 101.** Cada hoja mide unos 38 [S] y los cantos de la tapa superior y de la puerta, 18: definir con la pieza cómo se montan. Con eso se dibujan el corte de la junta trasera (01-03), el detalle de la bisagra montada (02-00) y los agujeros (01-03, 02-01).
4. **Burlete, perilla y cadena.** La puerta no lleva cierre: apoya en el burlete Diler 20 × 10. Medir el burlete comprimido (luz entre la puerta y el mueble, 02-00), la perilla (tornillo y agujero, 02-01) y dónde se fija la cadena que limita la apertura.
5. **Bandeja.** Qué lleva cada bandeja además de la cuna y las tiras ranuradas (malla, fleje) y con qué medidas; espesor del plástico de las tiras: 03-00, 03-03 y 03-05 (desde `fleje-une-cunas.stl`). La bandeja no puede apoyar sobre el borde de arriba del brazo del husillo junto al tornillo de la varilla: la cabeza Allen M4 (Ø7, centro a 6,8 del borde de abajo) sobresale 0,3 de ese borde. En el CAD, el marco provisorio de la bandeja la toca (1,8 mm³ por bandeja en `interferencias.py`).
6. **Bandeja nacedora.** Apoya en los soportes de la nacedora, igual que los perfiles L de la budinera: definir si convive con la budinera o la reemplaza, y su ancho para la cámara de 464 (03-06).
7. **Ménsula del aspersor.** No está en el CAD: posición, forma y fijación (06-05).
8. **Gabinete de la placa Olivia.** Se dibuja desde `gabinete placa.FCStd` (07-01), con FreeCAD.
9. **Prensacables.** Cantidad, según los cables que entran al tablero (alimentación, cámara por PC, motor, bomba y electroválvula); el despiece lista 2.
10. **Posiciones de los planos para confirmar.** Tarugos a 50, 250 y 450 del fondo, y frente con techo a 116 de cada lateral. Tornillos del fondo: en cada lateral cada 200, desde 50 sobre el piso; en la tapa inferior y el techo, a 82, 232 y 382 del lateral opuesto; avellanado Ø8,5 × 90° y pre-agujero Ø3 × 25 en el canto. Bisagras de la puerta a 120 de cada punta y perilla a media altura, a 40 del canto opuesto. Patas a 40 de los cantos, con tornillo para madera 4 × 25 por su arandela (verificar con la pata). Pases: cables Ø25 a 84 del lateral del husillo y 130 del fondo; manguera Ø14 a 174 y 30; en el fondo, desagote Ø20 a 404 del lateral del husillo y 10 sobre el techo, cable de alimentación Ø14 a 104 y 60, entrada de agua Ø22 (pasamuro de 1/2") a 344 y 55. Cajas del cajón atornilladas al techo con tornillos para madera 4 × 16. Esquinas de la cuna a 45°, soldadas. Agujeros Ø4,5 en las pestañas de la chapa del ventilador y del deflector y en los soportes de la nacedora. Perfil L de la budinera de 2 de espesor.
