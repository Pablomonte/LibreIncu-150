"""Fuente de calor de LibreIncu v3: budinera colgada de dos perfiles L, resistencia debajo.

* Dos soportes de la bandeja nacedora, perfil L 20x20x3,2 contra los laterales de
  la cámara (el ítem 2 de ALT-INC001-02-00, plano 02-02, partido en dos), con el
  ala horizontal a 55 mm del piso.
* Dos perfiles L de 20x20 a lo ancho de la cámara apoyan en esos soportes, con el
  ala vertical hacia arriba. La budinera se remacha a esa ala y su labio apoya en
  el borde superior.
* La resistencia plana va contra la base de la budinera. La sostiene una
  contraplaca de acero en U con las pestañas hacia arriba, remachadas a los
  costados de la budinera; las pestañas siguen la pared cónica.
* Fusible térmico KSD301 remachado a una punta de la budinera, en serie con la
  resistencia. La budinera recibe aspersión y solo junta goteo.

Coordenadas locales: X = largo de la budinera (ancho de la cámara), Y = ancho,
Z = alto desde el piso de la cámara, origen en el centro de la budinera.
Marcas: [U] dato de Pablo, [P] plano INTI, [Z] catálogo Zettler KSD301A,
[S] supuesto, [E] estimación.
"""

from __future__ import annotations

import math
import os

import FreeCAD as App
import Part

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "fuente_calor")

# Posición en la cámara ------------------------------------------------------
CHAMBER_WIDTH = 464.0  # [U] caras interiores de los laterales en X = 0 y X = CHAMBER_WIDTH
MODULE_X = CHAMBER_WIDTH / 2
MODULE_Y = 115.0  # [E] centro de la budinera desde el fondo (plano ALT-INC001-00)

# Soportes de la bandeja nacedora [U][P] -------------------------------------
NURSERY_TOP_Z = 55.0  # [U] cara superior del ala horizontal, desde el piso
NURSERY_LEG = 20.0  # [P] ALT-INC001-02-02
NURSERY_T = 3.2  # [P]
NURSERY_Y = (40.0, 460.0)  # [S] desde el fondo; 420 de largo como el plano

# Perfiles L de la budinera [U] ----------------------------------------------
L_LEG = 20.0  # [U]
L_T = 2.0  # [S]
L_END_GAP = 1.0  # [S] juego en cada punta contra el lateral, para sacar la budinera con los perfiles
L_LENGTH = CHAMBER_WIDTH - 2 * L_END_GAP

# Budinera [P] ALT-INC001-12-00 ----------------------------------------------
PAN_TOP_L = 340.0
PAN_TOP_W = 130.0
PAN_H = 62.0  # incluye el labio
PAN_BASE_L = 325.0  # [E] medir la huella
PAN_BASE_W = 115.0  # [E]
PAN_T = 1.0  # [S]
LIP_W = 5.0  # [S] labio del borde
LIP_T = 1.0  # [S]
WATER_LEVEL = 5.0  # [U] goteo acumulado; el nivel no sube

# Resistencia [U] ------------------------------------------------------------
HEATER_L = 180.0
HEATER_W = 65.0
HEATER_T = 4.0  # [S] medir

# Contraplaca de acero en U, pestañas hacia arriba [U] -----------------------
BACK_L = 240.0
BACK_T = 1.5
BACK_FLANGE = 20.0  # alto de la pestaña sobre la cara de la resistencia
BACK_BEND_R = 1.5  # [S]
BACK_K = 0.4  # [S]

