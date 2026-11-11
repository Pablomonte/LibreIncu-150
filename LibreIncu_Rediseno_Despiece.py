"""Genera el despiece editable de LibreIncu v3 en FreeCAD.

Parte de la plantilla vendor/despiece_base.FCStd (cámara, bandejas, ejes,
finales de carrera) y reconstruye con cotas explícitas el mecanismo de
rotación, el soporte del ventilador, el deflector y el carro del husillo.
La fuente de calor la agrega fuente_calor.py.

Salidas: el FCStd editable, un STEP plano del conjunto y el desarrollo del
deflector y del carro (Deflector_Aire.dxf, carro_desarrollo.dxf). Cotas en mm;
X = ancho, Y = profundidad desde el fondo, Z = altura desde el piso.
"""

from __future__ import annotations

import math
import os
import sys

import FreeCAD as App
import Part

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
import fuente_calor  # noqa: E402

TEMPLATE_FCSTD_PATH = os.path.join(
    BASE_DIR, "vendor", "despiece_base.FCStd"
)
FCSTD_PATH = os.path.join(BASE_DIR, "LibreIncu_Rediseno_Despiece.FCStd")
PRECISO_STEP_PATH = os.path.join(BASE_DIR, "LibreIncu_Rediseno_Layout_Preciso.step")
DEFLECTOR_DXF_PATH = os.path.join(BASE_DIR, "Deflector_Aire.dxf")
COUPLING_STEP_PATH = os.path.join(
    BASE_DIR, "vendor", "beam_coupling_bore8_to_8.step"
)


# Chamber and mechanism datums ---------------------------------------------
CHAMBER_WIDTH = 470.0
CHAMBER_DEPTH = 500.0
CHAMBER_HEIGHT = 970.0
CHAMBER_WALL = 3.0  # paredes de referencia, por fuera del volumen interior
PIVOT_Y = 260.0
UPPER_AXIS_FROM_ROOF = 255.0
TRAY_AXIS_SPACING = 120.0
AXIS_ZS = tuple(CHAMBER_HEIGHT - UPPER_AXIS_FROM_ROOF - i * TRAY_AXIS_SPACING for i in (2, 1, 0))
SCREW_FROM_SIDE = 15.0
SCREW_X = CHAMBER_WIDTH - SCREW_FROM_SIDE
SCREW_Y = 40.0
SCREW_DIAMETER = 8.0
SCREW_LENGTH = 400.0
SCREW_START_FROM_ROOF = 10.0
SCREW_TOP_Z = CHAMBER_HEIGHT - SCREW_START_FROM_ROOF
SCREW_BOTTOM_Z = SCREW_TOP_Z - SCREW_LENGTH
KP08_UPPER_FROM_ROOF = 30.0
KP08_LOWER_FROM_ROOF = 365.0
KP08_UPPER_Z = CHAMBER_HEIGHT - KP08_UPPER_FROM_ROOF
KP08_LOWER_Z = CHAMBER_HEIGHT - KP08_LOWER_FROM_ROOF
COUPLING_CENTER_Z = SCREW_TOP_Z + 16.0
COUPLING_TOP_Z = COUPLING_CENTER_Z + 16.0
MOTOR_SHAFT_LENGTH = 30.0
STEEL_THICKNESS = 3.2
CUNA_LEG = 10.0
CUNA_X_MIN = 26.0
CUNA_X_MAX = 434.0
CUNA_DEPTH = 400.0
LINKAGE_ARM = 100.0
LINKAGE_Y = PIVOT_Y - LINKAGE_ARM
LINKAGE_X = 440.0  # Original lateral datum, still awaiting measurement.
LINKAGE_WIDTH = 20.0
LINKAGE_LENGTH = 260.0  # Interpretation of the supplied "20x26cm".
FAN_DIAMETER = 160.0  # Approximate measured diameter, nominal 6-inch fan.
FAN_DEPTH = 38.0  # Existing reference envelope, thickness not yet measured.
FAN_SUPPORT_THICKNESS = 0.5  # Existing upper sheet thickness, provisional.
FAN_SUPPORT_WIDTH = 464.0  # Existing width, provisional.
FAN_UPPER_FROM_DOOR = 80.0
FAN_LOWER_FROM_DOOR = 250.0
FAN_LOWER_FROM_ROOF = 150.0
FAN_SUPPORT_RUN = FAN_LOWER_FROM_DOOR - FAN_UPPER_FROM_DOOR
FAN_SUPPORT_LENGTH = math.hypot(FAN_SUPPORT_RUN, FAN_LOWER_FROM_ROOF)
FAN_SUPPORT_ANGLE = math.degrees(math.atan2(FAN_LOWER_FROM_ROOF, FAN_SUPPORT_RUN))

# KFL08 tray support dimensions read from the supplied catalog image.
# The user called these parts KL08; KFL08 is the catalog designation shown in
# the reference. H=48, L=27, A=8.5, J=34.8, N=4.8 and d=8 mm.
KFL08_PLATE_THICKNESS = 8.5
KFL08_PLATE_LENGTH = 48.0
KFL08_PLATE_HEIGHT = 27.0
KFL08_HOLE_CENTER_SPACING = 34.8
KFL08_BORE_DIAMETER = 8.0
KFL08_MOUNT_HOLE_DIAMETER = 4.8
KFL08_BEARING_OUTER_DIAMETER = 27.0

# P08/KP08 support dimensions read from the supplied catalog image:
# d=8, A=15, H=29, E=42, F=55, D=27, B=13, L=15, K=5 mm.
# The local bearing axis is placed on Z in this assembly.
KP08_BASE_LENGTH = 55.0
KP08_BASE_WIDTH = 29.0
KP08_BASE_THICKNESS = 5.0
KP08_BOSS_DIAMETER = 27.0
KP08_BOSS_HEIGHT = 15.0
KP08_MOUNT_HOLE_SPACING = 42.0
KP08_BORE_CLEARANCE = 0.4
KP08_MOUNT_HOLE_DIAMETER = 5.0

# Deflector inferior de bandejas. El paño de 115 mm baja 20° hacia la puerta; los
# pliegues de 50° y 20° dejan el paño de 50 mm vertical, paralelo al fondo.
DEFLECTOR_LOWEST_Z = 300.0  # punto más bajo, justo sobre la chapa de impacto
DEFLECTOR_UPRIGHT_GAP = 60.0  # cara trasera del paño vertical al fondo
DEFLECTOR_SEGMENTS = (115.0, 60.0, 50.0)
DEFLECTOR_INCLINATION = 20.0
DEFLECTOR_BENDS = (50.0, 20.0)
DEFLECTOR_THICKNESS = 0.5
DEFLECTOR_TAB = 15.0

