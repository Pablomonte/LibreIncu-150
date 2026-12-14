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
| Placa Olivia Control | ESP32 con WiFi; salida TRIAC para la resistencia de 200 W a 220 V CA; comunicación I2C con el BME280; entradas para los sensores de posición de las bandejas y salidas para el puente H. |
| Puente H L298N | Canal A: motor de rotación. Canal B: bomba y electroválvula del humidificador, en un solo sentido. |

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

## Puente H L298N

Un solo módulo L298N acciona el motor de rotación por el canal A y la bomba y la electroválvula del humidificador por el canal B, este en un solo sentido. Va atornillado a la caja del tablero por sus 4 agujeros, sobre separadores de 5 mm para que las soldaduras no apoyen en la caja.

![Módulo puente H L298N con la alimentación, las salidas del motor de rotación y las entradas ENA, IN1 e IN2 rotuladas](img/manual/modulo-puente-h.png){ width=380 }

*Figura 21. Módulo L298N. Seguir los rótulos impresos en el módulo: OUT1 y OUT2 son el canal A; OUT3 y OUT4, el canal B.*

| Borne del L298N | Conexión |
|---|---|
| 12V | +12 V de la fuente |
| GND | GND de la fuente; también el GND de J9 y de J6 |
| 5V | Sin conectar. El jumper del regulador de 5 V queda puesto: el módulo toma su alimentación lógica de los 12 V. |
| OUT1 y OUT2 | Motor de rotación |
| OUT3 | Bomba (+) y un terminal de la electroválvula |
| OUT4 | Bomba (−) y el otro terminal de la electroválvula |

Usar cable de 0,75 mm² o más en los bornes de potencia.

### Canal A: motor de rotación

**Conector J9 — Motor A.** Retirar el jumper que normalmente puentea **ENA**: el motor se habilita con GPIO 13.

![Conector J9 rotulado con GND y GPIO 2, 15 y 13](img/manual/j9-puente-h.png){ width=160 }

*Figura 22. Señales de J9; los asteriscos indican la interrupción mediante finales de carrera.*

| Señal de J9 | Conexión al L298N |
|---|---|
| GND | GND |
| GPIO 2 | IN1 (giro a la derecha), pasando por el final de carrera A |
| GPIO 15 | IN2 (giro a la izquierda), pasando por el final de carrera B |
| GPIO 13 | ENA |

### Canal B: bomba y electroválvula

**Conector J6.** **Hum/GPIO 17** se pone en alto mientras la bomba debe funcionar (`HUMID_ON = 1` en `src/embedded/libs/credentials.lua`).

<div style="display:flex; justify-content:center; align-items:flex-start; gap:12px; flex-wrap:wrap;">
  <img src="img/manual/j6-humidificador.png" alt="Conector J6 rotulado con VCC de 3,3 V, Hum/GPIO 17 y GND" style="width:30%; height:auto;">
  <img src="img/manual/conexion-bomba.png" alt="Esquema de cableado: Hum/GPIO 17 de J6 a IN3 del L298N, resistencia de 10 kΩ entre IN3 e IN4, IN4 y GND de J6 al GND del módulo, ENB con jumper, la fuente de 12 V a 12V y GND, y la bomba y la electroválvula en paralelo en OUT3 y OUT4" style="width:50%; height:auto;">
</div>

*Figuras 23 y 24. J6 y cableado del canal B.*

| Señal de J6 | PinOut ESP32 | Conexión al L298N |
|---|---|---|
| VCC | 3,3 V | Sin conectar |
| Hum | GPIO 17 | IN3 |
| GND | GND | GND |

- **IN4** va a GND y fija el sentido: con GPIO 17 en alto, OUT3 queda a 12 V y OUT4 a GND.
- El jumper de **ENB** queda puesto: el canal B está siempre habilitado y lo comanda solo IN3.
- Una **resistencia de 10 kΩ entre IN3 e IN4** (es decir, entre IN3 y GND) mantiene la bomba apagada mientras arranca el ESP32 o si se desconecta el cable de señal. IN3 e IN4 son pines vecinos de la tira del módulo.

La electroválvula va en paralelo con la bomba: abre solo mientras la bomba funciona y evita el goteo de la boquilla.

!!! warning "Corriente del canal B"
    El L298N entrega hasta 2 A por canal y en el puente caen entre 2 y 3 V, así que la bomba y la electroválvula reciben entre 9 y 10 V. Antes del primer uso, medir la corriente de la bomba y la electroválvula juntas: tiene que quedar por debajo de 2 A, y la electroválvula tiene que abrir con la bomba en marcha.

## Sensores reed

| Entrada | PinOut ESP32 | Sensor |
|---|---|---|
| Input4 | GPIO 35 | Reed A: posición superior |
| Input3 | GPIO 34 | Reed B: posición inferior |

![Sensores reed A y B del mecanismo real](img/manual/sensores-reed.png){ width=280 }

*Figura 25. Sensores magnéticos de posición superior e inferior.*

## Finales de carrera

Los finales de carrera V-156-1C25 interrumpen las señales de mando del canal A del L298N:

- **Final de carrera A, superior:** interrumpe el cable entre Motor A de Olivia, **GPIO 2**, y **IN1** del L298N. Corta el giro a la derecha.
- **Final de carrera B, inferior:** interrumpe el cable entre Motor A de Olivia, **GPIO 15**, y **IN2** del L298N. Corta el giro a la izquierda.