# Fusible térmico NC 175 °C: KSD301A con orejas fijas, modelo A313 [Z] --------
# Cara sensora contra la pared de una punta de la budinera; orejas remachadas.
FUSE_CAP_D = 16.0  # [Z] cápsula metálica
FUSE_CAP_H = 3.0  # [S]
FUSE_CAP_PROUD = 0.5  # [S] la cápsula asoma de las orejas; el remache la aprieta contra la pared
FUSE_FLANGE_L = 30.3  # [Z] orejas de punta a punta
FUSE_FLANGE_W = 10.0  # [S] ancho de cada oreja
FUSE_FLANGE_RING_D = 20.0  # [S] anillo alrededor de la cápsula
FUSE_FLANGE_T = 0.8  # [S]
FUSE_HOLE_SPACING = 23.0  # [Z]
FUSE_SLOT = (5.0, 3.4)  # [Z] agujero ovalado, largo x ancho
FUSE_BODY_D = 15.0  # [S] cuerpo de baquelita
FUSE_BODY_BACK = 11.8  # [Z] (A314) de la cara sensora al fondo del cuerpo
FUSE_TOTAL = 20.3  # [Z] de la cara sensora a la punta de los terminales
FUSE_TERMINAL = (6.3, 0.8)  # [Z] faston 6,3
FUSE_TERMINAL_OFFSET = 4.8  # [Z] (A113E) separación desde el eje
FUSE_Z = 35.0  # [S] eje, ~20 mm sobre la base de la budinera
FUSE_SIDE = 1  # [U] punta +X, del lado de la chapa de impacto
RIVET_D = 3.2  # [S] remache pop de aluminio 3,2 x 8
RIVET_HEAD = (6.4, 1.0)  # [S] diámetro y alto de la cabeza
RIVET_BULB = (4.6, 2.5)  # [S] cabeza formada del lado del agua

# Chapa de impacto del agua, plano ALT-INC001-12-02 [P] ----------------------
SPLASH_T = 2.0
SPLASH_BACK = [(-47.5, 40.0), (47.5, 40.0), (105.0, 275.0), (-105.0, 275.0)]
SPLASH_WING = [(47.5, 40.0), (217.5, 0.0), (217.5, 210.0), (115.0, 275.0), (105.0, 275.0)]
SPLASH_INSET = 8.0  # [E] distancia del respaldo a la punta de la base
SPLASH_EDGE_Z = 61.0  # [U] borde inferior del respaldo, como quedó en el dibujo

# Alturas del apilado, desde el piso -----------------------------------------
Z_L = NURSERY_TOP_Z  # base del ala horizontal de los perfiles L
Z_RIM = Z_L + L_LEG  # borde del ala vertical: apoyo del labio
Z_TOP = Z_RIM + LIP_T
Z_PAN = Z_TOP - PAN_H  # base de la budinera
Z_HEATER = Z_PAN - HEATER_T
Z_BACK = Z_HEATER - BACK_T
PAN_BODY_H = PAN_H - LIP_T
PAN_SLOPE_W = (PAN_TOP_W - PAN_BASE_W) / 2 / PAN_BODY_H  # apertura de la pared larga
PAN_SLOPE_L = (PAN_TOP_L - PAN_BASE_L) / 2 / PAN_BODY_H  # apertura de las puntas


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, App.Vector(x0, y0, z0))


def local_x(chamber_x):
    return chamber_x - MODULE_X


def local_y(chamber_y):
    return chamber_y - MODULE_Y


def make_nursery_supports():
    out = []
    y0, y1 = local_y(NURSERY_Y[0]), local_y(NURSERY_Y[1])
    for wall, inward in ((local_x(0.0), 1), (local_x(CHAMBER_WIDTH), -1)):
        far, thick = wall + inward * NURSERY_LEG, wall + inward * NURSERY_T
        horiz = box(min(wall, far), max(wall, far), y0, y1, NURSERY_TOP_Z - NURSERY_T, NURSERY_TOP_Z)
        vert = box(min(wall, thick), max(wall, thick), y0, y1, NURSERY_TOP_Z - NURSERY_LEG, NURSERY_TOP_Z)
        out.append(horiz.fuse(vert).removeSplitter())
    return out


def make_l_profiles():
    """Ala vertical contra la pared de la budinera bajo el labio; ala horizontal hacia afuera."""
    x0, x1 = local_x(L_END_GAP), local_x(L_END_GAP + L_LENGTH)
    out = []
    for side in (-1, 1):
        face = side * PAN_TOP_W / 2
        vert = box(x0, x1, min(face, face + side * L_T), max(face, face + side * L_T), Z_L, Z_RIM)
        horiz = box(x0, x1, min(face, face + side * L_LEG), max(face, face + side * L_LEG), Z_L, Z_L + L_T)
        out.append(vert.fuse(horiz).removeSplitter())
    return out


