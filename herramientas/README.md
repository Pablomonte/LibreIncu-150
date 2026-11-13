# Herramientas

## Bridge MCP de FreeCAD

`fc_bridge.py` maneja FreeCAD a través del bridge de MCP-FreeCad (XML-RPC, puerto 9875). Ver `python3 fc_bridge.py --help`.

| Comando | Uso |
|---|---|
| `launch` | Abre FreeCAD con interfaz y el bridge, y espera el ping. |
| `ping` | Comprueba si el bridge responde. No necesita token. |
| `exec script.py VAR=valor` | Código corto. La respuesta se corta a los 30 s. |
| `job script.py VAR=valor --timeout N` | Código largo: corre dentro de FreeCAD con un QTimer y el cliente espera un archivo de fin. |

Reglas para los scripts:
- Ven `App`, `Gui`, `FreeCAD` y `FreeCADGui`; cada `VAR=valor` llega como texto.
- En `job`, lo que imprimen no vuelve al cliente: escribir resultados a un archivo (variable `LOG`).
- No llamar a `sys.exit()` ni cerrar la ventana principal: se cierra FreeCAD y con él el bridge.
- Abrir el FCStd sin guardarlo y cerrarlo al terminar.

## Regenerar los dibujos del manual v3

Desde `Rediseno/`, con el manual en `M=/home/pablo/repos/LibreIncu-150-manual` y `B=herramientas/fc_bridge.py`:

```bash
python3 $B launch
# 1. Congelar la fuente
cp LibreIncu_Rediseno_Despiece.FCStd $M/fuentes/
# 2. Test del exportador (obligatorio si se tocó scripts/export_manual.py)
python3 $B job herramientas/jobs/test_exportador.py SCRIPTS=$M/scripts LOG=/tmp/test.log && tail -1 /tmp/test.log
# 3. STEP y manifiesto
python3 $B job herramientas/jobs/exportar_step.py SCRIPTS=$M/scripts SRC=$M/fuentes/LibreIncu_Rediseno_Despiece.FCStd \
    OUT=$M/docs/cad MANIFEST=$M/fuentes/cad-exportacion.json LOG=/tmp/export.log --timeout 900
# 4. Capturas (necesita la interfaz)
python3 $B job herramientas/jobs/capturas.py SRC=$M/fuentes/LibreIncu_Rediseno_Despiece.FCStd \
    OUT=$M/docs/img/cad MACRO=$M/scripts/render_manual.FCMacro --timeout 900
# 5. DXF de los generadores: comparar con los versionados y copiarlos al manual
python3 $B job herramientas/jobs/dxf_generadores.py RED=$PWD OUT=/tmp/dxf LOG=/tmp/dxf.log
cmp /tmp/dxf/Deflector_Aire.dxf Deflector_Aire.dxf; cmp /tmp/dxf/contraplaca_desarrollo.dxf fuente_calor/contraplaca_desarrollo.dxf
cp Deflector_Aire.dxf fuente_calor/contraplaca_desarrollo.dxf carro_portatuercas_corredera-Body.dxf chapa_ranurada_bandeja.dxf $M/docs/cad/
# 6. Visor del volteo (plantilla animacion_plantilla.html) y copia al manual
python3 $B job herramientas/jobs/animacion.py RED=$PWD OUT=$PWD/animacion/rotacion_bandejas.html LOG=/tmp/anim.log
cp animacion/rotacion_bandejas.html $M/docs/animacion/
# 7. En el manual: desarrollos acotados (matplotlib), sitio y PDF (markdown, pymdown-extensions, pyyaml, pillow, LibreOffice)
cd $M && python scripts/render_desarrollos.py && mkdocs build --strict && python docs/build_doc.py
```

Las exportaciones del conjunto tardan unos 36 s y las capturas unos 10 s.

## Problemas conocidos

- **Límites que no coinciden al reimportar el STEP.** En un FCStd guardado desde la interfaz, `Shape.BoundBox` sale de la malla de visualización (un eje Ø8 da 7,94 mm). `export_manual.py` compara con `optimalBoundingBox(False, False)`. Para revisar pieza por pieza: `jobs/diag_step.py`.
- **Volumen distinto al reimportar.** Las caras B-spline (el loft de la budinera) se integran distinto: −2,7 de 97.540 mm³ aunque la intersección con el original da el volumen completo. El exportador usa una tolerancia relativa de 1e-4.
- **Capturas.** `fitAll` también encuadra las piezas ocultas, los cambios de vista animados no terminan antes de guardar y la ventana no pasa de la altura de la pantalla (1080 px). El macro encuadra solo lo visible, desactiva la animación y guarda con la proporción real del visor.
- **Python con `-I`.** Correr los scripts auxiliares con `python -I` cuando haya archivos con nombres de módulos estándar en la carpeta (un `inspect.py` rompió matplotlib).
