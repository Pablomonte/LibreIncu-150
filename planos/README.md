# Planos de la v3

Árbol de planos de la LibreIncu 150 v3. Código, rótulo y prioridades en `../PLANOS_V3.md`.

Fuentes en `fuentes/`: `planos_v3.py` (hoja común, mueble, puerta y cajón), `planos_perfiles.py` (perfiles U), `planos_camara.py` (piezas de la cámara), `planos_conjuntos.py` (conjuntos y árbol) y `chapa_ranurada.py` (chapa ranurada). Leen las cotas de `LibreIncu_Rediseno_Despiece.py`, `fuente_calor.py` y `plantillas_perforacion.py`. Cada plano sale en PDF; las piezas que se cortan tienen además su DXF de corte en `corte/`. Los detalles a otra escala van en otra hoja del mismo plano (H2, H3).

```bash
python3 -I planos/fuentes/todos.py
```

`todos.py` escribe además `SHA256SUMS`, con el SHA-256 de cada PDF y DXF de corte.

| Código | Título | Revisión | PDF |
|---|---|:-:|---|
| LI150-V3-AP | Árbol de planos | R00 | [LI150-V3-AP_arbol.pdf](LI150-V3-AP_arbol.pdf) |
| LI150-V3-00 | Conjunto general | R00 | [LI150-V3-00_conjunto-general.pdf](LI150-V3-00_conjunto-general.pdf) |
| **01 Mueble** | | | |
| LI150-V3-01-00 | Conjunto mueble | R00 | [LI150-V3-01-00_conjunto-mueble.pdf](01-mueble/LI150-V3-01-00_conjunto-mueble.pdf)<br>[LI150-V3-01-00-H2_conjunto-mueble-uniones.pdf](01-mueble/LI150-V3-01-00-H2_conjunto-mueble-uniones.pdf)<br>[LI150-V3-01-00-H3_conjunto-mueble-despiece.pdf](01-mueble/LI150-V3-01-00-H3_conjunto-mueble-despiece.pdf) |
| LI150-V3-01-01 | Lateral del husillo | R00 | [LI150-V3-01-01_lateral-del-husillo.pdf](01-mueble/LI150-V3-01-01_lateral-del-husillo.pdf)<br>[LI150-V3-01-01-H2_lateral-del-husillo-zona-del-husillo.pdf](01-mueble/LI150-V3-01-01-H2_lateral-del-husillo-zona-del-husillo.pdf) |
| LI150-V3-01-02 | Lateral opuesto | R00 | [LI150-V3-01-02_lateral-opuesto.pdf](01-mueble/LI150-V3-01-02_lateral-opuesto.pdf) |
| LI150-V3-01-03 | Tapa superior | R00 | [LI150-V3-01-03_tapa-superior.pdf](01-mueble/LI150-V3-01-03_tapa-superior.pdf) |
| LI150-V3-01-04 | Tapa inferior | R00 | [LI150-V3-01-04_tapa-inferior.pdf](01-mueble/LI150-V3-01-04_tapa-inferior.pdf) |
| LI150-V3-01-05 | Techo (divisor) | R00 | [LI150-V3-01-05_techo-divisor.pdf](01-mueble/LI150-V3-01-05_techo-divisor.pdf) |
| LI150-V3-01-06 | Frente del cajón | R00 | [LI150-V3-01-06_frente-del-cajon.pdf](01-mueble/LI150-V3-01-06_frente-del-cajon.pdf) |
| LI150-V3-01-07 | Fondo | R00 | [LI150-V3-01-07_fondo.pdf](01-mueble/LI150-V3-01-07_fondo.pdf) |
| LI150-V3-01-08 | Perfiles de chapa de los cantos | R00 | [LI150-V3-01-08_perfiles-de-chapa-de-los-cantos.pdf](01-mueble/LI150-V3-01-08_perfiles-de-chapa-de-los-cantos.pdf) |
| **02 Puerta** | | | |
| LI150-V3-02-00 | Conjunto puerta | R00 | [LI150-V3-02-00_conjunto-puerta.pdf](02-puerta/LI150-V3-02-00_conjunto-puerta.pdf) |
| LI150-V3-02-01 | Placa puerta | R00 | [LI150-V3-02-01_placa-puerta.pdf](02-puerta/LI150-V3-02-01_placa-puerta.pdf) |
| LI150-V3-02-02 | Perfil U de la puerta | R00 | [LI150-V3-02-02_perfil-u-de-la-puerta.pdf](02-puerta/LI150-V3-02-02_perfil-u-de-la-puerta.pdf) |
| **03 Bandejas** | | | |
| LI150-V3-03-00 | Conjunto bandeja |  |  |
| LI150-V3-03-01 | Cuna | R00 | [LI150-V3-03-01_cuna.pdf](03-bandejas/LI150-V3-03-01_cuna.pdf)<br>[LI150-V3-03-01-H2_cuna-brazos.pdf](03-bandejas/LI150-V3-03-01-H2_cuna-brazos.pdf) |
| LI150-V3-03-02 | Chapa ranurada de bandeja | R00 | [LI150-V3-03-02_chapa-ranurada-de-bandeja.pdf](03-bandejas/LI150-V3-03-02_chapa-ranurada-de-bandeja.pdf) |
| LI150-V3-03-03 | Malla y cortes de maple |  |  |
| LI150-V3-03-04 | Varilla de vínculo | R00 | [LI150-V3-03-04_varilla-de-vinculo.pdf](03-bandejas/LI150-V3-03-04_varilla-de-vinculo.pdf) |
| LI150-V3-03-05 | Fleje une cunas |  |  |
| LI150-V3-03-06 | Bandeja nacedora (piso) |  |  |
| **04 Rotación** | | | |
| LI150-V3-04-00 | Conjunto rotación | R00 | [LI150-V3-04-00_conjunto-rotacion.pdf](04-rotacion/LI150-V3-04-00_conjunto-rotacion.pdf) |
| LI150-V3-04-01 | Carro | R00 | [LI150-V3-04-01_carro.pdf](04-rotacion/LI150-V3-04-01_carro.pdf) |
| LI150-V3-04-02 | Montaje del motor |  |  |
| LI150-V3-04-03 | Perno del carro, planchuela y tacos de los reed | R00 | [LI150-V3-04-03_perno-planchuela-y-tacos.pdf](04-rotacion/LI150-V3-04-03_perno-planchuela-y-tacos.pdf) |
| **05 Aire** | | | |
| LI150-V3-05-00 | Conjunto aire | R00 | [LI150-V3-05-00_conjunto-aire.pdf](05-aire/LI150-V3-05-00_conjunto-aire.pdf) |
| LI150-V3-05-01 | Chapa soporte del ventilador | R00 | [LI150-V3-05-01_chapa-soporte-del-ventilador.pdf](05-aire/LI150-V3-05-01_chapa-soporte-del-ventilador.pdf) |
| LI150-V3-05-02 | Deflector | R00 | [LI150-V3-05-02_deflector.pdf](05-aire/LI150-V3-05-02_deflector.pdf) |
| **06 Calor y humedad** | | | |
| LI150-V3-06-00 | Conjunto calor y humedad | R00 | [LI150-V3-06-00_conjunto-calor-y-humedad.pdf](06-calor-humedad/LI150-V3-06-00_conjunto-calor-y-humedad.pdf) |
| LI150-V3-06-01 | Soporte de la nacedora | R00 | [LI150-V3-06-01_soporte-de-la-nacedora.pdf](06-calor-humedad/LI150-V3-06-01_soporte-de-la-nacedora.pdf) |
| LI150-V3-06-02 | Perfil L de la budinera | R00 | [LI150-V3-06-02_perfil-l-de-la-budinera.pdf](06-calor-humedad/LI150-V3-06-02_perfil-l-de-la-budinera.pdf) |
| LI150-V3-06-03 | Contraplaca | R00 | [LI150-V3-06-03_contraplaca.pdf](06-calor-humedad/LI150-V3-06-03_contraplaca.pdf) |
| LI150-V3-06-04 | Chapa de impacto del agua | R00 | [LI150-V3-06-04_chapa-de-impacto-del-agua.pdf](06-calor-humedad/LI150-V3-06-04_chapa-de-impacto-del-agua.pdf) |
| LI150-V3-06-05 | Ménsula del aspersor |  |  |
| LI150-V3-06-06 | Caja de bomba y electroválvula |  |  |
| **07 Tablero** | | | |
| LI150-V3-07-00 | Cajón y tablero eléctrico y de control | R00 | [LI150-V3-07-00_cajon-y-tablero.pdf](07-tablero/LI150-V3-07-00_cajon-y-tablero.pdf) |
| LI150-V3-07-01 | Gabinete de la placa Olivia |  |  |