def pan_loft(base_l, base_w, top_l, top_w, z0, z1):
    wires = []
    for length, width, z in ((base_l, base_w, z0), (top_l, top_w, z1)):
        wires.append(Part.makePolygon([
            App.Vector(sx * length / 2, sy * width / 2, z)
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]))
    return Part.makeLoft(wires, True, True)


def pan_size_at(height):
    f = height / PAN_BODY_H
    return (PAN_BASE_L + (PAN_TOP_L - PAN_BASE_L) * f,
            PAN_BASE_W + (PAN_TOP_W - PAN_BASE_W) * f)


def make_pan():
    outer = pan_loft(PAN_BASE_L, PAN_BASE_W, PAN_TOP_L, PAN_TOP_W, Z_PAN, Z_RIM)
    l0, w0 = pan_size_at(PAN_T)
    inner = pan_loft(l0 - 2 * PAN_T, w0 - 2 * PAN_T,
                     PAN_TOP_L - 2 * PAN_T, PAN_TOP_W - 2 * PAN_T, Z_PAN + PAN_T, Z_RIM)
    lip = box(-(PAN_TOP_L / 2 + LIP_W), PAN_TOP_L / 2 + LIP_W,
              -(PAN_TOP_W / 2 + LIP_W), PAN_TOP_W / 2 + LIP_W, Z_RIM, Z_TOP)
    lip = lip.cut(box(-(PAN_TOP_L / 2 - PAN_T), PAN_TOP_L / 2 - PAN_T,
                      -(PAN_TOP_W / 2 - PAN_T), PAN_TOP_W / 2 - PAN_T, Z_RIM, Z_TOP))
    return outer.cut(inner).fuse(lip).removeSplitter()


def make_water():
    l0, w0 = pan_size_at(PAN_T)
    l1, w1 = pan_size_at(WATER_LEVEL)
    return pan_loft(l0 - 2 * PAN_T, w0 - 2 * PAN_T, l1 - 2 * PAN_T, w1 - 2 * PAN_T,
                    Z_PAN + PAN_T, Z_PAN + WATER_LEVEL)


def make_heater():
    return box(-HEATER_L / 2, HEATER_L / 2, -HEATER_W / 2, HEATER_W / 2, Z_HEATER, Z_PAN)


def backplate_rise():
    return Z_HEATER + BACK_FLANGE - Z_PAN  # alto de la pestaña por encima de la base


def make_backplate():
    """Alma bajo la resistencia; pestañas que suben pegadas a la pared cónica de la budinera."""
    half = PAN_BASE_W / 2
    rise = backplate_rise()
    web = box(-BACK_L / 2, BACK_L / 2, -half - BACK_T, half + BACK_T, Z_BACK, Z_HEATER)
    for side in (-1, 1):
        pts = [(half, Z_BACK), (half + BACK_T, Z_BACK), (half + BACK_T, Z_PAN),
               (half + BACK_T + PAN_SLOPE_W * rise, Z_PAN + rise), (half + PAN_SLOPE_W * rise, Z_PAN + rise),
               (half, Z_PAN)]
        poly = [App.Vector(-BACK_L / 2, side * y, z) for y, z in pts]
        web = web.fuse(Part.Face(Part.makePolygon(poly + [poly[0]])).extrude(App.Vector(BACK_L, 0, 0)))
    return web.removeSplitter()


def _to_pan_end(shape):
    """Pasa del marco del fusible (t = +X hacia afuera de la pared, orejas en Y) a la punta de la budinera."""
    x_wall = FUSE_SIDE * (PAN_BASE_L / 2 + PAN_SLOPE_L * (FUSE_Z - Z_PAN))
    if FUSE_SIDE < 0:
        shape.rotate(App.Vector(), App.Vector(0, 0, 1), 180)
    # la pared se abre hacia arriba: la normal hacia afuera apunta levemente hacia abajo
    shape.rotate(App.Vector(), App.Vector(0, 1, 0), FUSE_SIDE * math.degrees(math.atan(PAN_SLOPE_L)))
    shape.translate(App.Vector(x_wall, 0, FUSE_Z))
    return shape