# Carro del husillo: chapa de 3,2 mm con el alma en el plano del husillo. Dos
# orejas salen del alma hacia el fondo, se tuercen 90° y quedan horizontales,
# centradas en el husillo; los dedos siguen hacia el fondo, a los finales de
# carrera. Cotas del desarrollo en (u, v): u = Y de la cámara, v = Z - eje.
CARRIAGE_TRAY = 3  # la bandeja superior es la única dentro del recorrido del husillo
CARRIAGE_T = 3.2
CARRIAGE_WEB = (90.0, 118.0, 46.0)  # alma: u desde, u hasta, media altura
CARRIAGE_ARM = (70.0, 12.0)  # brazo de la ranura: u desde, media altura
CARRIAGE_SLOT = (78.0, 110.0)  # recorrido del centro del perno en la ranura
CARRIAGE_SLOT_WIDTH = 8.0
CARRIAGE_EAR_V = 35.0  # eje de cada oreja desde el eje de la ranura
CARRIAGE_EAR_WIDTH = 22.0
CARRIAGE_TWIST_END = 52.0  # la torsión va de CARRIAGE_WEB[0] a este u
CARRIAGE_TWIST_STEPS = 18
CARRIAGE_FINGER = (4.0, 7.0)  # dedo: u de la punta, ancho
CARRIAGE_FINGER_SHIFT = 7.5  # dedo corrido hacia el lateral, sobre el rodillo del final de carrera
CARRIAGE_PIN_RADIUS = 180.0  # [S] distancia del perno al eje de la bandeja; medir
CARRIAGE_PIN_DIAMETER = 7.8  # la ranura mide 8 mm
CARRIAGE_DXF_PATH = os.path.join(BASE_DIR, "carro_desarrollo.dxf")
T8_FLANGE_DIAMETER = 22.0
T8_FLANGE_THICKNESS = 3.5
T8_BODY_DIAMETER = 10.2
T8_LENGTH = 15.0
T8_HOLE = 10.5  # agujero de la oreja para el cuerpo de la tuerca
T8_SCREW_SQUARE = 12.8  # 4 agujeros Ø2 de los tornillos de la brida
T8_SCREW_HOLE = 2.0

# Finales de carrera V-156-1C25 de plano contra el lateral, detrás del husillo:
# el dedo de la oreja de abajo pisa el rodillo del final de abajo al bajar, y el
# de arriba el del final de arriba al subir. Cuerpo de la serie V-15; palanca [S].
LIMIT_BODY = (10.3, 15.9, 27.8)  # X (espesor), Y, Z
LIMIT_BACK_GAP = 0.5  # del cuerpo al fondo
LIMIT_KP08_GAP = 1.0  # del final de abajo a la base del KP08 inferior
LIMIT_ROLLER = 4.8  # diámetro y ancho del rodillo
LIMIT_ROLLER_RISE = 7.0  # [S] del cuerpo a la cara de contacto del rodillo, libre
LIMIT_PRETRAVEL = 2.0  # [S] carrera del rodillo hasta que conmuta
LIMIT_UPPER_ANGLE = 30.0  # el de arriba conmuta en el tope de 30° del plano del INTI

# Ajustes hechos a mano por Pablo en el dibujo.
CHAMBER_OMIT_LEFT_WALL = True  # sin el lateral izquierdo, para ver el interior
HAND_PLACEMENTS = {  # nombre de la pieza: (base, cuaternión)
    "plenum_superior_ventilador_pieza_002": ((235.0, 224.8584, 848.4938), (0.353668, 0.0, 0.0, 0.935371)),
}

AXIS_DESCRIPTION = "Eje medido; z=%%g mm; y=%g mm" % PIVOT_Y
CUNA_DESCRIPTION = "Cuna de perfiles L%gx%gx%g; largo de brazos nominal %g mm pendiente de confirmar" % (
    CUNA_LEG, CUNA_LEG, STEEL_THICKNESS, CUNA_DEPTH)
KP08_DESCRIPTION = "Centro a %g mm del techo; z=%g mm"

COMPONENTS = [
    ("camara_referencia", "Cámara de incubación (referencia)", "Referencia", "Paredes, piso y volumen interno %g x %g x %g mm" % (CHAMBER_WIDTH, CHAMBER_DEPTH, CHAMBER_HEIGHT)),
    ("eje_bandeja_1", "Eje de bandeja 1", "Bandeja 1", AXIS_DESCRIPTION % AXIS_ZS[0]),
    ("bandeja_1", "Bandeja 1", "Bandeja 1", "Bandeja nominal 400 x 400 mm"),
    ("cuna_brazo_bandeja_1", "Cuna / brazos de bandeja 1", "Bandeja 1", CUNA_DESCRIPTION),
    ("soporte_KL08_1_izquierda", "Soporte KFL08/KL08 1 izquierda", "Bandeja 1", "Brida ovalada KFL08, eje Ø8 mm, H48 x L27 x A8.5 mm"),
    ("soporte_KL08_1_derecha", "Soporte KFL08/KL08 1 derecha", "Bandeja 1", "Brida ovalada KFL08, eje Ø8 mm, H48 x L27 x A8.5 mm"),
    ("eje_bandeja_2", "Eje de bandeja 2", "Bandeja 2", AXIS_DESCRIPTION % AXIS_ZS[1]),
    ("bandeja_2", "Bandeja 2", "Bandeja 2", "Bandeja nominal 400 x 400 mm"),
    ("cuna_brazo_bandeja_2", "Cuna / brazos de bandeja 2", "Bandeja 2", CUNA_DESCRIPTION),
    ("soporte_KL08_2_izquierda", "Soporte KFL08/KL08 2 izquierda", "Bandeja 2", "Brida ovalada KFL08, eje Ø8 mm, H48 x L27 x A8.5 mm"),
    ("soporte_KL08_2_derecha", "Soporte KFL08/KL08 2 derecha", "Bandeja 2", "Brida ovalada KFL08, eje Ø8 mm, H48 x L27 x A8.5 mm"),
    ("eje_bandeja_3", "Eje de bandeja 3", "Bandeja 3", AXIS_DESCRIPTION % AXIS_ZS[2]),
    ("bandeja_3", "Bandeja 3", "Bandeja 3", "Bandeja nominal 400 x 400 mm"),
    ("cuna_brazo_bandeja_3", "Cuna / brazos de bandeja 3", "Bandeja 3", CUNA_DESCRIPTION),
    ("soporte_KL08_3_izquierda", "Soporte KFL08/KL08 3 izquierda", "Bandeja 3", "Brida ovalada KFL08, eje Ø8 mm, H48 x L27 x A8.5 mm"),
    ("soporte_KL08_3_derecha", "Soporte KFL08/KL08 3 derecha", "Bandeja 3", "Brida ovalada KFL08, eje Ø8 mm, H48 x L27 x A8.5 mm"),
    ("husillo_8mm_400mm", "Husillo Ø8 x 400 mm", "Husillo", "Desde z=%g mm hasta z=%g mm; inicio a %g mm del techo" % (SCREW_BOTTOM_Z, SCREW_TOP_Z, SCREW_START_FROM_ROOF)),
    ("soporte_KP08_superior", "Soporte KP08 superior", "KP08", KP08_DESCRIPTION % (KP08_UPPER_FROM_ROOF, KP08_UPPER_Z)),
    ("soporte_KP08_inferior", "Soporte KP08 inferior", "KP08", KP08_DESCRIPTION % (KP08_LOWER_FROM_ROOF, KP08_LOWER_Z)),
    ("acople_8x8_motor", "Acople 8:8 con motor", "Acople", "Modelo importado; eje del husillo y eje del motor Ø8 mm"),
    ("carro_plegado_corredera_perno", "Carro plegado / corredera / perno", "Husillo", "Chapa 3,2 mm con el alma en el plano del husillo, orejas torcidas 90° hacia el fondo y dedos para los finales de carrera; tuerca T8 antijuego en dos mitades y perno de la cuna de la bandeja 3 en la ranura"),
    ("dos_finales_de_carrera", "Dos finales de carrera", "Husillo", "V-156-1C25 de plano contra el lateral, detrás del husillo; los pisan los dedos de las orejas del carro"),
    ("varilla_tres_bujes_tres_pernos", "Varilla, tres bujes y tres pernos", "Vínculo", "Planchuela interpretada %gx%gx%g; agujeros y pernos nominales Ø8; datum lateral pendiente" % (LINKAGE_WIDTH, LINKAGE_LENGTH, STEEL_THICKNESS)),
    ("plenum_superior_ventilador", "Plenum superior y ventilador", "Aire superior", "Conjunto superior independiente del deflector inferior"),
    ("deflector_inferior_bandejas_0p5mm", "Deflector inferior de bandejas", "Aire inferior", "Aluminio 0,5 mm; %g mm total / %g mm libres + lengüetas de %g mm plegadas hacia arriba; paño de %g mm a %g° hacia abajo, pliegues de %g° y %g°; paño superior vertical a %g mm del fondo; punto más bajo a %g mm del piso" % (
        CHAMBER_WIDTH + 2 * DEFLECTOR_TAB, CHAMBER_WIDTH, DEFLECTOR_TAB, DEFLECTOR_SEGMENTS[0],
        DEFLECTOR_INCLINATION, DEFLECTOR_BENDS[0], DEFLECTOR_BENDS[1], DEFLECTOR_UPRIGHT_GAP, DEFLECTOR_LOWEST_Z)),
]


