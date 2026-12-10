"""Diagnóstico: exporta cada pieza a STEP y lista las que cambian volumen o límites al reimportar.

Variables: SCRIPTS (scripts/ del manual, para world_shape), SRC (FCStd), LOG.
Compara con BoundBox y con optimalBoundingBox para separar errores reales de cajas aproximadas.
"""
import json
import os
import sys
import tempfile
from pathlib import Path

import Part

sys.path.insert(0, SCRIPTS)
import export_manual

doc = App.openDocument(SRC)
rows, tmp = [], tempfile.mkdtemp()
try:
    for obj in [o for o in doc.Objects if o.TypeId == 'Part::Feature']:
        shape = export_manual.world_shape(obj)
        export_doc = App.newDocument('Diag')
        copy = export_doc.addObject('Part::Feature', obj.Name)
        copy.Shape = shape
        export_doc.recompute()
        path = os.path.join(tmp, obj.Name + '.step')
        Part.export([copy], path)
        App.closeDocument(export_doc.Name)
        imported = Part.read(path)
        dvol = imported.Volume - shape.Volume
        dbox = max(abs(a - b) for a, b in zip(
            [shape.BoundBox.XMin, shape.BoundBox.YMin, shape.BoundBox.ZMin, shape.BoundBox.XMax, shape.BoundBox.YMax, shape.BoundBox.ZMax],
            [imported.BoundBox.XMin, imported.BoundBox.YMin, imported.BoundBox.ZMin, imported.BoundBox.XMax, imported.BoundBox.YMax, imported.BoundBox.ZMax]))
        ob, oi = shape.optimalBoundingBox(False, False), imported.optimalBoundingBox(False, False)
        dopt = max(abs(a - b) for a, b in zip(
            [ob.XMin, ob.YMin, ob.ZMin, ob.XMax, ob.YMax, ob.ZMax], [oi.XMin, oi.YMin, oi.ZMin, oi.XMax, oi.YMax, oi.ZMax]))
        if abs(dvol) > max(1e-3, abs(shape.Volume) * 1e-8) or dbox > 1e-5 or dopt > 1e-5:
            rows.append({'objeto': obj.Name, 'dvol_mm3': dvol, 'dlim_boundbox': dbox, 'dlim_optimo': dopt})
finally:
    App.closeDocument(doc.Name)
Path(LOG).write_text(json.dumps(rows, ensure_ascii=False, indent=1))