def _x_cyl(diameter, t0, t1, y=0.0, z=0.0):
    return Part.makeCylinder(diameter / 2, t1 - t0, App.Vector(t0, y, z), App.Vector(1, 0, 0))


def make_thermal_fuse():
    """KSD301A A313: cápsula, orejas con agujeros ovalados, cuerpo y dos faston."""
    flange_t0 = FUSE_CAP_PROUD
    flange_t1 = flange_t0 + FUSE_FLANGE_T
    half = FUSE_FLANGE_L / 2 - FUSE_FLANGE_W / 2
    flange = Part.makeBox(FUSE_FLANGE_T, 2 * half, FUSE_FLANGE_W,
                          App.Vector(flange_t0, -half, -FUSE_FLANGE_W / 2))
    for s in (-1, 1):
        flange = flange.fuse(_x_cyl(FUSE_FLANGE_W, flange_t0, flange_t1, s * half))
    flange = flange.fuse(_x_cyl(FUSE_FLANGE_RING_D, flange_t0, flange_t1))
    slot_l, slot_w = FUSE_SLOT
    for s in (-1, 1):
        y = s * FUSE_HOLE_SPACING / 2
        hole = Part.makeBox(FUSE_FLANGE_T, slot_l - slot_w, slot_w,
                            App.Vector(flange_t0, y - (slot_l - slot_w) / 2, -slot_w / 2))
        for e in (-1, 1):
            hole = hole.fuse(_x_cyl(slot_w, flange_t0, flange_t1, y + e * (slot_l - slot_w) / 2))
        flange = flange.cut(hole)
    body = _x_cyl(FUSE_CAP_D, 0.0, FUSE_CAP_H).fuse(flange)
    body = body.fuse(_x_cyl(FUSE_BODY_D, FUSE_CAP_H, FUSE_BODY_BACK))
    tw, tt = FUSE_TERMINAL
    for s in (-1, 1):
        body = body.fuse(Part.makeBox(FUSE_TOTAL - FUSE_BODY_BACK, tw, tt,
                                      App.Vector(FUSE_BODY_BACK, -tw / 2, s * FUSE_TERMINAL_OFFSET - tt / 2)))
    return _to_pan_end(body.removeSplitter())


def make_fuse_rivets():
    """Remaches pop por los agujeros de las orejas y la pared de la budinera."""
    head_d, head_h = RIVET_HEAD
    bulb_d, bulb_h = RIVET_BULB
    back = FUSE_CAP_PROUD + FUSE_FLANGE_T
    rivets = []
    for s in (-1, 1):
        y = s * FUSE_HOLE_SPACING / 2
        rivet = _x_cyl(RIVET_D, -PAN_T, back, y)
        rivet = rivet.fuse(_x_cyl(head_d, back, back + head_h, y))
        rivet = rivet.fuse(_x_cyl(bulb_d, -PAN_T - bulb_h, -PAN_T, y))
        rivets.append(_to_pan_end(rivet.removeSplitter()))
    return rivets


def make_splash_plate():
    """Chapa de impacto plegada: respaldo en la punta +X, alas hacia -X."""
    x_back = PAN_BASE_L / 2 - SPLASH_INSET
    z0 = SPLASH_EDGE_Z - SPLASH_BACK[0][1]

    def face(points):
        pts = [App.Vector(*p) for p in points]
        return Part.Face(Part.makePolygon(pts + [pts[0]]))

    back = face([(x_back, u, z0 + v) for u, v in SPLASH_BACK]).extrude(App.Vector(SPLASH_T, 0, 0))
    solids = [back]
    fu, fv = SPLASH_WING[0]
    tu, tv = SPLASH_WING[-1]
    length = math.hypot(tu - fu, tv - fv)
    au, av = (tu - fu) / length, (tv - fv) / length  # eje de plegado
    nu, nv = av, -au  # normal al eje dentro del desarrollo, hacia afuera
    for side in (-1, 1):
        points = []
        for u, v in SPLASH_WING:
            s = (u - fu) * au + (v - fv) * av
            d = (u - fu) * nu + (v - fv) * nv
            points.append((x_back - d, side * (fu + s * au), z0 + fv + s * av))
        normal = App.Vector(0, side * nu, nv)
        solids.append(face(points).extrude(normal * SPLASH_T))
    return Part.makeCompound(solids)