COLORS = {
    "Referencia": (0.72, 0.72, 0.72),
    "Bandeja 1": (0.82, 0.62, 0.28),
    "Bandeja 2": (0.87, 0.70, 0.32),
    "Bandeja 3": (0.93, 0.78, 0.38),
    "Husillo": (0.42, 0.42, 0.46),
    "KP08": (0.22, 0.25, 0.29),
    "Acople": (0.80, 0.55, 0.16),
    "Vínculo": (0.28, 0.52, 0.78),
    "Aire superior": (0.30, 0.68, 0.78),
    "Aire inferior": (0.82, 0.82, 0.86),
}


def add_property(obj, prop_type, name, group, value):
    obj.addProperty(prop_type, name, group)
    setattr(obj, name, value)


def leaf_solids(shape):
    """Return independent solids while preserving compound hierarchy."""

    if shape.isNull():
        return []
    if shape.ShapeType == "Solid":
        return [shape]
    leaves = []
    for child in shape.SubShapes:
        leaves.extend(leaf_solids(child))
    return leaves


def rounded_rectangle_xy(length, width, height, center_x, center_y, base_z, radius):
    """Closed rounded rectangle prism used for the KP08 base envelope."""

    x0 = center_x - length / 2.0
    y0 = center_y - width / 2.0
    shape = Part.makeBox(
        length - 2.0 * radius,
        width,
        height,
        App.Vector(x0 + radius, y0, base_z),
    )
    shape = shape.fuse(
        Part.makeBox(
            length,
            width - 2.0 * radius,
            height,
            App.Vector(x0, y0 + radius, base_z),
        )
    )
    for x in (x0 + radius, x0 + length - radius):
        for y in (y0 + radius, y0 + width - radius):
            shape = shape.fuse(
                Part.makeCylinder(radius, height, App.Vector(x, y, base_z))
            )
    return shape.removeSplitter()


def make_chamber():
    """Fondo, puerta, laterales y piso por fuera del volumen interior."""
    w, d, h, t = CHAMBER_WIDTH, CHAMBER_DEPTH, CHAMBER_HEIGHT, CHAMBER_WALL
    return [
        Part.makeBox(w, t, h, App.Vector(0, -t, 0)),
        Part.makeBox(w, t, h, App.Vector(0, d, 0)),
        Part.makeBox(t, d, h, App.Vector(-t, 0, 0)),
        Part.makeBox(t, d, h, App.Vector(w, 0, 0)),
        Part.makeBox(w, d, t, App.Vector(0, 0, -t)),
    ]


def make_kl08_support(center_z, side):
    """Vertical capsule/oval KFL08 flange, bore and two mounting holes."""

    x = 0.0 if side == "izquierda" else CHAMBER_WIDTH - KFL08_PLATE_THICKNESS
    y = PIVOT_Y
    t = KFL08_PLATE_THICKNESS
    length = KFL08_PLATE_LENGTH
    width = KFL08_PLATE_HEIGHT
    radius = width / 2.0
    straight = length - width
    plate = Part.makeBox(
        t,
        width,
        straight,
        App.Vector(x, y - width / 2.0, center_z - straight / 2.0),
    )
    for end_z in (center_z - straight / 2.0, center_z + straight / 2.0):
        plate = plate.fuse(
            Part.makeCylinder(radius, t, App.Vector(x, y, end_z), App.Vector(1, 0, 0))
        )
    bearing_boss = Part.makeCylinder(
        KFL08_BEARING_OUTER_DIAMETER / 2.0,
        t,
        App.Vector(x, y, center_z),
        App.Vector(1, 0, 0),
    )
    support = plate.fuse(bearing_boss)
    support = support.cut(
        Part.makeCylinder(
            KFL08_BORE_DIAMETER / 2.0,
            t + 2.0,
            App.Vector(x - 1.0, y, center_z),
            App.Vector(1, 0, 0),
        )
    )
    for hole_z in (
        center_z - KFL08_HOLE_CENTER_SPACING / 2.0,
        center_z + KFL08_HOLE_CENTER_SPACING / 2.0,
    ):
        support = support.cut(
            Part.makeCylinder(
                KFL08_MOUNT_HOLE_DIAMETER / 2.0,
                t + 2.0,
                App.Vector(x - 1.0, y, hole_z),
                App.Vector(1, 0, 0),
            )
        )
    return support.removeSplitter()