## DXF de corte

`corte/` tiene un DXF por plano de pieza (`LI150-V3-CC-PP_nombre_corte.dxf`), para CNC, láser o plegadora: solo la pieza a 1:1, con el origen en la esquina de referencia del plano, sin rótulo ni notas. Los escribe `fuentes/dxf_corte.py` con las mismas cotas y marcas que los planos. Son los únicos DXF de los planos: los planos de conjunto y las hojas de detalle van solo en PDF.

| Capa | Contenido |
|---|---|
| `CORTE` | Contorno y aberturas que se cortan |
| `PLEGADO`, `TORSION` | Líneas de plegado y de torsión (chapas) |
| `PASANTE_Dd` | Agujero pasante de diámetro d (`D4_5` = Ø4,5) |
| `AGUJERO_Dd_Pp` | Agujero ciego de diámetro d y profundidad p en la cara dibujada |
| `INFERIOR_Dd_Pp` | Lo mismo en la cara opuesta |
| `AVELLANADO_Dd` | Diámetro del avellanado |
| `CANTO_Dd_Pp` | Agujero en un canto: eje y bordes del agujero, desde el canto hacia adentro y del largo de su profundidad |
| `MARCA` | Centro de una pieza que se marca con ella (finales de carrera, reed, bisagras, gancho) |
| `COTAS` | Cotas: totales y coordenadas desde los cantos de referencia |
| `TEXTO` | Nombre de la pieza y marcas de los agujeros |

La chapa ranurada (03-02) toma el contorno de `fuentes/chapa_ranurada.py`, que además escribe el desarrollo sin cotas `../chapa_ranurada_bandeja.dxf` para el despiece y el manual. En FreeCAD, los números de las cotas aparecen con *Importar textos y cotas* activado en las preferencias de DXF.

Las plantillas de perforación (`LI150-V3-P-01` a `P-06`) están en `../plantillas/`.