def build_parts():
    """Lista de (nombre, etiqueta, material, forma, color, transparencia)."""
    steel, grey = (0.45, 0.47, 0.50), (0.55, 0.57, 0.60)
    pan = make_pan()
    for s in (-1, 1):  # agujeros de los remaches del fusible
        pan = pan.cut(_to_pan_end(_x_cyl(RIVET_D, -3 * PAN_T, 2 * PAN_T, s * FUSE_HOLE_SPACING / 2)))
    parts = [
        ("bandeja_agua", "Budinera %gx%gx%g remachada a los perfiles L, labio apoyado" % (PAN_TOP_L, PAN_TOP_W, PAN_H),
         "Comercial, plano ALT-INC001-12-00; base %gx%g [E]; 2 agujeros Ø%g para el fusible"
         % (PAN_BASE_L, PAN_BASE_W, RIVET_D),
         pan, (0.86, 0.86, 0.88), 55),
        ("agua_referencia", "Goteo acumulado (referencia)", "Nivel %g mm" % WATER_LEVEL,
         make_water(), (0.25, 0.55, 0.90), 70),
        ("chapa_impacto", "Chapa de impacto del agua", "Aluminio 2 mm, plano ALT-INC001-12-02",
         make_splash_plate(), (0.78, 0.80, 0.84), 30),
        ("resistencia", "Resistencia plana 200 W %gx%g" % (HEATER_L, HEATER_W),
         "Espesor %g [S]; contra la base de la budinera; cables a la toma de la carcasa" % HEATER_T,
         make_heater(), (0.85, 0.35, 0.15), 0),
        ("contraplaca", "Contraplaca de acero en U %g mm, pestañas arriba" % BACK_T,
         "Acero %g mm; pestañas de %g mm remachadas a los costados de la budinera" % (BACK_T, BACK_FLANGE),
         make_backplate(), steel, 0),
        ("fusible_termico", "Fusible térmico KSD301A NC 175 °C (A313) remachado a la budinera",
         "En serie con la resistencia; cara sensora contra la punta +X de la budinera; medidas del catálogo Zettler",
         make_thermal_fuse(), (0.10, 0.10, 0.10), 0),
    ]
    for i, shape in enumerate(make_fuse_rivets(), 1):
        parts.append(("remache_fusible_%d" % i, "Remache pop Al 3,2 x 8 del fusible", "Aluminio",
                      shape, (0.80, 0.82, 0.85), 0))
    for i, shape in enumerate(make_l_profiles(), 1):
        parts.append(("perfil_L_%d" % i, "Perfil L 20x20 de la budinera %d, %g mm" % (i, L_LENGTH),
                      "Ala horizontal sobre los soportes de la nacedora; ala vertical remachada a la budinera; "
                      "%g mm de juego en cada punta" % L_END_GAP,
                      shape, grey, 0))
    for i, shape in enumerate(make_nursery_supports(), 1):
        parts.append(("soporte_nacedora_%d" % i, "Soporte de bandeja nacedora %d (L 20x20x3,2)" % i,
                      "IRAM F-24, de ALT-INC001-02-02; ala horizontal a %g mm del piso" % NURSERY_TOP_Z,
                      shape, grey, 0))
    return parts


def chamber_origin():
    return App.Vector(MODULE_X, MODULE_Y, 0.0)