def make_kp08_support(center_z):
    """P08 envelope: vertical shaft, mounting base against the right wall."""

    base_z = center_z - KP08_BOSS_HEIGHT / 2.0
    base = Part.makeBox(
        KP08_BASE_THICKNESS, KP08_BASE_LENGTH, 13.0,
        App.Vector(CHAMBER_WIDTH - KP08_BASE_THICKNESS,
                   SCREW_Y - KP08_BASE_LENGTH / 2.0, center_z - 6.5),
    )
    web = Part.makeBox(
        SCREW_FROM_SIDE - KP08_BASE_THICKNESS, KP08_BOSS_DIAMETER, 13.0,
        App.Vector(SCREW_X, SCREW_Y - KP08_BOSS_DIAMETER / 2.0, center_z - 6.5),
    )
    boss = Part.makeCylinder(
        KP08_BOSS_DIAMETER / 2.0,
        KP08_BOSS_HEIGHT,
        App.Vector(SCREW_X, SCREW_Y, base_z),
    )
    support = base.fuse(web).fuse(boss)
    support = support.cut(
        Part.makeCylinder(
            SCREW_DIAMETER / 2.0 + KP08_BORE_CLEARANCE,
            KP08_BOSS_HEIGHT + 2.0,
            App.Vector(SCREW_X, SCREW_Y, base_z - 1.0),
        )
    )
    for hole_y in (
        SCREW_Y - KP08_MOUNT_HOLE_SPACING / 2.0,
        SCREW_Y + KP08_MOUNT_HOLE_SPACING / 2.0,
    ):
        support = support.cut(
            Part.makeCylinder(
                KP08_MOUNT_HOLE_DIAMETER / 2.0,
                KP08_BASE_THICKNESS + 2.0,
                App.Vector(CHAMBER_WIDTH - KP08_BASE_THICKNESS - 1.0, hole_y, center_z),
                App.Vector(1, 0, 0),
            )
        )
    return support.removeSplitter()


def make_threaded_screw():
    """Threaded-rod envelope: Ø6.8 root with Ø8 cosmetic thread crests."""

    pitch = 4.0
    core = Part.makeCylinder(
        SCREW_DIAMETER / 2.0 - 0.6,
        SCREW_LENGTH,
        App.Vector(SCREW_X, SCREW_Y, SCREW_BOTTOM_Z),
    )
    crests = []
    z = SCREW_BOTTOM_Z + 0.8
    while z <= SCREW_TOP_Z - 0.8:
        crests.append(
            Part.makeTorus(
                SCREW_DIAMETER / 2.0 - 0.6,
                0.6,
                App.Vector(SCREW_X, SCREW_Y, z),
            )
        )
        z += pitch
    return Part.makeCompound([core] + crests)


def make_8x8_coupling():
    """Place the downloaded 8:8 coupling coaxially with the vertical screw."""

    if not os.path.isfile(COUPLING_STEP_PATH):
        raise RuntimeError("No existe el acople importado: %s" % COUPLING_STEP_PATH)
    coupling = Part.read(COUPLING_STEP_PATH).copy()
    # The catalog part is centred at the origin with its bore on X. Rotate
    # that axis into Z and place its centre so its lower end meets z=960 mm.
    coupling.Placement = App.Placement(
        App.Vector(SCREW_X, SCREW_Y, COUPLING_CENTER_Z),
        App.Rotation(App.Vector(0, 1, 0), 90),
    )
    motor_shaft = Part.makeCylinder(
        SCREW_DIAMETER / 2.0,
        MOTOR_SHAFT_LENGTH,
        App.Vector(SCREW_X, SCREW_Y, COUPLING_TOP_Z),
    )
    return Part.makeCompound([coupling, motor_shaft])


def source_component_shapes():
    """Read leaf shapes from the FCStd template."""

    if not os.path.isfile(TEMPLATE_FCSTD_PATH):
        raise RuntimeError("No existe la plantilla FCStd: %s" % TEMPLATE_FCSTD_PATH)
    source_doc = App.openDocument(TEMPLATE_FCSTD_PATH)
    try:
        source_root = source_doc.getObject("despiece_libreincu")
        if source_root is None:
            raise RuntimeError("La plantilla no contiene despiece_libreincu")
        result = {}
        for component in source_root.Group:
            result[component.Name] = [
                obj.Shape.copy()
                for obj in component.Group
                if obj.TypeId == "Part::Feature" and not obj.Shape.isNull()
            ]
        return result
    finally:
        App.closeDocument(source_doc.Name)


def make_cuna(center_z):
    """Four L10x10x3.2 profiles joined into a cradle; nominal 400 mm depth."""
    t, leg = STEEL_THICKNESS, CUNA_LEG
    y0 = PIVOT_Y - CUNA_DEPTH / 2.0
    z0 = center_z - leg
    width = CUNA_X_MAX - CUNA_X_MIN
    profiles = []
    for x, mirrored in ((CUNA_X_MIN, False), (CUNA_X_MAX - leg, True)):
        outer = Part.makeBox(leg, CUNA_DEPTH, leg, App.Vector(x, y0, z0))
        cavity_x = x if mirrored else x + t
        cavity = Part.makeBox(leg - t, CUNA_DEPTH + 2, leg - t,
                              App.Vector(cavity_x, y0 - 1, z0 + t))
        profiles.append(outer.cut(cavity))
    for y, mirrored in ((y0, False), (y0 + CUNA_DEPTH - leg, True)):
        outer = Part.makeBox(width, leg, leg, App.Vector(CUNA_X_MIN, y, z0))
        cavity_y = y if mirrored else y + t
        cavity = Part.makeBox(width + 2, leg - t, leg - t,
                              App.Vector(CUNA_X_MIN - 1, cavity_y, z0 + t))
        profiles.append(outer.cut(cavity))
    result = profiles[0]
    for profile in profiles[1:]:
        result = result.fuse(profile)
    return result.removeSplitter()


def make_flat_linkage():
    """Flat linkage 20x260x3.2, three pivot holes at measured axis levels."""
    z0 = (AXIS_ZS[0] + AXIS_ZS[-1] - LINKAGE_LENGTH) / 2.0
    strip = Part.makeBox(STEEL_THICKNESS, LINKAGE_WIDTH, LINKAGE_LENGTH,
                         App.Vector(LINKAGE_X, LINKAGE_Y - LINKAGE_WIDTH / 2.0, z0))
    parts = []
    for axis_z in AXIS_ZS:
        hole = Part.makeCylinder(4.0, STEEL_THICKNESS + 2,
                                App.Vector(LINKAGE_X - 1, LINKAGE_Y, axis_z), App.Vector(1, 0, 0))
        strip = strip.cut(hole)
        # Nominal pin/bushing sizes, pending measurement.
        bushing = Part.makeCylinder(9.0, 12.0,
                    App.Vector(LINKAGE_X, LINKAGE_Y, axis_z), App.Vector(1, 0, 0))
        bore = Part.makeCylinder(4.0, 14.0,
                    App.Vector(LINKAGE_X - 1, LINKAGE_Y, axis_z), App.Vector(1, 0, 0))
        parts.append(bushing.cut(bore))
        parts.append(Part.makeCylinder(4.0, 26.0,
                    App.Vector(420.0, LINKAGE_Y, axis_z), App.Vector(1, 0, 0)))
    return Part.makeCompound([strip.removeSplitter()] + parts)


