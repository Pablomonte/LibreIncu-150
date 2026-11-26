"""Regenera LibreIncu_Rediseno_Despiece.FCStd, el STEP preciso y Deflector_Aire.dxf.

Cierra los documentos abiertos, recarga los generadores y llama a build().
Variables: RED (carpeta Rediseno), LOG.
"""
import importlib
import json
import sys

for _doc in list(App.listDocuments().values()):
    App.closeDocument(_doc.Name)
sys.path.insert(0, RED)
import fuente_calor
import LibreIncu_Rediseno_Despiece as gen
importlib.reload(fuente_calor)
importlib.reload(gen)

doc = gen.build()
try:
    root = doc.getObject('despiece_libreincu')
    info = {
        'fcstd': gen.FCSTD_PATH,
        'subconjuntos': root.Subconjuntos,
        'piezas': root.PiezasFragmentadas,
        'mueble': root.DimensionesMueble,
        'componentes': {c.Name: len(c.Group) for c in root.Group if c.TypeId == 'App::Part'},
    }
finally:
    App.closeDocument(doc.Name)
open(LOG, 'w').write(json.dumps(info, ensure_ascii=False, indent=1))
