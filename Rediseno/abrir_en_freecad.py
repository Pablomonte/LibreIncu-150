"""Genera el despiece v3 en FreeCAD con interfaz y lo muestra.

Uso, desde la carpeta Rediseno:
    FreeCAD abrir_en_freecad.py
o en la consola Python de FreeCAD:
    exec(open("/ruta/a/Rediseno/abrir_en_freecad.py").read())

Guarda LibreIncu_Rediseno_Despiece.FCStd (con colores), el STEP y los DXF, y
exporta la animación del volteo a animacion/rotacion_bandejas.html (también sin
interfaz: los colores de la animación salen de animacion_exportar.PALETTE).
"""

import os
import sys

import FreeCAD as App
import FreeCADGui as Gui

BASE_DIR = "/home/pablo/repos/2Incubadora/Rediseno"
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
os.chdir(BASE_DIR)

import LibreIncu_Rediseno_Despiece as gen  # noqa: E402
import animacion_exportar  # noqa: E402

doc = gen.build()
Gui.activeDocument().activeView().viewIsometric()
Gui.SendMsgToActiveView("ViewFit")
animacion_exportar.exportar(doc)
