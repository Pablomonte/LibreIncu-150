"""Interferencias del despiece guardado y roce de las bandejas al girar.

1. Volumen común entre cada par de piezas (descarta pares que solo se tocan).
2. Bandeja inferior contra el deflector, girada de -GIRO a +GIRO y en detalle
   entre 10° y 12° hacia los dos lados: volumen común y distancia mínima.
3. Las tres bandejas contra mueble, ventilador, deflector, fuente de calor,
   reed y finales de carrera, en todo el giro.

Variables: SRC (FCStd), LOG (JSON), RED (carpeta Rediseno; por omisión la del FCStd),
GIRO (opcional, grados; 35 por omisión).
"""
import itertools
import json
import os
import sys

import FreeCAD as App

TOL = 1e-3  # mm3: debajo es contacto
giro = float(globals().get('GIRO', '35'))
red = globals().get('RED', os.path.dirname(os.path.abspath(SRC)))
if red not in sys.path:
    sys.path.insert(0, red)

for _doc in list(App.listDocuments().values()):
    App.closeDocument(_doc.Name)
doc = App.openDocument(SRC)
try:
    root = doc.getObject('despiece_libreincu')
    group_of = {}
    for comp in root.Group:
        stack = [comp]
        while stack:
            o = stack.pop()
            if o.TypeId == 'Part::Feature':
                group_of[o.Name] = comp.Name
            else:
                stack.extend(getattr(o, 'Group', []))
    pieces = []
    for o in doc.Objects:
        if o.TypeId == 'Part::Feature' and not o.Shape.isNull():
            shape = o.Shape.copy()
            shape.Placement = o.getGlobalPlacement().multiply(o.Placement.inverse()).multiply(shape.Placement)
            pieces.append((o.Name, group_of.get(o.Name, ''), shape, shape.optimalBoundingBox(False, False)))

    def boxes_touch(a, b, eps=1e-6):
        return (a.XMin < b.XMax - eps and b.XMin < a.XMax - eps and a.YMin < b.YMax - eps
                and b.YMin < a.YMax - eps and a.ZMin < b.ZMax - eps and b.ZMin < a.ZMax - eps)

    clashes = []
    for (na, ga, sa, ba), (nb, gb, sb, bb) in itertools.combinations(pieces, 2):
        if not boxes_touch(ba, bb):
            continue
        vol = sa.common(sb).Volume
        if vol > TOL:
            clashes.append({'a': na, 'b': nb, 'grupo_a': ga, 'grupo_b': gb, 'volumen_mm3': round(vol, 3)})

    import LibreIncu_Rediseno_Despiece as gen

    def tray_parts(n):
        names = ('eje_bandeja_%d' % n, 'bandeja_%d' % n, 'cuna_brazo_bandeja_%d' % n)
        return [p for p in pieces if p[1] in names]

    def rotated(parts, n, angle):
        axis_z = gen.AXIS_ZS[n - 1]
        out = []
        for name, group, shape, _ in parts:
            s = shape.copy()
            s.rotate(App.Vector(0, gen.PIVOT_Y, axis_z), App.Vector(1, 0, 0), angle)
            out.append((name, s))
        return out

    deflector = [p for p in pieces if p[1] == 'deflector_inferior_bandejas_0p5mm']
    angles = sorted(set([round(a * 0.5, 1) for a in range(int(-2 * giro), int(2 * giro) + 1)]
                        + [round(s * (10 + k * 0.1), 1) for s in (1, -1) for k in range(21)]))
    rub = []
    t1 = tray_parts(1)
    for a in angles:
        worst, dmin, who = 0.0, 1e9, None
        for name, s in rotated(t1, 1, a):
            for dname, _, ds, _ in deflector:
                vol = s.common(ds).Volume
                d = s.distToShape(ds)[0]
                if vol > worst:
                    worst = vol
                if d < dmin:
                    dmin, who = d, (name, dname)
        rub.append({'angulo': a, 'volumen_mm3': round(worst, 3), 'distancia_mm': round(dmin, 3), 'piezas': who})

    static_groups = {'mueble', 'plenum_superior_ventilador', 'deflector_inferior_bandejas_0p5mm', 'fuente_calor',
                     'dos_reed', 'dos_finales_de_carrera'}
    static = [p for p in pieces if p[1] in static_groups]
    sweep = []
    for n in (1, 2, 3):
        parts = tray_parts(n)
        for a in [round(x * 1.0, 1) for x in range(int(-giro), int(giro) + 1)]:
            for name, s in rotated(parts, n, a):
                sb = s.BoundBox
                for sname, sgroup, ss, sbb in static:
                    if not boxes_touch(sb, sbb):
                        continue
                    vol = s.common(ss).Volume
                    if vol > TOL:
                        sweep.append({'bandeja': n, 'angulo': a, 'pieza': name, 'contra': sname,
                                      'volumen_mm3': round(vol, 3)})
finally:
    App.closeDocument(doc.Name)
open(LOG, 'w').write(json.dumps({'piezas': len(pieces), 'interferencias': clashes, 'roce_bandeja1_deflector': rub,
                                 'barrido_bandejas': sweep}, ensure_ascii=False, indent=1))
