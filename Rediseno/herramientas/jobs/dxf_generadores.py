"""Escribe los DXF del deflector y la contraplaca con los generadores, sin reconstruir el FCStd.

Variables: RED (carpeta Rediseno), OUT (carpeta de salida), LOG.
"""
import importlib
import json
import sys

sys.path.insert(0, RED)
import fuente_calor
import LibreIncu_Rediseno_Despiece as gen
importlib.reload(fuente_calor)
importlib.reload(gen)
paths = [gen.export_deflector_dxf(OUT + '/Deflector_Aire.dxf')] + fuente_calor.export_dxf(OUT)
open(LOG, 'w').write(json.dumps(paths))
