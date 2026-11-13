"""Regenera el visor HTML del volteo desde el FCStd guardado del despiece, sin reconstruirlo.

Variables: RED (carpeta Rediseno), OUT (HTML de salida), LOG.
"""
import importlib
import json
import sys

sys.path.insert(0, RED)
import LibreIncu_Rediseno_Despiece  # noqa: F401  (lo importa animacion_exportar)
import animacion_exportar
importlib.reload(animacion_exportar)

doc = App.openDocument(RED + '/LibreIncu_Rediseno_Despiece.FCStd', True)
try:
    animacion_exportar.HTML_PATH = OUT
    info = animacion_exportar.exportar(doc)
finally:
    App.closeDocument(doc.Name)
open(LOG, 'w').write(json.dumps({'html': info['html'], 'bytes': info['bytes'], 'kin': info['kin']}, ensure_ascii=False))