def make_fan_support():
    """Inclined sheet defined by measured upper/lower edge positions.

    Fan is centred on the sheet and projects downwards, into the chamber.
    """
    width, length, t = FAN_SUPPORT_WIDTH, FAN_SUPPORT_LENGTH, FAN_SUPPORT_THICKNESS
    sheet = Part.makeBox(width, length, t, App.Vector(-width / 2, 0, -t))
    opening = Part.makeCylinder(FAN_DIAMETER / 2, t + 2,
                               App.Vector(0, length / 2, -t - 1))
    sheet = sheet.cut(opening)
    fan = Part.makeCylinder(FAN_DIAMETER / 2, FAN_DEPTH,
                           App.Vector(0, length / 2, -t), App.Vector(0, 0, -1))
    for shape in (sheet, fan):
        shape.rotate(App.Vector(), App.Vector(1, 0, 0), FAN_SUPPORT_ANGLE)
        shape.translate(App.Vector(CHAMBER_WIDTH / 2,
                                  CHAMBER_DEPTH - FAN_LOWER_FROM_DOOR,
                                  CHAMBER_HEIGHT - FAN_LOWER_FROM_ROOF))
    return Part.makeCompound([sheet, fan])


def make_deflector():
    """Deflector en forma de bandeja: el paño de 115 mm queda abajo.

    El paño principal baja hacia la puerta DEFLECTOR_INCLINATION grados. Los
    paños de 60 y 50 mm suben desde su borde del fondo y las lengüetas
    laterales se pliegan hacia arriba, del lado cóncavo. El conjunto se ubica
    con DEFLECTOR_LOWEST_Z y DEFLECTOR_UPRIGHT_GAP. Devuelve nueve sólidos:
    por cada paño, el paño y sus dos lengüetas.
    """

    def unit(angle):
        rad = math.radians(angle)
        return App.Vector(0, math.cos(rad), math.sin(rad))

    rear = App.Vector()
    main_dir = unit(-DEFLECTOR_INCLINATION)
    rise_1 = unit(180.0 - DEFLECTOR_INCLINATION - DEFLECTOR_BENDS[0])
    rise_2 = unit(180.0 - DEFLECTOR_INCLINATION - DEFLECTOR_BENDS[0] - DEFLECTOR_BENDS[1])
    knee = rear + rise_1 * DEFLECTOR_SEGMENTS[1]
    segments = [
        (rear, rear + main_dir * DEFLECTOR_SEGMENTS[0], App.Vector(0, -main_dir.z, main_dir.y)),
        (rear, knee, App.Vector(0, rise_1.z, -rise_1.y)),
        (knee, knee + rise_2 * DEFLECTOR_SEGMENTS[2], App.Vector(0, rise_2.z, -rise_2.y)),
    ]

    def prism(points, x0, width):
        pts = [App.Vector(x0, q.y, q.z) for q in points]
        return Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(App.Vector(width, 0, 0))

    solids = []
    tabs = {0.0: [], CHAMBER_WIDTH - DEFLECTOR_THICKNESS: []}
    for start, end, inner in segments:
        back = inner * -DEFLECTOR_THICKNESS
        solids.append(prism([start, end, end + back, start + back], 0.0, CHAMBER_WIDTH))
        for x0, previous in tabs.items():
            tab = prism([start, end, end + inner * DEFLECTOR_TAB, start + inner * DEFLECTOR_TAB],
                        x0, DEFLECTOR_THICKNESS)
            for other in previous:  # corte en V donde se pisan dos lengüetas vecinas
                trimmed = tab.cut(other)
                if trimmed.Solids:
                    tab = max(trimmed.Solids, key=lambda solid: solid.Volume)
            previous.append(tab)
            solids.append(tab)
    bounds = Part.makeCompound(solids).BoundBox
    offset = App.Vector(0, DEFLECTOR_UPRIGHT_GAP - bounds.YMin, DEFLECTOR_LOWEST_Z - bounds.ZMin)
    for solid in solids:
        solid.translate(offset)
    return solids


def export_deflector_dxf(path=None):
    """Desarrollo plano nominal 1:1 del deflector, sin compensar el radio de plegado."""
    total_width = CHAMBER_WIDTH + 2 * DEFLECTOR_TAB
    total_length = sum(DEFLECTOR_SEGMENTS)
    dxf = fuente_calor.Dxf()
    dxf.rect(0, 0, total_width, total_length)
    for x in (DEFLECTOR_TAB, total_width - DEFLECTOR_TAB):  # lengüetas laterales
        dxf.line(x, 0, x, total_length, "PLEGADO")
    y = 0.0
    for length in DEFLECTOR_SEGMENTS[:-1]:
        y += length
        dxf.line(DEFLECTOR_TAB, y, total_width - DEFLECTOR_TAB, y, "PLEGADO")
    dxf.text(0, -12, "DEFLECTOR ALUMINIO %gmm - ANCHO TOTAL %gmm - ANCHO LIBRE %gmm"
             % (DEFLECTOR_THICKNESS, total_width, CHAMBER_WIDTH), 5.0)
    dxf.text(0, -20, "PANOS %s mm - PLIEGUES %g/%g GRADOS MISMO SENTIDO - PANO DE %g INCLINADO %g GRADOS"
             % ("/".join("%g" % v for v in DEFLECTOR_SEGMENTS), DEFLECTOR_BENDS[0], DEFLECTOR_BENDS[1],
                DEFLECTOR_SEGMENTS[0], DEFLECTOR_INCLINATION), 4.0)
    dxf.text(0, -27, "LENGUETAS DE %g mm PLEGADAS HACIA ARRIBA - CORTAR EN V SOBRE LAS LINEAS DE PLIEGUE"
             % DEFLECTOR_TAB, 4.0)
    path = path or DEFLECTOR_DXF_PATH
    dxf.save(path)
    return path


def carriage_flat_face():
    """Desarrollo del carro en el plano (u, v); la torsión no cambia el desarrollo."""
    u0, u1, half = CARRIAGE_WEB
    ring_u, ring_r = SCREW_Y, CARRIAGE_EAR_WIDTH / 2
    tip_u, finger_w = CARRIAGE_FINGER

    def rect(ua, ub, va, vb):
        return Part.makeBox(ub - ua, vb - va, 1.0, App.Vector(ua, va, 0))

    def disk(u, v, r):
        return Part.makeCylinder(r, 1.0, App.Vector(u, v, 0))

    shape = rect(u0, u1, -half, half).fuse(rect(CARRIAGE_ARM[0], u0, -CARRIAGE_ARM[1], CARRIAGE_ARM[1]))
    for side in (1, -1):
        v = side * CARRIAGE_EAR_V
        shape = shape.fuse(rect(ring_u, u0, v - ring_r, v + ring_r)).fuse(disk(ring_u, v, ring_r))
        vf = v + CARRIAGE_FINGER_SHIFT  # +v es +X en las dos orejas
        shape = shape.fuse(rect(tip_u, ring_u, vf - finger_w / 2, vf + finger_w / 2))
    w = CARRIAGE_SLOT_WIDTH / 2
    slot = rect(CARRIAGE_SLOT[0], CARRIAGE_SLOT[1], -w, w)
    for u in CARRIAGE_SLOT:
        slot = slot.fuse(disk(u, 0, w))
    shape = shape.cut(slot)
    for side in (1, -1):
        v = side * CARRIAGE_EAR_V
        shape = shape.cut(disk(ring_u, v, T8_HOLE / 2))
        for du in (-1, 1):
            for dv in (-1, 1):
                shape = shape.cut(disk(ring_u + du * T8_SCREW_SQUARE / 2, v + dv * T8_SCREW_SQUARE / 2,
                                       T8_SCREW_HOLE / 2))
    shape = shape.removeSplitter()
    return next(f for f in shape.Faces if f.Surface.Axis.z > 0.5 and f.BoundBox.ZMin > 0.5)