def add_to_document(doc, parent=None, origin=App.Vector(0, 0, 0), group_name="fuente_calor"):
    """Agrega el conjunto como App::Part; reemplaza uno anterior del mismo nombre."""
    old = doc.getObject(group_name)
    if old is not None:
        for child in list(old.Group):
            doc.removeObject(child.Name)
        doc.removeObject(group_name)
    group = doc.addObject("App::Part", group_name)
    group.Label = "Fuente de calor: módulo calefactor + bandeja de agua"
    for prop, value in (
        ("Familia", "Fuente de calor"),
        ("Descripcion", "Budinera remachada a dos perfiles L que apoyan en los soportes de la bandeja nacedora; "
                        "resistencia bajo la base con contraplaca en U"),
        ("Fuente", "fuente_calor.py / FUENTE_CALOR_HANDOFF.md / planos ALT-INC001-02 y ALT-INC001-12"),
        ("PendienteMedicion", "Huella de la base, espesor de la resistencia y del perfil L, medidas reales del fusible comprado"),
    ):
        group.addProperty("App::PropertyString", prop, "Identificación")
        setattr(group, prop, value)
    group.addProperty("App::PropertyLength", "AlturaBordeBandeja", "Posicionamiento")
    group.AlturaBordeBandeja = Z_TOP
    group.addProperty("App::PropertyLength", "LuzAlPiso", "Posicionamiento")
    group.LuzAlPiso = Z_BACK
    if parent is not None:
        parent.addObject(group)
    for name, label, material, shape, color, transparency in build_parts():
        obj = doc.addObject("Part::Feature", "fc_" + name)
        obj.Label = label
        moved = shape.copy()
        moved.translate(origin)
        obj.Shape = moved
        obj.addProperty("App::PropertyString", "Material", "Identificación")
        obj.Material = material
        group.addObject(obj)
        if obj.ViewObject is not None:
            obj.ViewObject.ShapeColor = color
            obj.ViewObject.Transparency = transparency
            obj.ViewObject.LineColor = (0.18, 0.18, 0.18)
    doc.recompute()
    return group


# DXF de corte ---------------------------------------------------------------
class Dxf:
    """DXF R12 con encabezado y tablas: líneas, arcos, círculos y texto."""

    def __init__(self):
        self.rows = []

    def _add(self, *pairs):
        for code, value in pairs:
            self.rows.append("%d\n%s" % (code, value))

    def line(self, x1, y1, x2, y2, layer="CORTE"):
        self._add((0, "LINE"), (8, layer), (10, x1), (20, y1), (30, 0.0), (11, x2), (21, y2), (31, 0.0))

    def rect(self, x1, y1, x2, y2, layer="CORTE"):
        for a, b in (((x1, y1), (x2, y1)), ((x2, y1), (x2, y2)), ((x2, y2), (x1, y2)), ((x1, y2), (x1, y1))):
            self.line(a[0], a[1], b[0], b[1], layer)

    def edges(self, edges, layer="CORTE"):
        """Líneas, arcos y círculos de un contorno de FreeCAD en el plano XY."""
        for e in edges:
            curve = e.Curve
            if isinstance(curve, Part.Circle):
                c, r = curve.Center, curve.Radius
                if e.isClosed():
                    self._add((0, "CIRCLE"), (8, layer), (10, c.x), (20, c.y), (30, 0.0), (40, r))
                    continue
                p0, p1 = e.valueAt(e.FirstParameter), e.valueAt(e.LastParameter)
                if curve.Axis.z < 0:  # el DXF dibuja los arcos en sentido antihorario
                    p0, p1 = p1, p0
                a0, a1 = (math.degrees(math.atan2(p.y - c.y, p.x - c.x)) % 360 for p in (p0, p1))
                self._add((0, "ARC"), (8, layer), (10, c.x), (20, c.y), (30, 0.0), (40, r), (50, a0), (51, a1))
            else:
                p0, p1 = e.Vertexes[0].Point, e.Vertexes[-1].Point
                self.line(p0.x, p0.y, p1.x, p1.y, layer)

    def text(self, x, y, value, height=3.0, layer="NOTAS"):
        self._add((0, "TEXT"), (8, layer), (10, x), (20, y), (30, 0.0), (40, height), (1, value), (7, "STANDARD"))

    # Colores ACI por capa; las capas que no estén acá van en blanco/negro (7).
    LAYER_COLORS = {"CORTE": 7, "PLEGADO": 5, "REFERENCIA": 8, "NOTAS": 3}

    def save(self, path):
        """R12 completo (encabezado y tablas de tipo de línea, capas y estilo de texto):
        los lectores de FreeCAD descartan los TEXT de un DXF que solo trae ENTITIES."""
        layers = []
        for row in self.rows:
            code, value = row.split("\n", 1)
            if code == "8" and value not in layers:
                layers.append(value)
        head = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009", "0", "ENDSEC",
                "0", "SECTION", "2", "TABLES",
                "0", "TABLE", "2", "LTYPE", "70", "1",
                "0", "LTYPE", "2", "CONTINUOUS", "70", "0", "3", "Solid line", "72", "65", "73", "0", "40", "0.0",
                "0", "ENDTAB",
                "0", "TABLE", "2", "LAYER", "70", str(len(layers))]
        for name in layers:
            head += ["0", "LAYER", "2", name, "70", "0", "62", str(self.LAYER_COLORS.get(name, 7)), "6", "CONTINUOUS"]
        head += ["0", "ENDTAB",
                 "0", "TABLE", "2", "STYLE", "70", "1",
                 "0", "STYLE", "2", "STANDARD", "70", "0", "40", "0.0", "41", "1.0", "50", "0.0",
                 "71", "0", "42", "2.5", "3", "txt", "4", "",
                 "0", "ENDTAB", "0", "ENDSEC",
                 "0", "SECTION", "2", "ENTITIES"]
        with open(path, "w", encoding="ascii", errors="replace") as fh:
            fh.write("\n".join(head) + "\n" + "\n".join(self.rows) + "\n0\nENDSEC\n0\nEOF\n")


