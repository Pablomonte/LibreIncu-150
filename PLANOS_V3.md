# Planos de la v3: directorio y lista

Planos de fabricación de la LibreIncu 150 v3. Cotas en mm.

## Directorio

| Uso | Ubicación |
|---|---|
| Trabajo: fuentes y salidas | `Rediseno/planos/` (git de `Rediseno`), junto a `plantillas/` |
| Publicación: PDF y DXF | `HardWare/Mecanica/v3/` del repo `Pablomonte/LibreIncu-150` (rama `LibreIncu-150`) |
| Manual | Miniaturas en `docs/img/planos/v3/` y lista en Anexos |

```
Rediseno/planos/
├── README.md               árbol de planos: código, título, revisión
├── fuentes/                planos_v3.FCStd (TechDraw) o planos_v3.py
├── LI150-V3-AP_arbol.pdf
├── LI150-V3-00_conjunto-general.pdf / .dxf
├── 01-mueble/
├── 02-puerta/
├── 03-bandejas/
├── 04-rotacion/
├── 05-aire/
├── 06-calor-humedad/
└── 07-tablero/
```

Cada plano se entrega en PDF y DXF con el nombre `LI150-V3-CC-PP_nombre`.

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
| LI150-V3-01-00 | Conjunto mueble | Vistas, uniones (tarugos, tornillos del fondo), orden de armado y cajón | 1 |
| LI150-V3-01-01 | Lateral del husillo | 1104 × 500; agujeros de KP08, KFL08, finales de carrera, reed, soporte de la nacedora, deflector, chapa del ventilador y tarugos | 1 |
| LI150-V3-01-02 | Lateral opuesto | 1104 × 500; KFL08, soporte de la nacedora, deflector, chapa del ventilador y tarugos | 1 |
| LI150-V3-01-03 | Tapa superior | 500 × 518; se levanta para abrir el cajón: bisagras o traba, sin tarugos | 1 |
| LI150-V3-01-04 | Tapa inferior | 500 × 500; tarugos y patas | 1 |
| LI150-V3-01-05 | Techo (divisor) | 464 × 500; paso del eje del motor y agujeros de la brida, en línea con el husillo (15 del lateral del husillo, 40 del fondo); pases de cable y manguera al cajón | 1 |
| LI150-V3-01-06 | Frente del cajón | 464 × 112, fijo; salidas al exterior | 1 |
| LI150-V3-01-07 | Fondo | 500 × 1122; tornillos | 1 |
| LI150-V3-01-08 | Perfiles de chapa de los cantos | Si se usan | 3 |
| **02 Puerta** | | | |
| LI150-V3-02-00 | Conjunto puerta | Bisagras ficha de 63, cierre de tracción y burlete (2 × 464 + 2 × 974) | 1 |
| LI150-V3-02-01 | Placa puerta | 500 × 1010; agujeros de bisagras y cierre, y ventana si se usa | 1 |
| LI150-V3-02-02 | Perfil U de la puerta | 1010 y 500, si se usan | 3 |
| **03 Bandejas** | | | |
| LI150-V3-03-00 | Conjunto bandeja | Cuna, chapa ranurada, malla, maple y fleje; bandejas de 50 y 58 huevos | 2 |
| LI150-V3-03-01 | Cuna | Perfil L 10 × 10 × 3,2; agujeros Ø8 a 4,5 del borde; muñones de 22 y 38, a 1,2 del lateral; perno de la varilla. Variante superior con planchuela del perno del carro e imán | 2 |
| LI150-V3-03-02 | Chapa ranurada de bandeja | Desde `chapa_ranurada_bandeja.dxf` | 2 |
| LI150-V3-03-03 | Malla y cortes de maple | Bandejas de 50 y 58 huevos | 3 |
| LI150-V3-03-04 | Varilla de vínculo | Planchuela 20 × 3,2 × 260, 3 agujeros Ø8 | 2 |
| LI150-V3-03-05 | Fleje une cunas | Desde `fleje-une-cunas.stl` | 3 |
| LI150-V3-03-06 | Bandeja nacedora (piso) | Chapa lateral 0,9 y fondo 0,3; apoyo en la cámara de 464 | 2 |
| **04 Rotación** | | | |
| LI150-V3-04-00 | Conjunto rotación | Husillo, KP08, acople, motorreductor SP 8-18 vertical, carro, finales de carrera y reed, acotados desde techo, fondo y lateral del husillo | 2 |
| LI150-V3-04-01 | Carro | Desarrollo (`carro_portatuercas_corredera-Body.dxf`), torsión de los cuellos y plegado de las orejas | 2 |
| LI150-V3-04-02 | Montaje del motor | SP 8-18 vertical con su brida ovalada de chapa de 0,5 atornillada sobre el techo: 110,5 sobre el techo, 1,5 libres hasta la tapa superior. Eje Ø8 h5 que atraviesa brida y techo; acople justo debajo del techo, a ≤ 1 del husillo. Carga radial ≤ 8 kgf a 20 del plano de montaje, axial ≤ 2 kgf | 1 |
| LI150-V3-04-03 | Perno del carro, planchuela y tacos de los reed | Piezas chicas de la rotación | 3 |
| **05 Aire** | | | |
| LI150-V3-05-00 | Conjunto aire | Ventilador, chapa soporte y deflector, con posiciones | 2 |
| LI150-V3-05-01 | Chapa soporte del ventilador | 494 × 227, pestañas de 15, inclinada 41° | 2 |
| LI150-V3-05-02 | Deflector | 494 × 225, pliegues de 50° y 20° (`Deflector_Aire.dxf`) | 2 |
| **06 Calor y humedad** | | | |
| LI150-V3-06-00 | Conjunto calor y humedad | Budinera, resistencia, contraplaca, perfiles L, fusible, chapa de impacto y aspersor | 2 |
| LI150-V3-06-01 | Soporte de la nacedora | Perfil L 20 × 20 × 3,2 × 420; 3 agujeros | 2 |
| LI150-V3-06-02 | Perfil L de la budinera | 464, con el juego para sacar la budinera | 2 |
| LI150-V3-06-03 | Contraplaca | Desde `contraplaca_desarrollo.dxf` | 3 |
| LI150-V3-06-04 | Chapa de impacto del agua | 435 × 275, respaldo trapezoidal de 95 abajo y 210 arriba | 3 |
| LI150-V3-06-05 | Ménsula del aspersor | Boquilla Ø6 apuntando a la chapa de impacto | 2 |
| LI150-V3-06-06 | Caja de bomba y electroválvula | Caja IP65 en el cajón: bomba de 12 V (98 × 169) acostada y electroválvula de 12 V 1/2"; fijación, desagote y pases de manguera por el techo; alto ≤ 112 | 1 |
| **07 Tablero** | | | |
| LI150-V3-07-00 | Cajón y tablero eléctrico y de control | Disposición en el cajón (464 × 482 × 112): caja del tablero IP65 437 × 285 × 108, motor, caja de bomba y electroválvula, pases por el techo y ventilación | 1 |
| LI150-V3-07-01 | Gabinete de la placa Olivia | Desde `gabinete placa.FCStd` | 3 |

Las plantillas de perforación siguen en `Rediseno/plantillas/` (`plantillas_perforacion.py`). En el árbol figuran como `LI150-V3-P-01` a `P-06`: laterales del husillo superior e inferior, laterales opuestos superior e inferior, techo y cunas.

## Para decidir antes de dibujar

1. **Motor.** Medir la brida (contorno y agujeros), el diámetro del motor y el largo del eje. El eje tiene que salir unos 28 bajo la brida: atraviesa 18,5 de brida y techo y llega a 1 del husillo, que arranca a 10 bajo el techo.
2. **Lugar en el cajón.** Verificar que entren juntos, en 464 × 482 × 112, la caja del tablero (437 × 285 × 108), la caja de la bomba y la electroválvula, y el motor.
3. **Tapa superior.** Cómo se levanta: bisagras atrás o apoyada con traba.
4. **Perfiles de chapa en los cantos del mueble y la puerta.** Si se usan.