def make_carriage():
    """Carro, tuerca T8 antijuego y perno de la cuna, con la bandeja horizontal.

    El alma queda vertical en el plano del husillo, con la ranura horizontal
    hacia el eje de la bandeja. Cada oreja sale del alma hacia el fondo, se
    tuerce 90° sobre su eje entre CARRIAGE_WEB[0] y CARRIAGE_TWIST_END y queda
    horizontal, centrada en el husillo, con el dedo hacia el fondo.
    """

    axis_z = AXIS_ZS[CARRIAGE_TRAY - 1]
    t, x = CARRIAGE_T, SCREW_X
    flat = carriage_flat_face()
    u0 = CARRIAGE_WEB[0]

    big = 1000.0
    gap = CARRIAGE_EAR_V - CARRIAGE_EAR_WIDTH / 2  # entre el brazo de la ranura y cada oreja
    web_zone = Part.Face(Part.makePlane(big, big, App.Vector(u0, -big / 2, 1))).fuse(
        Part.Face(Part.makePlane(u0 - CARRIAGE_ARM[0], 2 * gap, App.Vector(CARRIAGE_ARM[0], -gap, 1))))
    web = flat.common(web_zone).extrude(App.Vector(0, 0, t))
    # (u, v, 1 + espesor) -> plano del alma: X = husillo + espesor, Y = u, Z = eje + v
    parts = [web.transformed(App.Matrix(0, 0, 1, x - t / 2 - 1, 1, 0, 0, 0, 0, 1, 0, axis_z, 0, 0, 0, 1))]
    for side in (1, -1):
        v = side * CARRIAGE_EAR_V
        ear = flat.common(Part.Face(Part.makePlane(CARRIAGE_TWIST_END - CARRIAGE_FINGER[0] + 1, big,
                                                   App.Vector(CARRIAGE_FINGER[0] - 1, 0 if side > 0 else -big, 1))))
        ear = ear.extrude(App.Vector(0, 0, t))
        # (u, v, 1 + espesor) -> horizontal: X = husillo + (v - v_oreja), Y = u, Z = eje + v_oreja + espesor
        parts.append(ear.transformed(App.Matrix(0, 1, 0, x - v, 1, 0, 0, 0, 0, 0, 1, axis_z + v - 1 - t / 2,
                                                0, 0, 0, 1)))
        sections = []
        for k in range(CARRIAGE_TWIST_STEPS + 1):
            f = k / CARRIAGE_TWIST_STEPS
            u = u0 + (CARRIAGE_TWIST_END - u0) * f
            phi = math.radians(90.0 * f)
            width = App.Vector(math.sin(phi), 0, math.cos(phi)) * (CARRIAGE_EAR_WIDTH / 2)
            thick = App.Vector(math.cos(phi), 0, -math.sin(phi)) * (t / 2)
            c = App.Vector(x, u, axis_z + v)
            pts = [c - width - thick, c + width - thick, c + width + thick, c - width + thick]
            sections.append(Part.makePolygon(pts + [pts[0]]))
        parts.append(Part.makeLoft(sections, True, True))
    carriage = parts[0].fuse(parts[1:]).removeSplitter()

    # Tuerca antijuego en dos mitades: brida sobre la oreja de arriba y bajo la
    # de abajo, cuerpo hacia adentro por el agujero de la oreja.
    nuts = []
    for side in (1, -1):
        seat = App.Vector(x, SCREW_Y, axis_z + side * (CARRIAGE_EAR_V + t / 2))
        outward = App.Vector(0, 0, side)
        nut = Part.makeCylinder(T8_FLANGE_DIAMETER / 2, T8_FLANGE_THICKNESS, seat, outward)
        nut = nut.fuse(Part.makeCylinder(T8_BODY_DIAMETER / 2, T8_LENGTH - T8_FLANGE_THICKNESS,
                                         seat, outward * -1))
        nut = nut.cut(Part.makeCylinder(SCREW_DIAMETER / 2, 2 * T8_LENGTH, seat - outward * T8_LENGTH, outward))
        nuts.append(nut.removeSplitter())

    pin_x0 = CUNA_X_MAX - 6.0
    pin = Part.makeCylinder(CARRIAGE_PIN_DIAMETER / 2, x + t / 2 + 3.0 - pin_x0,
                            App.Vector(pin_x0, PIVOT_Y - CARRIAGE_PIN_RADIUS, axis_z), App.Vector(1, 0, 0))
    return [carriage] + nuts + [pin]


def carriage_ear_faces():
    """Cara de abajo de la oreja inferior y de arriba de la superior, con la bandeja horizontal."""
    axis_z = AXIS_ZS[CARRIAGE_TRAY - 1]
    reach = CARRIAGE_EAR_V + CARRIAGE_T / 2
    return axis_z - reach, axis_z + reach


def carriage_lift(angle):
    """Desplazamiento vertical del carro con la bandeja girada (positivo hacia arriba)."""
    return -CARRIAGE_PIN_RADIUS * math.sin(math.radians(angle))


def limit_switch_layout():
    """Cara de contacto de cada rodillo libre y desplazamiento del carro al conmutar (con signo).

    Al conmutar, el dedo ya empujó el rodillo LIMIT_PRETRAVEL.
    """
    low_face, high_face = carriage_ear_faces()
    kp08_top = KP08_LOWER_Z + 6.5
    lower_contact = kp08_top + LIMIT_KP08_GAP + LIMIT_BODY[2] + LIMIT_ROLLER_RISE
    lower_trip = lower_contact - LIMIT_PRETRAVEL - low_face
    upper_trip = carriage_lift(-LIMIT_UPPER_ANGLE)
    upper_contact = high_face + upper_trip - LIMIT_PRETRAVEL
    return lower_contact, lower_trip, upper_contact, upper_trip


def make_limit_switches():
    """Dos finales de carrera con palanca y rodillo; uno por pieza."""
    lower_contact, _, upper_contact, _ = limit_switch_layout()
    tx, ty, tz = LIMIT_BODY
    x0 = CHAMBER_WIDTH - tx
    roller_y = LIMIT_BACK_GAP + ty / 2
    hinge_y = LIMIT_BACK_GAP + ty - 2.0
    switches = []
    for contact, sign in ((lower_contact, 1), (upper_contact, -1)):
        roller_z = contact - sign * LIMIT_ROLLER / 2
        body_face = contact - sign * LIMIT_ROLLER_RISE  # cara del cuerpo hacia el carro
        z0 = body_face - tz if sign > 0 else body_face
        body = Part.makeBox(tx, ty, tz, App.Vector(x0, LIMIT_BACK_GAP, z0))
        xr = x0 + tx / 2 - LIMIT_ROLLER / 2
        roller = Part.makeCylinder(LIMIT_ROLLER / 2, LIMIT_ROLLER, App.Vector(xr, roller_y, roller_z), App.Vector(1, 0, 0))
        lever = Part.makeBox(LIMIT_ROLLER, hinge_y - roller_y, 0.8,
                             App.Vector(xr, roller_y, (roller_z + body_face) / 2 - 0.4))
        post = Part.makeBox(LIMIT_ROLLER, 1.5, abs(roller_z - body_face),
                            App.Vector(xr, hinge_y - 1.5, min(roller_z, body_face)))
        switches.append(body.fuse([roller, lever, post]).removeSplitter())
    return switches


