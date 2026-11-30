---
icon: material/flash-outline
---

# Instalación eléctrica

Trabajar siempre sin tensión. El equipo se conecta a la red recién en la [puesta en marcha](puesta-en-marcha.md).

Todas las conexiones de este capítulo están juntas en el [esquema eléctrico](anexos.md#esquema-electrico) de los anexos.

## Tablero

El tablero eléctrico y de control va en el cajón superior del mueble, arriba del techo de la cámara: 464 × 482 × 112 mm libres. Se accede levantando la tapa superior; la puerta no lo cubre. En el cajón van también el motor de rotación y la caja estanca de la bomba y la electroválvula. Los cables de la cámara suben al cajón por el pase de Ø25 mm del techo y el cable de alimentación entra por un pase de Ø14 mm del fondo. Los cables entran a la caja del tablero por prensacables PG13,5 en su cara trasera.

![Tablero eléctrico del equipo real con protecciones, fuente, placa y módulos](img/manual/tablero-electrico.jpg){ width=500 }

*Figura 17. Tablero eléctrico del equipo.*

| Componente | Descripción |
|---|---|
| Protecciones | Disyuntor diferencial e interruptores termomagnéticos. |
| Alimentación | Fuente de 220 V CA a 12 V CC. |
| Placa Olivia Control | ESP32 con WiFi; salida TRIAC para la resistencia de 200 W a 220 V CA; comunicación I2C con el BME280; entradas para los sensores de posición de las bandejas y salidas para los dos puentes H. |
| Puente H L298N | Control del motor de rotación. |
| Puente H BTS7960 (módulo IBT-2) | Control de la bomba y la electroválvula del humidificador. |

![Placa Olivia y conexiones de potencia rotuladas en la fuente original](img/manual/placa-olivia-potencia.png){ width=440 }

*Figura 18. Placa Olivia Control V2.*

## Placa Olivia

Montar la placa Olivia Control en el gabinete acoplado al tablero eléctrico, respetando la ubicación de las ranuras y los orificios para el cableado.

## Resistencia

La salida TRIAC **OUT_B** de la placa (**GPIO 14**) alimenta la resistencia de 200 W.

- El fusible térmico KSD301 va **en serie** con la resistencia, en la misma budinera. Corta a 175 °C sin depender del firmware.
- La resistencia se conecta con un conector interlock macho a una toma de chasis en la carcasa, para poder sacar la budinera.
- Conectar a tierra la budinera y la contraplaca.

## Sensor BME280

**Conector J11 — I2C.**

<div style="display:flex; justify-content:center; align-items:flex-start; gap:12px; flex-wrap:wrap;">
  <img src="img/manual/j11-bme280.png" alt="Conector J11 de Olivia con SDA, SCL, VCC y GND rotulados" style="width:30%; height:auto;">
  <img src="img/manual/sensor-bme280.png" alt="Sensor BME280 con los terminales VIN, GND, SCL y SDA visibles" style="width:30%; height:auto;">
</div>

*Figuras 19 y 20. J11 y sensor BME280.*

| Señal de J11 | PinOut ESP32|
|---|---|
| SDA | GPIO 32 |
| SCL | GPIO 33 |
| VCC | 3,3 V |
| GND | GND |

## Puente H de la bomba

La bomba y la electroválvula del humidificador se accionan con el puente H BTS7960 (módulo IBT-2), usado en un solo sentido. **Hum/GPIO 17** se pone en alto mientras la bomba debe funcionar.

**Conector J6.**

<div style="display:flex; justify-content:center; align-items:flex-start; gap:12px; flex-wrap:wrap;">
  <img src="img/manual/j6-humidificador.png" alt="Conector J6 rotulado con VCC de 3,3 V, Hum/GPIO 17 y GND" style="width:30%; height:auto;">
  <img src="img/manual/modulo-ibt2.png" alt="Esquema del módulo IBT-2 con los bornes B+, B−, M+ y M− y la tira de pines RPWM, LPWM, R_EN, L_EN, R_IS, L_IS, VCC y GND, con la conexión de cada pin a J6" style="width:34%; height:auto;">
  <img src="img/manual/conexion-bomba.png" alt="Esquema de cableado: J6 de Olivia y una resistencia de 10 kΩ al IBT-2, la fuente de 12 V a B+ y B−, y la bomba y la electroválvula en paralelo en M+ y M−" style="width:34%; height:auto;">
</div>

*Figuras 21–23. J6, módulo IBT-2 y cableado de la bomba. Seguir los rótulos impresos en el módulo.*

| Señal de J6 | PinOut ESP32 | Conexión al IBT-2 |
|---|---|---|
| VCC | 3,3 V | VCC, R_EN y L_EN |
| Hum | GPIO 17 | RPWM |
| GND | GND | GND y LPWM |

- **R_EN y L_EN** van los dos a 3,3 V: si uno queda suelto, la bomba no arranca.
- **LPWM** a GND fija el sentido: con GPIO 17 en alto, M+ queda a 12 V y M− a GND.
- Una **resistencia de 10 kΩ entre RPWM y GND** mantiene la bomba apagada mientras arranca el ESP32 o si se desconecta el cable de señal.
- **R_IS y L_IS** quedan sin conectar.

| Borne del IBT-2 | Conexión |
|---|---|
| B+ | +12 V de la fuente |
| B− | GND de la fuente |
| M+ | Bomba (+) y un terminal de la electroválvula |
| M− | Bomba (−) y el otro terminal de la electroválvula |

La electroválvula va en paralelo con la bomba: abre solo mientras la bomba funciona y evita el goteo de la boquilla. Usar cable de 0,75 mm² o más en los bornes de potencia.

## Puente H de rotación

**Conector J9 — Motor A.** Retirar el jumper que normalmente puentea **ENA** en el módulo L298N.

<div style="display:flex; justify-content:center; align-items:flex-start; gap:12px; flex-wrap:wrap;">
  <img src="img/manual/j9-puente-h.png" alt="Conector J9 rotulado con GND y GPIO 2, 15 y 13" style="width:25%; height:auto;">
  <img src="img/manual/modulo-puente-h.png" alt="Módulo puente H con alimentación, entradas IN1 e IN2 y ENA rotuladas" style="width:50%; height:auto;">
</div>

*Figuras 24 y 25. Señales de J9 y conexiones rotuladas del puente H; los asteriscos indican la interrupción mediante finales de carrera.*

| Señal de J9 | Conexión al puente H |
|---|---|
| GND | GND |
| GPIO 2 | IN1 (giro a la derecha), pasando por el final de carrera A |
| GPIO 15 | IN2 (giro a la izquierda), pasando por el final de carrera B |
| GPIO 13 | ENA |

## Sensores reed

| Entrada | PinOut ESP32 | Sensor |
|---|---|---|
| Input4 | GPIO 35 | Reed A: posición superior |
| Input3 | GPIO 34 | Reed B: posición inferior |

![Sensores reed A y B del mecanismo real](img/manual/sensores-reed.png){ width=280 }

*Figura 26. Sensores magnéticos de posición superior e inferior.*

## Finales de carrera

Los finales de carrera V-156-1C25 interrumpen las señales de mando del puente H:

- **Final de carrera A, superior:** interrumpe el cable entre Motor A de Olivia, **GPIO 2**, y **IN1** del puente H. Corta el giro a la derecha.
- **Final de carrera B, inferior:** interrumpe el cable entre Motor A de Olivia, **GPIO 15**, y **IN2** del puente H. Corta el giro a la izquierda.
