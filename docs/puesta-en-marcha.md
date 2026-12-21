---
icon: material/power
---

# Puesta en marcha

!!! note "En preparación"
    Los valores esperados y las tolerancias de cada control se completan con la checklist de conformidad de la v3.

## Controles sin tensión

- [ ] Continuidad de tierra a la carcasa, la budinera y la contraplaca.
- [ ] Fusible térmico cerrado: continuidad en serie con la resistencia.
- [ ] Disyuntor diferencial y térmicas en su lugar y rotulados.
- [ ] Bandejas giran a mano en todo su recorrido sin tocar el deflector.

## Primer encendido

- [ ] Encender con el disyuntor y verificar la alimentación de 12 V y 5 V.
- [ ] Verificar la lectura del BME280.

## Rotación

- [ ] Con giro a la derecha (GPIO 2, IN1) el carro va hacia el final de carrera A, el de arriba. Si va hacia el B, invertir OUT1 y OUT2 en el L298N.
- [ ] Recorrido completo entre los dos sensores reed.
- [ ] Cada final de carrera corta el motor al pisarlo con la mano.

## Humidificación

- [ ] Al encender el equipo, la bomba no arranca sola.
- [ ] Con «Activar bomba de agua» en la app, la bomba funciona un segundo y la electroválvula abre.
- [ ] Mientras se aprieta el pulsador de purga, la bomba funciona y la electroválvula abre; al soltarlo, se detienen.
- [ ] Al detenerse la bomba, la boquilla no gotea.

## Ensayo térmico

- [ ] Ensayo de 7 puntos con la cámara vacía, a 37,5 °C.