def export_carriage_dxf(path=None):
    """Desarrollo 1:1 del carro, con las zonas de torsión marcadas."""
    face = carriage_flat_face()
    dxf = fuente_calor.Dxf()
    dxf.edges(face.Edges)
    half_w = CARRIAGE_EAR_WIDTH / 2
    for side in (1, -1):
        v = side * CARRIAGE_EAR_V
        for u in (CARRIAGE_WEB[0], CARRIAGE_TWIST_END):
            dxf.line(u, v - half_w, u, v + half_w, "TORSION")
    top = CARRIAGE_WEB[2] + 8
    dxf.text(CARRIAGE_FINGER[0], top + 14, "CARRO acero %g mm - desarrollo" % CARRIAGE_T, 4.0)
    dxf.text(CARRIAGE_FINGER[0], top + 8, "OREJAS: torsion de 90 grados entre las lineas TORSION (%g mm)"
             % (CARRIAGE_WEB[0] - CARRIAGE_TWIST_END), 3.0)
    dxf.text(CARRIAGE_FINGER[0], top + 2, "agujero %g para la tuerca T8, 4 x %g en cuadro de %g"
             % (T8_HOLE, T8_SCREW_HOLE, T8_SCREW_SQUARE), 3.0)
    path = path or CARRIAGE_DXF_PATH
    dxf.save(path)
    return path


def precise_overrides():
    """Return replacement shapes keyed by editable component name."""

    axes = AXIS_ZS
    overrides = {"camara_referencia": make_chamber()}
    for index, axis_z in enumerate(axes, start=1):
        overrides["cuna_brazo_bandeja_%d" % index] = [make_cuna(axis_z)]
        overrides["soporte_KL08_%d_izquierda" % index] = [
            make_kl08_support(axis_z, "izquierda")
        ]
        overrides["soporte_KL08_%d_derecha" % index] = [
            make_kl08_support(axis_z, "derecha")
        ]
    overrides["husillo_8mm_400mm"] = [make_threaded_screw()]
    overrides["soporte_KP08_superior"] = [make_kp08_support(KP08_UPPER_Z)]
    overrides["soporte_KP08_inferior"] = [make_kp08_support(KP08_LOWER_Z)]
    overrides["acople_8x8_motor"] = [make_8x8_coupling()]
    overrides["varilla_tres_bujes_tres_pernos"] = [make_flat_linkage()]
    overrides["plenum_superior_ventilador"] = [make_fan_support()]
    overrides["deflector_inferior_bandejas_0p5mm"] = make_deflector()
    overrides["carro_plegado_corredera_perno"] = make_carriage()
    overrides["dos_finales_de_carrera"] = make_limit_switches()
    return overrides


def component_properties(component, name):
    if name == "plenum_superior_ventilador":
        component.Label = "Ventilador Ø160 / chapa soporte inclinada"
        component.Descripcion = "Borde superior a 80 mm puerta y techo; borde inferior a 250 mm puerta y 150 mm techo; ventilador centrado bajo la chapa"
        for prop, value in (("DiametroVentilador", FAN_DIAMETER), ("EspesorVentiladorProvisional", FAN_DEPTH),
                            ("BordeSuperiorDesdePuerta", FAN_UPPER_FROM_DOOR), ("BordeInferiorDesdePuerta", FAN_LOWER_FROM_DOOR),
                            ("BordeInferiorDesdeTecho", FAN_LOWER_FROM_ROOF), ("AnchoChapaProvisional", FAN_SUPPORT_WIDTH),
                            ("EspesorChapaProvisional", FAN_SUPPORT_THICKNESS), ("LargoInclinadoChapa", FAN_SUPPORT_LENGTH)):
            add_property(component, "App::PropertyLength", prop, "Ventilador y soporte", value)
        add_property(component, "App::PropertyAngle", "InclinacionRespectoTecho", "Ventilador y soporte", FAN_SUPPORT_ANGLE)
    if name.startswith("cuna_brazo_bandeja_") or name == "varilla_tres_bujes_tres_pernos":
        add_property(component, "App::PropertyLength", "EspesorAcero", "Cotas mecánicas", STEEL_THICKNESS)
        if name.startswith("cuna_"):
            add_property(component, "App::PropertyLength", "AlaPerfilL", "Cotas mecánicas", CUNA_LEG)
        else:
            add_property(component, "App::PropertyLength", "BrazoPalanca", "Cotas mecánicas", LINKAGE_ARM)
            add_property(component, "App::PropertyLength", "AnchoPlanchuela", "Cotas mecánicas", LINKAGE_WIDTH)
            add_property(component, "App::PropertyLength", "LargoPlanchuela", "Cotas mecánicas", LINKAGE_LENGTH)
    if name == "husillo_8mm_400mm":
        add_property(component, "App::PropertyLength", "Diametro", "Cotas mecánicas", SCREW_DIAMETER)
        add_property(component, "App::PropertyLength", "Longitud", "Cotas mecánicas", SCREW_LENGTH)
        add_property(component, "App::PropertyLength", "InicioDesdeTecho", "Posicionamiento", SCREW_START_FROM_ROOF)
        add_property(component, "App::PropertyLength", "ZInicio", "Posicionamiento", SCREW_BOTTOM_Z)
        add_property(component, "App::PropertyLength", "ZFin", "Posicionamiento", SCREW_TOP_Z)
    elif name == "soporte_KP08_superior":
        add_property(component, "App::PropertyLength", "DistanciaDesdeTecho", "Posicionamiento", KP08_UPPER_FROM_ROOF)
        add_property(component, "App::PropertyLength", "CentroZ", "Posicionamiento", KP08_UPPER_Z)
        add_property(component, "App::PropertyLength", "DiametroEje", "Cotas mecánicas", SCREW_DIAMETER)
    elif name == "soporte_KP08_inferior":
        add_property(component, "App::PropertyLength", "DistanciaDesdeTecho", "Posicionamiento", KP08_LOWER_FROM_ROOF)
        add_property(component, "App::PropertyLength", "CentroZ", "Posicionamiento", KP08_LOWER_Z)
        add_property(component, "App::PropertyLength", "DiametroEje", "Cotas mecánicas", SCREW_DIAMETER)
    elif name == "acople_8x8_motor":
        add_property(component, "App::PropertyLength", "DiametroHusillo", "Cotas mecánicas", SCREW_DIAMETER)
        add_property(component, "App::PropertyLength", "DiametroMotor", "Cotas mecánicas", SCREW_DIAMETER)
        add_property(component, "App::PropertyLength", "CentroZ", "Posicionamiento", COUPLING_CENTER_Z)