def backplate_bend_angle():
    """Ángulo de plegado de cada pestaña: 90° menos la apertura de la pared."""
    return 90.0 - math.degrees(math.atan(PAN_SLOPE_W))


def backplate_flat_width():
    """Desarrollo transversal (ancho de corte) y posición de las líneas de plegado desde el centro."""
    angle = math.radians(backplate_bend_angle())
    setback = math.tan(angle / 2) * (BACK_BEND_R + BACK_T)  # retroceso exterior
    allowance = angle * (BACK_BEND_R + BACK_K * BACK_T)
    web_outer = PAN_BASE_W + 2 * BACK_T
    rise = backplate_rise()
    flange_outer = (Z_PAN - Z_BACK) + rise / math.cos(math.atan(PAN_SLOPE_W))
    web = web_outer - 2 * setback
    flange = flange_outer - setback
    return web + 2 * flange + 2 * allowance, web / 2 + allowance / 2


def export_dxf(out_dir=OUT_DIR):
    os.makedirs(out_dir, exist_ok=True)
    width, bend_y = backplate_flat_width()
    d = Dxf()
    d.rect(-BACK_L / 2, -width / 2, BACK_L / 2, width / 2)
    for s in (-1, 1):
        d.line(-BACK_L / 2, s * bend_y, BACK_L / 2, s * bend_y, "PLEGADO")
    d.rect(-HEATER_L / 2, -HEATER_W / 2, HEATER_L / 2, HEATER_W / 2, "REFERENCIA")
    d.text(-BACK_L / 2, width / 2 + 18, "CONTRAPLACA acero %g mm - desarrollo %gx%.1f" % (BACK_T, BACK_L, width))
    d.text(-BACK_L / 2, width / 2 + 12, "2 plegados de %.0f grados hacia arriba (pestanas siguen la pared de la budinera)"
           % backplate_bend_angle())
    d.text(-BACK_L / 2, width / 2 + 6, "radio int. %g, K=%g: ajustar a la plegadora; remaches a definir en obra"
           % (BACK_BEND_R, BACK_K))
    path = os.path.join(out_dir, "contraplaca_desarrollo.dxf")
    d.save(path)
    return [path]


def build_standalone():
    os.makedirs(OUT_DIR, exist_ok=True)
    doc = App.newDocument("fuente_calor_modulo")
    add_to_document(doc)
    fcstd = os.path.join(OUT_DIR, "fuente_calor_modulo.FCStd")
    step = os.path.join(OUT_DIR, "fuente_calor_modulo.step")
    Part.export([o for o in doc.Objects if o.TypeId == "Part::Feature"], step)
    doc.saveAs(fcstd)
    return [fcstd, step] + export_dxf()


if __name__ == "__main__":
    for path in build_standalone():
        print(path)