def build():
    if fuente_calor.CHAMBER_WIDTH != CHAMBER_WIDTH:
        raise RuntimeError("fuente_calor.CHAMBER_WIDTH no coincide con el ancho de la cámara")
    template = source_component_shapes()
    # Locate the source axes rather than accumulating offsets on each rebuild.
    for index, axis_z in enumerate(AXIS_ZS, start=1):
        axis = Part.makeCompound(template["eje_bandeja_%d" % index]).BoundBox
        delta = App.Vector(0, PIVOT_Y - (axis.YMin + axis.YMax) / 2.0,
                           axis_z - (axis.ZMin + axis.ZMax) / 2.0)
        for prefix in ("eje_bandeja_", "bandeja_", "cuna_brazo_bandeja_"):
            for shape in template[prefix + str(index)]:
                shape.translate(delta)
    overrides = precise_overrides()
    doc = App.newDocument("LibreIncu_Rediseno_Despiece")

    root = doc.addObject("App::Part", "despiece_libreincu")
    root.Label = "LibreIncu rediseño — despiece editable preciso"
    add_property(root, "App::PropertyString", "TipoEntrega", "Documentación", "Despiece editable en FreeCAD con datums mecánicos actualizados")
    add_property(root, "App::PropertyString", "FuentePlantilla", "Documentación", os.path.relpath(TEMPLATE_FCSTD_PATH, BASE_DIR))
    add_property(root, "App::PropertyString", "AcopleImportado", "Documentación", "vendor/beam_coupling_bore8_to_8.step; SHA-256 verificado")
    add_property(root, "App::PropertyString", "SistemaRotacion", "Documentación", "Husillo vertical Ø8 mm con KP08; bandejas con KFL08/KL08 ovalados")
    add_property(root, "App::PropertyString", "DimensionesCamara", "Documentación", "%g mm ancho libre x %g mm profundidad x %g mm alto" % (CHAMBER_WIDTH, CHAMBER_DEPTH, CHAMBER_HEIGHT))
    add_property(root, "App::PropertyString", "DatumsMecanicos", "Documentación", "Husillo x=%g y=%g z=%g..%g; KP08 z=%g/%g; ejes y=%g z=%s" % (
        SCREW_X, SCREW_Y, SCREW_BOTTOM_Z, SCREW_TOP_Z, KP08_UPPER_Z, KP08_LOWER_Z, PIVOT_Y, "/".join("%g" % z for z in AXIS_ZS)))
    add_property(root, "App::PropertyString", "PendienteMedicion", "Documentación", "Carro y finales de carrera pendientes de ajuste; confirmar planchuela 20x260, largos de cunas y posición lateral del vínculo, diámetros de pernos/bujes")
    add_property(root, "App::PropertyString", "STEPNeutral", "Documentación", os.path.basename(PRECISO_STEP_PATH))

    total_leaves = 0
    for index, (name, label, family, description) in enumerate(COMPONENTS):
        component = doc.addObject("App::Part", name)
        component.Label = label
        root.addObject(component)
        add_property(component, "App::PropertyString", "Familia", "Identificación", family)
        add_property(component, "App::PropertyString", "Descripcion", "Identificación", description)
        add_property(component, "App::PropertyInteger", "IndiceSTEP", "Identificación", index)
        add_property(component, "App::PropertyInteger", "CantidadPiezas", "Identificación", 0)
        component_properties(component, name)
        if family.startswith("Bandeja "):
            tray_index = int(family.split()[-1]) - 1
            add_property(component, "App::PropertyLength", "EjeDesdeTecho", "Posicionamiento", CHAMBER_HEIGHT - AXIS_ZS[tray_index])
            add_property(component, "App::PropertyLength", "EjeDesdeFondo", "Posicionamiento", PIVOT_Y)
        if name in ("husillo_8mm_400mm", "soporte_KP08_superior", "soporte_KP08_inferior", "acople_8x8_motor"):
            add_property(component, "App::PropertyLength", "EjeDesdeLateral", "Posicionamiento", SCREW_FROM_SIDE)
            add_property(component, "App::PropertyLength", "EjeDesdeFondo", "Posicionamiento", SCREW_Y)

        shapes = overrides.get(name, template.get(name, []))
        if not shapes:
            raise RuntimeError("No hay geometría para el componente %s" % name)
        leaves = []
        for shape in shapes:
            leaves.extend(leaf_solids(shape))
        if name == "camara_referencia" and CHAMBER_OMIT_LEFT_WALL:
            leaves = [leaf for leaf in leaves if leaf.BoundBox.XMax > 0.0]
        component.CantidadPiezas = len(leaves)
        total_leaves += len(leaves)
        color = COLORS.get(family, (0.75, 0.75, 0.75))
        for leaf_index, leaf in enumerate(leaves, start=1):
            obj = doc.addObject("Part::Feature", "%s_pieza_%03d" % (name, leaf_index))
            obj.Label = "%s / pieza %03d" % (label, leaf_index)
            obj.Shape = leaf
            if obj.Name in HAND_PLACEMENTS:
                base, quaternion = HAND_PLACEMENTS[obj.Name]
                obj.Placement = App.Placement(App.Vector(*base), App.Rotation(*quaternion))
            component.addObject(obj)
            add_property(obj, "App::PropertyString", "Componente", "Identificación", name)
            add_property(obj, "App::PropertyString", "Familia", "Identificación", family)
            add_property(obj, "App::PropertyInteger", "IndiceSTEP", "Identificación", index)
            add_property(obj, "App::PropertyInteger", "IndicePieza", "Identificación", leaf_index)
            add_property(obj, "App::PropertyString", "EditableComo", "Identificación", "Part::Feature independiente; posición global conservada")
            if obj.ViewObject is not None:
                obj.ViewObject.ShapeColor = color
                obj.ViewObject.LineColor = (0.18, 0.18, 0.18)

    fuente_calor.add_to_document(doc, root, fuente_calor.chamber_origin())

    add_property(root, "App::PropertyInteger", "Subconjuntos", "Documentación", len(COMPONENTS))
    add_property(root, "App::PropertyInteger", "PiezasFragmentadas", "Documentación", total_leaves)
    doc.recompute()

    features = [
        obj for obj in doc.Objects
        if obj.TypeId == "Part::Feature" and not obj.Shape.isNull()
    ]
    Part.export(features, PRECISO_STEP_PATH)
    doc.saveAs(FCSTD_PATH)
    print("FCStd generado: %s" % FCSTD_PATH)
    print("STEP preciso generado: %s" % PRECISO_STEP_PATH)
    print("DXF del deflector generado: %s" % export_deflector_dxf())
    print("DXF del carro generado: %s" % export_carriage_dxf())
    print("Subconjuntos: %d; piezas fragmentadas: %d" % (len(COMPONENTS), total_leaves))
    return doc


if __name__ == "__main__":
    build()
