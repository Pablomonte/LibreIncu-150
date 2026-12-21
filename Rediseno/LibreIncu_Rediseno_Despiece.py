"""Genera el despiece editable de LibreIncu v3 en FreeCAD.

Parte de la plantilla vendor/despiece_base.FCStd (bandejas y ejes) y
reconstruye con cotas explícitas el mueble con cajón superior y su contenido,
el mecanismo de rotación, el soporte del ventilador, el deflector y el carro
del husillo. La fuente de calor la agrega fuente_calor.py.

Salidas: el FCStd editable, un STEP plano del conjunto (con colores si corre con interfaz) y el desarrollo del
deflector (Deflector_Aire.dxf). Cotas en mm;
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
CHAMBER_WIDTH = 464.0  # [U] entre las caras interiores de los laterales
CHAMBER_DEPTH = 500.0
CHAMBER_HEIGHT = 974.0  # [U] del piso (tapa inferior) a la cara inferior del techo divisor

# Mueble con cajón superior (mueble-cortes.pdf): MDF melamina de 18 mm. Los
# laterales van entre las tapas; el techo y el frente del cajón, entre los
# laterales; el fondo, atornillado por detrás; la puerta cubre la cámara y el
# canto del techo, no el frente del cajón.
BOARD_T = 18.0  # [U]
DRAWER_HEIGHT = 112.0  # [U] del techo a la tapa superior
ROOF_TOP_Z = CHAMBER_HEIGHT + BOARD_T  # cara superior del techo: piso del cajón
LID_Z = ROOF_TOP_Z + DRAWER_HEIGHT  # cara inferior de la tapa superior
DRAWER_DEPTH = CHAMBER_DEPTH - BOARD_T  # detrás del frente del cajón
CUT_LIST = {  # [U] pieza: (cantidad, medida), en mm, de mueble-cortes.pdf
    "Lateral": (2, (1104.0, 500.0)),
    "Tapa superior": (1, (500.0, 518.0)),
    "Tapa inferior": (1, (500.0, 500.0)),
    "Techo (divisor)": (1, (464.0, 500.0)),
    "Frente del cajón": (1, (464.0, 112.0)),
    "Fondo": (1, (500.0, 1122.0)),
    "Puerta": (1, (500.0, 1010.0)),
}
# Tapa superior con dos bisagras atrás [U]: van entre su canto trasero y la cara
# trasera del fondo, a LID_HINGE_FROM_SIDE de cada costado [S]. No se dibujan.
LID_HINGE_FROM_SIDE = 80.0  # [S]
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
KP08_BOSS_HALF = 7.5  # medio alto del cuerpo del KP08 sobre el eje (KP08_BOSS_HEIGHT / 2)

# Acople 8:8 (Ø24 x 32). Entre el KP08 superior y el techo hay 22,5 mm: el acople
# entra en un agujero pasante del techo [U] y queda COUPLING_KP08_GAP sobre el
# KP08. Se aprieta al eje del motor en el banco y baja con el motor por el
# agujero, que tapa la brida; el prisionero de abajo se aprieta desde la cámara.
COUPLING_LENGTH = 32.0  # vendor/beam_coupling_bore8_to_8.step
COUPLING_DIAMETER = 24.0
COUPLING_KP08_GAP = 0.5  # [S]
COUPLING_BOTTOM_Z = KP08_UPPER_Z + KP08_BOSS_HALF + COUPLING_KP08_GAP
COUPLING_CENTER_Z = COUPLING_BOTTOM_Z + COUPLING_LENGTH / 2.0
COUPLING_TOP_Z = COUPLING_BOTTOM_Z + COUPLING_LENGTH
ROOF_HOLE_DIAMETER = 28.0  # [U] pasante: eje del motor y acople

# Motorreductor SP 8-18 vertical en el cajón, sobre su brida de chapa de 0,5
# atornillada al techo; el eje Ø8 baja por brida y techo hasta el acople.
MOTOR_LENGTH = 110.0  # [U] largo total del motor sobre la brida
MOTOR_FLANGE_T = 0.5  # [U]
MOTOR_SHAFT_DIAMETER = 8.0  # [U] h5
MOTOR_SHAFT_LENGTH = 28.0  # [S] desde la cara de apoyo del motor; medir
MOTOR_SHAFT_GAP_MAX = 1.0  # [U] del extremo del eje al husillo
MOTOR_DIAMETER = 37.0  # [S] medir
MOTOR_SHAFT_OFFSET = 7.0  # [S] eje excéntrico hacia adentro (-X): un cuerpo coaxial de Ø37 no entra a 15 del lateral
MOTOR_FLANGE = (60.0, 37.0)  # [S] chapa ovalada: largo (en Y) y ancho; medir
MOTOR_FLANGE_HOLES = (48.0, 3.5)  # [S] entre centros (en Y) y diámetro; medir
MOTOR_X = SCREW_X - MOTOR_SHAFT_OFFSET  # eje del cuerpo del motor
MOTOR_SHAFT_END_Z = ROOF_TOP_Z + MOTOR_FLANGE_T - MOTOR_SHAFT_LENGTH

STEEL_THICKNESS = 3.2
CUNA_LEG = 10.0
CUNA_WIDTH = 408.0  # de cara exterior a cara exterior de los brazos
CUNA_FROM_SCREW_SIDE = 36.0  # [U] del brazo del husillo al lateral del husillo
CUNA_X_MAX = CHAMBER_WIDTH - CUNA_FROM_SCREW_SIDE
CUNA_X_MIN = CUNA_X_MAX - CUNA_WIDTH
CUNA_DEPTH = 400.0
# Muñones del eje: barra Ø8 cortada que pasa por el ala vertical del brazo, casi
# en su borde inferior, y va soldada. El eje no atraviesa la bandeja: cada muñón
# termina dentro de su KFL08, sin llegar al lateral.
CUNA_HOLE_FROM_BOTTOM = 4.5  # [S] centro del agujero sobre el borde inferior del ala
STUB_DIAMETER = 8.0
STUB_LENGTHS = {"izquierda": 22.0, "derecha": 38.0}  # [U] largo total, con los 3,2 del ala; derecha = lado del husillo
CUNA_RISE = CUNA_LEG - CUNA_HOLE_FROM_BOTTOM  # cuna y bandeja más altas que en la plantilla base
# Varilla de vínculo: en el brazo del husillo de cada cuna, un tornillo M4 x 25
# ajustado al ala con una tuerca; el rulemán R3ZZ va a presión en la planchuela,
# sobre el tornillo, y una tuerca autofrenante lo retiene. La cabeza queda
# adentro de la cuna, apoyada sobre el ala horizontal, así que el agujero va más
# alto que el del eje.
LINK_HOLE_FROM_BOTTOM = 6.8  # [S] centro del agujero sobre el borde inferior del ala: cabeza Ø7 sobre el ala de 3,2
LINK_HOLE_DIAMETER = 4.5
LINK_SCREW = (4.0, 25.0)  # M4 x 25: diámetro y largo bajo la cabeza
LINK_SCREW_HEAD = (7.0, 4.0)  # cabeza cilíndrica Allen M4: diámetro y alto
LINK_NUT = (7.0, 3.2)  # tuerca M4: entre caras y alto
LINK_LOCKNUT = (7.0, 5.0)  # tuerca autofrenante M4: entre caras y alto [S]
LINK_BEARING = (4.762, 12.7, 4.978)  # rulemán R3ZZ (3/16 x 1/2 x 0,196"): interior, exterior y ancho
LINK_Z_OFFSET = LINK_HOLE_FROM_BOTTOM - CUNA_HOLE_FROM_BOTTOM  # el tornillo queda sobre el eje de la bandeja
LINKAGE_ARM = 100.0
LINKAGE_Y = PIVOT_Y - LINKAGE_ARM
LINK_BEARING_X = CUNA_X_MAX + LINK_NUT[1]  # cara del rulemán del lado de la cuna, contra la tuerca
LINKAGE_X = LINK_BEARING_X + (LINK_BEARING[2] - STEEL_THICKNESS) / 2  # cara de la planchuela del lado de la cuna: rulemán centrado
LINKAGE_WIDTH = 20.0
LINKAGE_LENGTH = 260.0  # Interpretation of the supplied "20x26cm".
FAN_DIAMETER = 160.0  # Approximate measured diameter, nominal 6-inch fan.
FAN_DEPTH = 38.0  # Existing reference envelope, thickness not yet measured.
FAN_SUPPORT_THICKNESS = 0.5  # Existing upper sheet thickness, provisional.
FAN_SUPPORT_WIDTH = 494.0  # [U] desarrollo: el ancho de la cámara y una pestaña de cada lado
FAN_TAB = 15.0  # [U] pestañas plegadas hacia arriba contra los laterales, cortadas contra el techo
FAN_UPPER_FROM_DOOR = 80.0
FAN_LOWER_FROM_DOOR = 250.0
FAN_LOWER_FROM_ROOF = 150.0
FAN_SUPPORT_RUN = FAN_LOWER_FROM_DOOR - FAN_UPPER_FROM_DOOR
FAN_SUPPORT_LENGTH = math.hypot(FAN_SUPPORT_RUN, FAN_LOWER_FROM_ROOF)
FAN_SUPPORT_ANGLE = math.degrees(math.atan2(FAN_LOWER_FROM_ROOF, FAN_SUPPORT_RUN))
FAN_SHIFT_DOWN = 11.0  # [U] centro del ventilador desde el centro de la chapa, hacia el borde bajo: libra el techo

# KFL08 tray support dimensions read from the supplied catalog image.
# The user called these parts KL08; KFL08 is the catalog designation shown in
# the reference. H=48, L=27, A=8.5, J=37, N=4.8 and d=8 mm.
KFL08_PLATE_THICKNESS = 8.5
KFL08_PLATE_LENGTH = 48.0
KFL08_PLATE_HEIGHT = 27.0
KFL08_HOLE_CENTER_SPACING = 37.0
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
DEFLECTOR_SEGMENTS = (115.0, 60.0, 40.0)  # [U] paño vertical de 40: la bandeja inferior no lo roza
DEFLECTOR_INCLINATION = 20.0
DEFLECTOR_BENDS = (50.0, 20.0)
DEFLECTOR_THICKNESS = 0.5
DEFLECTOR_TAB = 15.0

# Carro del husillo: chapa plana de carro_portatuercas_corredera.FCStd, sin
# cambiar sus medidas. Desarrollo (fx, fy): ranura a lo largo de fx, orejas en
# fy = ±45. El cuello de cada oreja (|fy| entre CARRIAGE_TWIST) se tuerce 90°
# sobre el eje de la oreja y la oreja se pliega 90° hacia el fondo: en planta,
# el eje de la oreja queda en el plano de la ranura, que pasa por el husillo.
CARRIAGE_FLAT_PATH = os.path.join(BASE_DIR, "carro_portatuercas_corredera.FCStd")
CARRIAGE_TRAY = 3  # la bandeja superior es la única dentro del recorrido del husillo
CARRIAGE_TWIST = (17.0, 31.0)  # [S] el cuello se tuerce entre estas |fy|; en la segunda se pliega
CARRIAGE_TWIST_STEPS = 14
CARRIAGE_EAR_AXIS_FX = 68.0  # eje de las orejas (centro de los agujeros Ø10,5)
CARRIAGE_RING_FY = 45.0
CARRIAGE_NECK_FX = (57.1, 68.0)  # ancho del cuello en el desarrollo
CARRIAGE_SLOT_FX = (0.0, 53.0)  # recorrido del centro del perno en el desarrollo
CARRIAGE_T = 3.2  # espesor de la chapa; se verifica contra el FCStd
CARRIAGE_PIN_RADIUS = 180.0  # [S] distancia del perno al eje de la bandeja; medir
CARRIAGE_PIN_DIAMETER = 7.8  # la ranura mide 8 mm
CARRIAGE_PIN_RISE = 40.0  # el perno va soldado en una planchuela de la cuna que lo sube 40 mm sobre el eje
CARRIAGE_PLATE = (10.0, STEEL_THICKNESS)  # planchuela del perno: ancho, espesor [S]
CARRIAGE_WEB_X = SCREW_X + CARRIAGE_T / 2  # cara del alma del lado de la pared: plano medio en el husillo
CARRIAGE_Y0 = SCREW_Y + CARRIAGE_RING_FY - CARRIAGE_TWIST[1] - CARRIAGE_T  # eje de torsión: anillos en el husillo
CARRIAGE_SLOT = tuple(sorted(CARRIAGE_Y0 + CARRIAGE_EAR_AXIS_FX - fx for fx in CARRIAGE_SLOT_FX))  # Y del perno
T8_FLANGE_DIAMETER = 22.0
T8_FLANGE_THICKNESS = 3.5
T8_BODY_DIAMETER = 10.2
T8_LENGTH = 15.0

# Finales de carrera V-156-1C25 de plano contra el lateral, detrás del husillo,
# ubicados por el centro del rodillo (medidas de Pablo). Cuerpo de la serie
# V-15; palanca [S].
LIMIT_LOWER_ROLLER = (40.0, CHAMBER_HEIGHT - 350.0)  # Y desde el fondo, Z
LIMIT_UPPER_ROLLER = (40.0, CHAMBER_HEIGHT - 110.0)  # [S] Y igual que el de abajo
LIMIT_BODY = (10.3, 15.9, 27.8)  # X (espesor), Y, Z
LIMIT_BACK_GAP = 0.5  # del cuerpo al fondo
LIMIT_KP08_GAP = 1.0  # del final de abajo a la base del KP08 inferior
LIMIT_ROLLER = 4.8  # diámetro y ancho del rodillo
LIMIT_PRETRAVEL = 2.0  # [S] carrera del rodillo hasta que conmuta

# Reed de posición: contra el lateral del husillo, del lado del fondo del eje de
# la bandeja superior, sobre un taco; el imán va pegado a la cara exterior del
# brazo de esa cuna. Centros medidos por Pablo. Inclinación del largo del reed
# en el plano del lateral (+ sube hacia la puerta); None: en línea con el eje.
REED_TRAY = CARRIAGE_TRAY
REED_BODY = (27.0, 14.0, 9.0)  # largo, ancho, espesor (reed y su imán)
REED_CENTERS = (  # (nombre, función, desde el fondo, desde el techo, inclinación)
    ("A", "posición superior", 210.0, 210.0, -30.0),
    ("B", "posición inferior", 210.0, 305.0, None),
)
REED_SPACER = 10.0  # [S] taco bajo el reed: deja 8 mm entre reed e imán
MAGNET_FROM_AXIS = -55.0  # centro del imán desde el eje, hacia el fondo
MAGNET_FROM_TOP = REED_BODY[1] / 2  # canto del imán contra el borde superior del brazo

# Cajón superior (464 x 482 x 112): caja del tablero contra el frente, motor en
# la esquina del husillo y el fondo, caja de bomba y electroválvula atrás.
PANEL_BOX = (437.0, 285.0, 108.0)  # [U] caja estanca IP65 del tablero: X, Y, Z
PANEL_BOX_FRONT_GAP = 2.0  # [S] al frente del cajón; centrada a lo ancho
PUMP_BOX = (300.0, 180.0, 110.0)  # [S] caja estanca IP65 de bomba y electroválvula: X, Y, Z; elegir el modelo
PUMP_BOX_WALL = 3.0  # [S]
PUMP_BOX_ORIGIN = (8.0, 8.0)  # [S] esquina del lateral opuesto y el fondo
PUMP = (169.0, 98.0, 98.0)  # [U] bomba de 12 V de 98 x 169, acostada; [S] el tercer lado
PUMP_AT = (20.0, 20.0)  # [S] esquina de la bomba en la caja
VALVE = (85.0, 45.0, 70.0)  # [S] electroválvula de 12 V 1/2", bobina hacia arriba
VALVE_AT = (205.0, 50.0)  # [S]
ROOF_PASSES = {  # [S] pases por el techo: (X, Y) del centro y diámetro
    "cables": ((380.0, 130.0), 25.0),  # entre la caja de bomba, el motor y el tablero
    "manguera del aspersor": ((290.0, 30.0), 14.0),  # manguera de 10, por el piso de la caja de bomba
}
BACK_PASSES = {  # pases por el fondo: (X, Z) del centro y diámetro
    "desagote de la caja de bomba": ((60.0, ROOF_TOP_Z + 10.0), 20.0),  # [U] afuera por el fondo; [S] posición
    # [U] el cable de alimentación y la entrada de agua salen por el fondo; [S] posición y diámetro
    "cable de alimentación": ((360.0, ROOF_TOP_Z + 60.0), 14.0),  # entre la caja de bomba y el motor
    "entrada de agua": ((120.0, ROOF_TOP_Z + 55.0), 22.0),  # pasamuro de 1/2" (salida de tanque); manguera a la bomba, por la pared trasera de su caja
}

# Ajustes hechos a mano por Pablo en el dibujo.
CHAMBER_OMIT_LEFT_WALL = True  # sin el lateral izquierdo, para ver el interior
FURNITURE = "mueble"

AXIS_DESCRIPTION = ("Dos muñones Ø%g soldados a la cuna, terminan dentro de los KFL08: %g mm del lado opuesto "
                    "y %g mm del lado del husillo de largo total; eje z=%%g mm; y=%g mm" % (
                        STUB_DIAMETER, STUB_LENGTHS["izquierda"], STUB_LENGTHS["derecha"], PIVOT_Y))
CUNA_DESCRIPTION = ("Cuna de perfiles L%gx%gx%g; largo de brazos nominal %g mm pendiente de confirmar; agujeros Ø%g a "
                    "%g mm del borde inferior del ala" % (CUNA_LEG, CUNA_LEG, STEEL_THICKNESS, CUNA_DEPTH,
                                                         STUB_DIAMETER, CUNA_HOLE_FROM_BOTTOM))
KFL08_DESCRIPTION = "Brida de dos orejas KFL08, eje Ø8 mm, H48 x L27 x A8.5 mm, agujeros Ø4,8 a 37 mm"
KP08_DESCRIPTION = "Centro a %g mm del techo; z=%g mm"

COMPONENTS = [
    (FURNITURE, "Mueble con cajón superior", "Mueble", "MDF melamina %g mm; cámara %g x %g x %g mm; cajón %g x %g x %g mm" % (
        BOARD_T, CHAMBER_WIDTH, CHAMBER_DEPTH, CHAMBER_HEIGHT, CHAMBER_WIDTH, DRAWER_DEPTH, DRAWER_HEIGHT)),
    ("eje_bandeja_1", "Eje de bandeja 1", "Bandeja 1", AXIS_DESCRIPTION % AXIS_ZS[0]),
    ("bandeja_1", "Bandeja 1", "Bandeja 1", "Bandeja nominal 400 x 400 mm"),
    ("cuna_brazo_bandeja_1", "Cuna / brazos de bandeja 1", "Bandeja 1", CUNA_DESCRIPTION),
    ("soporte_KL08_1_izquierda", "Soporte KFL08/KL08 1 izquierda", "Bandeja 1", KFL08_DESCRIPTION),
    ("soporte_KL08_1_derecha", "Soporte KFL08/KL08 1 derecha", "Bandeja 1", KFL08_DESCRIPTION),
    ("eje_bandeja_2", "Eje de bandeja 2", "Bandeja 2", AXIS_DESCRIPTION % AXIS_ZS[1]),
    ("bandeja_2", "Bandeja 2", "Bandeja 2", "Bandeja nominal 400 x 400 mm"),
    ("cuna_brazo_bandeja_2", "Cuna / brazos de bandeja 2", "Bandeja 2", CUNA_DESCRIPTION),
    ("soporte_KL08_2_izquierda", "Soporte KFL08/KL08 2 izquierda", "Bandeja 2", KFL08_DESCRIPTION),
    ("soporte_KL08_2_derecha", "Soporte KFL08/KL08 2 derecha", "Bandeja 2", KFL08_DESCRIPTION),
    ("eje_bandeja_3", "Eje de bandeja 3", "Bandeja 3", AXIS_DESCRIPTION % AXIS_ZS[2]),
    ("bandeja_3", "Bandeja 3", "Bandeja 3", "Bandeja nominal 400 x 400 mm"),
    ("cuna_brazo_bandeja_3", "Cuna / brazos de bandeja 3", "Bandeja 3", CUNA_DESCRIPTION),
    ("soporte_KL08_3_izquierda", "Soporte KFL08/KL08 3 izquierda", "Bandeja 3", KFL08_DESCRIPTION),
    ("soporte_KL08_3_derecha", "Soporte KFL08/KL08 3 derecha", "Bandeja 3", KFL08_DESCRIPTION),
    ("husillo_8mm_400mm", "Husillo Ø8 x 400 mm", "Husillo", "Desde z=%g mm hasta z=%g mm; inicio a %g mm del techo" % (SCREW_BOTTOM_Z, SCREW_TOP_Z, SCREW_START_FROM_ROOF)),
    ("soporte_KP08_superior", "Soporte KP08 superior", "KP08", KP08_DESCRIPTION % (KP08_UPPER_FROM_ROOF, KP08_UPPER_Z)),
    ("soporte_KP08_inferior", "Soporte KP08 inferior", "KP08", KP08_DESCRIPTION % (KP08_LOWER_FROM_ROOF, KP08_LOWER_Z)),
    ("acople_8x8_motor", "Acople 8:8 y eje del motor", "Acople", "Modelo importado, %g sobre el KP08, en el agujero Ø%g del techo; eje del motor Ø%g, a %g mm del husillo" % (
        COUPLING_KP08_GAP, ROOF_HOLE_DIAMETER, MOTOR_SHAFT_DIAMETER, MOTOR_SHAFT_END_Z - SCREW_TOP_Z)),
    ("carro_plegado_corredera_perno", "Carro plegado / corredera / perno", "Husillo", "Chapa 3,2 mm de carro_portatuercas_corredera.FCStd con el alma en el plano del husillo; cuellos torcidos 90° y orejas plegadas hacia el fondo; tuerca T8 antijuego en dos mitades; perno soldado a la planchuela de la cuna de la bandeja 3, 40 mm sobre el eje, en la ranura"),
    ("dos_finales_de_carrera", "Dos finales de carrera", "Husillo", "V-156-1C25 de plano contra el lateral, detrás del husillo; las orejas del carro pisan los rodillos"),
    ("varilla_de_vinculo", "Varilla de vínculo y rulemanes", "Vínculo", "Planchuela interpretada %gx%gx%g con tres rulemanes R3ZZ a presión, en los tornillos M4 x 25 de las cunas; a %g mm del lateral del husillo" % (LINKAGE_WIDTH, LINKAGE_LENGTH, STEEL_THICKNESS, CHAMBER_WIDTH - LINKAGE_X)),
    ("plenum_superior_ventilador", "Plenum superior y ventilador", "Aire superior", "Conjunto superior independiente del deflector inferior"),
    ("deflector_inferior_bandejas_0p5mm", "Deflector inferior de bandejas", "Aire inferior", "Aluminio 0,5 mm; %g mm total / %g mm libres + lengüetas de %g mm plegadas hacia arriba; paño de %g mm a %g° hacia abajo, pliegues de %g° y %g°; paño superior vertical a %g mm del fondo; punto más bajo a %g mm del piso" % (
        CHAMBER_WIDTH + 2 * DEFLECTOR_TAB, CHAMBER_WIDTH, DEFLECTOR_TAB, DEFLECTOR_SEGMENTS[0],
        DEFLECTOR_INCLINATION, DEFLECTOR_BENDS[0], DEFLECTOR_BENDS[1], DEFLECTOR_UPRIGHT_GAP, DEFLECTOR_LOWEST_Z)),
    ("dos_reed", "Dos sensores reed", "Husillo", "Reed A (posición superior) y B (posición inferior), %g x %g x %g, sobre tacos de %g mm contra el lateral del husillo, del lado del fondo del eje de la bandeja superior; imán en el brazo de esa cuna, a %g mm del eje" % (
        REED_BODY[0], REED_BODY[1], REED_BODY[2], REED_SPACER, -MAGNET_FROM_AXIS)),
    ("motorreductor_SP8_18", "Motorreductor SP 8-18 y su brida", "Cajón", "Vertical sobre el techo, brida ovalada de chapa de %g; %g sobre el techo con la brida; Ø%g y brida [S]" % (
        MOTOR_FLANGE_T, MOTOR_LENGTH + MOTOR_FLANGE_T, MOTOR_DIAMETER)),
    ("caja_tablero", "Caja del tablero IP65 %g x %g x %g" % PANEL_BOX, "Cajón", "Tablero eléctrico y de control; contra el frente del cajón"),
    ("caja_bomba_electrovalvula", "Caja de bomba y electroválvula", "Cajón", "Caja IP65 %g x %g x %g [S] con la bomba de 12 V acostada y la electroválvula de 1/2\"; desagote afuera por el fondo" % PUMP_BOX),
]


# Colores por pieza, los mismos de la animación; las bandejas usan los de su familia.
COMPONENT_COLORS = {  # prefijo del componente: color sRGB
    FURNITURE: "#cfd6dd",
    "eje_bandeja_": "#9aa3ad",
    "cuna_brazo_bandeja_": "#5f6872",
    "soporte_KL08_": "#bfc5cb",
    "husillo_8mm_400mm": "#9aa3ad",
    "soporte_KP08_": "#bfc5cb",
    "acople_8x8_motor": "#c8473d",
    "carro_plegado_corredera_perno": "#2f343a",
    "dos_finales_de_carrera": "#d9442c",
    "varilla_de_vinculo": "#5f6872",
    "plenum_superior_ventilador": "#d3d9df",
    "deflector_inferior_bandejas_0p5mm": "#d3d9df",
    "dos_reed": "#eef0f2",
    "motorreductor_SP8_18": "#2a2e33",
    "caja_tablero": "#eef0f2",
    "caja_bomba_electrovalvula": "#eef0f2",
}
PIECE_COLORS = {  # piezas de otro material dentro de su componente
    "carro_plegado_corredera_perno_pieza_002": "#c99a3c",  # tuerca T8
    "carro_plegado_corredera_perno_pieza_003": "#c99a3c",
    "carro_plegado_corredera_perno_pieza_004": "#9aa3ad",  # perno
    "plenum_superior_ventilador_pieza_002": "#2a2e33",  # ventilador
    "cuna_brazo_bandeja_%d_pieza_002" % REED_TRAY: "#eef0f2",  # imán de los reed
    "varilla_de_vinculo_pieza_002": "#bfc5cb",  # rulemanes
    "varilla_de_vinculo_pieza_003": "#bfc5cb",
    "varilla_de_vinculo_pieza_004": "#bfc5cb",
    "dos_reed_pieza_001": "#c9a46a",  # tacos
    "dos_reed_pieza_003": "#c9a46a",
    "motorreductor_SP8_18_pieza_001": "#9aa3ad",  # brida
    "caja_bomba_electrovalvula_pieza_002": "#2a2e33",  # bomba
    "caja_bomba_electrovalvula_pieza_003": "#2a2e33",  # electroválvula
}
for _tray in range(1, len(AXIS_ZS) + 1):  # tornillo, tuerca y autofrenante de la varilla, después de la cuna (y del imán)
    for _piece in range(3 if _tray == REED_TRAY else 2, (3 if _tray == REED_TRAY else 2) + 3):
        PIECE_COLORS["cuna_brazo_bandeja_%d_pieza_%03d" % (_tray, _piece)] = "#9aa3ad"
WALL_TRANSPARENCY = 85  # placas del mueble, para ver adentro


def rgb(hex_color):
    return tuple(int(hex_color[i:i + 2], 16) / 255.0 for i in (1, 3, 5))


def piece_color(component_name, piece_name, family):
    if piece_name in PIECE_COLORS:
        return rgb(PIECE_COLORS[piece_name])
    for prefix, color in COMPONENT_COLORS.items():
        if component_name.startswith(prefix):
            return rgb(color)
    return COLORS.get(family, (0.75, 0.75, 0.75))


COLORS = {
    "Mueble": (0.72, 0.72, 0.72),
    "Cajón": (0.90, 0.90, 0.90),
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


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, App.Vector(x0, y0, z0))


def make_roof():
    """Techo divisor: agujero del eje del motor y el acople, y pases al cajón."""
    w, d, h, t = CHAMBER_WIDTH, CHAMBER_DEPTH, CHAMBER_HEIGHT, BOARD_T
    roof = box(0, w, 0, d, h, h + t)
    holes = [((SCREW_X, SCREW_Y), ROOF_HOLE_DIAMETER)] + list(ROOF_PASSES.values())
    for (x, y), dia in holes:
        roof = roof.cut(Part.makeCylinder(dia / 2.0, t + 2.0, App.Vector(x, y, h - 1.0)))
    return roof


def make_back():
    """Fondo con sus pases."""
    w, t = CHAMBER_WIDTH, BOARD_T
    back = box(-t, w + t, -t, 0, -t, LID_Z)
    for (x, z), dia in BACK_PASSES.values():
        back = back.cut(Part.makeCylinder(dia / 2.0, t + 2.0, App.Vector(x, -t - 1.0, z), App.Vector(0, 1, 0)))
    return back


def make_furniture():
    """Las 8 placas del mueble, (rótulo, sólido), con la cámara entre X = 0 y CHAMBER_WIDTH."""
    w, d, h, t = CHAMBER_WIDTH, CHAMBER_DEPTH, CHAMBER_HEIGHT, BOARD_T
    return [
        ("Lateral opuesto", box(-t, 0, 0, d, 0, LID_Z)),
        ("Lateral del husillo", box(w, w + t, 0, d, 0, LID_Z)),
        ("Tapa inferior", box(-t, w + t, 0, d, -t, 0)),
        ("Techo (divisor)", make_roof()),
        ("Frente del cajón", box(0, w, d - t, d, ROOF_TOP_Z, LID_Z)),
        ("Tapa superior", box(-t, w + t, -t, d, LID_Z, LID_Z + t)),
        ("Fondo", make_back()),
        ("Puerta", box(-t, w + t, d, d + t, -t, ROOF_TOP_Z)),
    ]


def check_furniture(boards):
    """Cada placa mide lo que dice la lista de corte y el exterior da 500 x 536 x 1140."""
    found = {}
    for label, shape in boards:
        b = shape.BoundBox
        sizes = sorted((b.XLength, b.YLength, b.ZLength))
        if abs(sizes[0] - BOARD_T) > 1e-6:
            raise RuntimeError("%s no tiene %g mm de espesor" % (label, BOARD_T))
        key = "Lateral" if label.startswith("Lateral") else label
        found.setdefault(key, []).append(tuple(sizes[1:]))
    for key, (count, size) in CUT_LIST.items():
        got = found.get(key, [])
        if len(got) != count or any(abs(a - b) > 1e-6 for g in got for a, b in zip(g, sorted(size))):
            raise RuntimeError("%s: el modelo da %s y la lista de corte %d x %s" % (key, got, count, size))
    outer = Part.makeCompound([shape for _, shape in boards]).BoundBox
    return outer.XLength, outer.YLength, outer.ZLength


def make_motor():
    """Brida ovalada sobre el techo y cuerpo del motor; el eje está en el acople."""
    fl, fw = MOTOR_FLANGE
    z0 = ROOF_TOP_Z
    flange = box(MOTOR_X - fw / 2.0, MOTOR_X + fw / 2.0, SCREW_Y - (fl - fw) / 2.0, SCREW_Y + (fl - fw) / 2.0,
                 z0, z0 + MOTOR_FLANGE_T)
    for dy in (-1, 1):
        flange = flange.fuse(Part.makeCylinder(fw / 2.0, MOTOR_FLANGE_T,
                                               App.Vector(MOTOR_X, SCREW_Y + dy * (fl - fw) / 2.0, z0)))
    for x, y, dia in ((SCREW_X, SCREW_Y, MOTOR_SHAFT_DIAMETER),
                      (MOTOR_X, SCREW_Y - MOTOR_FLANGE_HOLES[0] / 2.0, MOTOR_FLANGE_HOLES[1]),
                      (MOTOR_X, SCREW_Y + MOTOR_FLANGE_HOLES[0] / 2.0, MOTOR_FLANGE_HOLES[1])):
        flange = flange.cut(Part.makeCylinder(dia / 2.0, MOTOR_FLANGE_T + 2.0, App.Vector(x, y, z0 - 1.0)))
    body = Part.makeCylinder(MOTOR_DIAMETER / 2.0, MOTOR_LENGTH, App.Vector(MOTOR_X, SCREW_Y, z0 + MOTOR_FLANGE_T))
    return [flange.removeSplitter(), body]


def panel_box_origin():
    return (CHAMBER_WIDTH - PANEL_BOX[0]) / 2.0, DRAWER_DEPTH - PANEL_BOX_FRONT_GAP - PANEL_BOX[1]


def make_panel_box():
    x0, y0 = panel_box_origin()
    return box(x0, x0 + PANEL_BOX[0], y0, y0 + PANEL_BOX[1], ROOF_TOP_Z, ROOF_TOP_Z + PANEL_BOX[2])


def make_pump_box():
    """Caja hueca, bomba acostada y electroválvula apoyadas en su piso."""
    (x0, y0), (lx, ly, lz), t = PUMP_BOX_ORIGIN, PUMP_BOX, PUMP_BOX_WALL
    z0 = ROOF_TOP_Z
    shell = box(x0, x0 + lx, y0, y0 + ly, z0, z0 + lz).cut(
        box(x0 + t, x0 + lx - t, y0 + t, y0 + ly - t, z0 + t, z0 + lz - t))
    floor = z0 + t
    pump = box(x0 + PUMP_AT[0], x0 + PUMP_AT[0] + PUMP[0], y0 + PUMP_AT[1], y0 + PUMP_AT[1] + PUMP[1],
               floor, floor + PUMP[2])
    valve = box(x0 + VALVE_AT[0], x0 + VALVE_AT[0] + VALVE[0], y0 + VALVE_AT[1], y0 + VALVE_AT[1] + VALVE[1],
                floor, floor + VALVE[2])
    return [shell, pump, valve]


def make_kl08_support(center_z, side):
    """KFL08 de catálogo: brida de dos orejas (cuerpo Ø27, orejas R5,5), agujeros a 37 mm uno sobre otro."""

    x = 0.0 if side == "izquierda" else CHAMBER_WIDTH - KFL08_PLATE_THICKNESS
    y = PIVOT_Y
    t = KFL08_PLATE_THICKNESS
    R = KFL08_PLATE_HEIGHT / 2.0  # cuerpo redondo, L = 27
    d = KFL08_HOLE_CENTER_SPACING / 2.0  # J / 2
    r = (KFL08_PLATE_LENGTH - KFL08_HOLE_CENTER_SPACING) / 2.0  # orejas: H = J + 2 r
    sb = (R - r) / d  # tangente exterior entre el cuerpo y cada oreja
    cb = math.sqrt(1.0 - sb * sb)
    axis = App.Vector(1, 0, 0)
    plate = Part.makeCylinder(R, t, App.Vector(x, y, center_z), axis)
    for k in (1, -1):
        ear_z = center_z + k * d
        plate = plate.fuse(Part.makeCylinder(r, t, App.Vector(x, y, ear_z), axis))
        pts = [App.Vector(x, y + sy * R * cb, center_z + k * R * sb) for sy in (1, -1)]
        pts += [App.Vector(x, y - sy * r * cb, ear_z + k * r * sb) for sy in (1, -1)]
        web = Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(App.Vector(t, 0, 0))
        plate = plate.fuse(web)
    support = plate.cut(
        Part.makeCylinder(
            KFL08_BORE_DIAMETER / 2.0,
            t + 2.0,
            App.Vector(x - 1.0, y, center_z),
            axis,
        )
    )
    for hole_z in (center_z - d, center_z + d):
        support = support.cut(
            Part.makeCylinder(
                KFL08_MOUNT_HOLE_DIAMETER / 2.0,
                t + 2.0,
                App.Vector(x - 1.0, y, hole_z),
                axis,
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
    # that axis into Z and place its centre at COUPLING_CENTER_Z.
    coupling.Placement = App.Placement(
        App.Vector(SCREW_X, SCREW_Y, COUPLING_CENTER_Z),
        App.Rotation(App.Vector(0, 1, 0), 90),
    )
    # Eje del motor: de la cara de apoyo del motor (sobre la brida) hacia abajo.
    motor_shaft = Part.makeCylinder(
        MOTOR_SHAFT_DIAMETER / 2.0,
        MOTOR_SHAFT_LENGTH,
        App.Vector(SCREW_X, SCREW_Y, MOTOR_SHAFT_END_Z),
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


def cuna_bottom(center_z):
    """Cara de abajo de la cuna: los agujeros del eje quedan casi en el borde inferior del ala."""
    return center_z - CUNA_HOLE_FROM_BOTTOM


def stub_out(side):
    """Largo del muñón del eje afuera de la cuna (el resto pasa por el ala): termina dentro del KFL08."""
    return STUB_LENGTHS[side] - STEEL_THICKNESS


def stub_end_gap(side):
    """Del extremo del muñón al lateral de su lado."""
    if side == "izquierda":
        return CUNA_X_MIN - stub_out(side)
    return CHAMBER_WIDTH - (CUNA_X_MAX + stub_out(side))


def make_stub(y, z, side, out=None):
    """Barra Ø8 desde la cara interior del ala vertical hasta `out` afuera de la cuna (muñón si no se da)."""
    out = stub_out(side) if out is None else out
    if side == "izquierda":
        x0 = CUNA_X_MIN - out
    else:
        x0 = CUNA_X_MAX - STEEL_THICKNESS
    return Part.makeCylinder(STUB_DIAMETER / 2.0, out + STEEL_THICKNESS, App.Vector(x0, y, z),
                             App.Vector(1, 0, 0))


def carriage_pin_point():
    """(Y, Z) del perno del carro con la bandeja horizontal."""
    return PIVOT_Y - CARRIAGE_PIN_RADIUS, AXIS_ZS[CARRIAGE_TRAY - 1] + CARRIAGE_PIN_RISE


def make_cuna(center_z, index):
    """Four L10x10x3.2 profiles joined into a cradle; nominal 400 mm depth.

    Agujeros Ø8 en el ala vertical para los muñones del eje (los dos brazos) y
    Ø4,5 para el tornillo de la varilla (brazo del husillo). La cuna del carro
    lleva soldada la planchuela del perno.
    """
    t, leg = STEEL_THICKNESS, CUNA_LEG
    y0 = PIVOT_Y - CUNA_DEPTH / 2.0
    z0 = cuna_bottom(center_z)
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
    for y, x0, z, d in ((PIVOT_Y, CUNA_X_MIN - 1.0, center_z, STUB_DIAMETER),
                        (PIVOT_Y, CUNA_X_MAX - t, center_z, STUB_DIAMETER),
                        (LINKAGE_Y, CUNA_X_MAX - t - 1.0, center_z + LINK_Z_OFFSET, LINK_HOLE_DIAMETER)):
        result = result.cut(Part.makeCylinder(d / 2.0, t + 2.0, App.Vector(x0, y, z), App.Vector(1, 0, 0)))
    if index == CARRIAGE_TRAY:
        pin_y, pin_z = carriage_pin_point()
        w, pt = CARRIAGE_PLATE
        plate = Part.makeBox(pt, w, pin_z - z0, App.Vector(CUNA_X_MAX, pin_y - w / 2.0, z0))
        plate = plate.fuse(Part.makeCylinder(w / 2.0, pt, App.Vector(CUNA_X_MAX, pin_y, pin_z),
                                             App.Vector(1, 0, 0)))
        result = result.fuse(plate)
    return result.removeSplitter()


def make_hex_nut(x0, y, z, across_flats, height, bore):
    """Tuerca hexagonal con el eje en X, desde x0 hacia +X."""
    r = across_flats / math.sqrt(3.0)
    pts = [App.Vector(x0, y + r * math.cos(math.radians(a)), z + r * math.sin(math.radians(a)))
           for a in range(0, 360, 60)]
    nut = Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(App.Vector(height, 0, 0))
    return nut.cut(Part.makeCylinder(bore / 2.0, height + 2.0, App.Vector(x0 - 1.0, y, z), App.Vector(1, 0, 0)))


def link_hardware(axis_z):
    """Tornillo M4 x 25, tuerca y autofrenante de la varilla en el brazo del husillo de una cuna.

    Van con la cuna: giran con ella alrededor del eje. El rulemán es de la varilla.
    """
    y, z, ax = LINKAGE_Y, axis_z + LINK_Z_OFFSET, App.Vector(1, 0, 0)
    inner = CUNA_X_MAX - STEEL_THICKNESS  # cara interior del ala vertical
    (d, length), (hd, hh) = LINK_SCREW, LINK_SCREW_HEAD
    screw = Part.makeCylinder(hd / 2.0, hh, App.Vector(inner - hh, y, z), ax)
    screw = screw.fuse(Part.makeCylinder(d / 2.0, length, App.Vector(inner, y, z), ax)).removeSplitter()
    nut = make_hex_nut(CUNA_X_MAX, y, z, LINK_NUT[0], LINK_NUT[1], d)
    locknut = make_hex_nut(LINK_BEARING_X + LINK_BEARING[2], y, z, LINK_LOCKNUT[0], LINK_LOCKNUT[1], d)
    return [("Tornillo M4 x 25 de la varilla", screw), ("Tuerca M4 de la varilla", nut),
            ("Tuerca autofrenante M4 de la varilla", locknut)]


def make_flat_linkage():
    """Planchuela 20 x 260 x 3,2 con tres rulemanes R3ZZ a presión, centrados en su espesor.

    Los agujeros Ø12,7 quedan a la altura de los tornillos de las cunas, a TRAY_AXIS_SPACING.
    """
    z0 = (AXIS_ZS[0] + AXIS_ZS[-1] - LINKAGE_LENGTH) / 2.0 + LINK_Z_OFFSET
    strip = Part.makeBox(STEEL_THICKNESS, LINKAGE_WIDTH, LINKAGE_LENGTH,
                         App.Vector(LINKAGE_X, LINKAGE_Y - LINKAGE_WIDTH / 2.0, z0))
    bore, outer, width = LINK_BEARING
    ax = App.Vector(1, 0, 0)
    bearings = []
    for axis_z in AXIS_ZS:
        z = axis_z + LINK_Z_OFFSET
        strip = strip.cut(Part.makeCylinder(outer / 2.0, STEEL_THICKNESS + 2,
                                            App.Vector(LINKAGE_X - 1, LINKAGE_Y, z), ax))
        ring = Part.makeCylinder(outer / 2.0, width, App.Vector(LINK_BEARING_X, LINKAGE_Y, z), ax)
        ring = ring.cut(Part.makeCylinder(bore / 2.0, width + 2, App.Vector(LINK_BEARING_X - 1, LINKAGE_Y, z), ax))
        bearings.append(("Rulemán R3ZZ de la varilla", ring))
    return [("Varilla de vínculo", strip.removeSplitter())] + bearings


def make_fan_support():
    """Chapa inclinada entre los laterales, ubicada por sus bordes medidos.

    Una pestaña de FAN_TAB sube contra cada lateral desde la cara de arriba y se
    corta contra el techo. El ventilador pasa por la abertura y sube FAN_DEPTH
    desde la cara de abajo, como lo ubicó Pablo a mano, corrido FAN_SHIFT_DOWN
    del centro de la chapa hacia el borde bajo para librar el techo.
    """
    width, length, t = FAN_SUPPORT_WIDTH - 2 * FAN_TAB, FAN_SUPPORT_LENGTH, FAN_SUPPORT_THICKNESS
    sheet = Part.makeBox(width, length, t, App.Vector(-width / 2, 0, -t))
    for x0 in (-width / 2, width / 2 - t):
        sheet = sheet.fuse(Part.makeBox(t, length, FAN_TAB + t, App.Vector(x0, 0, -t)))
    opening = Part.makeCylinder(FAN_DIAMETER / 2, t + 2,
                               App.Vector(0, length / 2 - FAN_SHIFT_DOWN, -t - 1))
    sheet = sheet.cut(opening)
    fan = Part.makeCylinder(FAN_DIAMETER / 2, FAN_DEPTH,
                           App.Vector(0, length / 2 - FAN_SHIFT_DOWN, -t), App.Vector(0, 0, 1))
    for shape in (sheet, fan):
        shape.rotate(App.Vector(), App.Vector(1, 0, 0), FAN_SUPPORT_ANGLE)
        shape.translate(App.Vector(CHAMBER_WIDTH / 2,
                                  CHAMBER_DEPTH - FAN_LOWER_FROM_DOOR,
                                  CHAMBER_HEIGHT - FAN_LOWER_FROM_ROOF))
    sheet = sheet.common(box(-1, CHAMBER_WIDTH + 1, 0, CHAMBER_DEPTH, 0, CHAMBER_HEIGHT)).removeSplitter()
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


def make_carriage():
    """Carro, tuerca T8 antijuego y perno de la cuna, con la bandeja horizontal.

    El alma queda vertical, con su plano medio en el husillo y la ranura
    horizontal hacia el eje de la bandeja. Cada cuello se tuerce 90° sobre el
    eje de su oreja y la oreja se pliega 90° hacia el fondo, horizontal y
    centrada en el husillo.
    """
    source = App.openDocument(CARRIAGE_FLAT_PATH, True)
    try:
        flat = source.getObject("Body").Shape.copy()
    finally:
        App.closeDocument(source.Name)
    t = flat.BoundBox.ZLength
    if abs(t - CARRIAGE_T) > 0.01:
        raise RuntimeError("La chapa del carro mide %.2f mm, se esperaba %.2f" % (t, CARRIAGE_T))
    axis_z = carriage_pin_point()[1]  # altura del carro: la del perno, con la bandeja horizontal
    f0, f1 = CARRIAGE_TWIST
    ax = CARRIAGE_EAR_AXIS_FX
    y0 = CARRIAGE_Y0
    big = 400.0

    def band(fy_a, fy_b):
        return flat.common(Part.makeBox(big, fy_b - fy_a, big, App.Vector(-big / 2, fy_a, -big / 2)))

    def mat(rows):
        return App.Matrix(*(rows[0] + rows[1] + rows[2] + (0, 0, 0, 1)))

    # Alma: X = cara - fz, Y = y0 + eje - fx, Z = eje de la bandeja + fy
    web = band(-f0, f0).transformed(mat(((0, 0, -1, CARRIAGE_WEB_X), (-1, 0, 0, y0 + ax), (0, 1, 0, axis_z))))
    parts = [web]
    for side in (1, -1):
        # Oreja plegada hacia el fondo, horizontal, centrada en el husillo:
        # X = husillo + (eje - fx), Y = y0 + t - (|fy| - f1), Z = eje ± f1 hacia afuera
        ear = band(f1, big) if side > 0 else band(-big, -f1)
        parts.append(ear.transformed(mat((
            (-1, 0, 0, SCREW_X + ax),
            (0, -side, 0, y0 + t + f1),
            (0, 0, side, axis_z + side * f1)))))
        # Cuello torcido: secciones del cuello girando de 0 a 90° sobre el eje de la
        # oreja; termina en la mitad del espesor de la oreja, como en el pliegue.
        sections = []
        for k in range(CARRIAGE_TWIST_STEPS + 1):
            f = k / CARRIAGE_TWIST_STEPS
            theta = -math.radians(90.0 * f)
            z = axis_z + side * (f0 + (f1 + t / 2 - f0) * f)
            pts = []
            for fx, fz in ((CARRIAGE_NECK_FX[0], 0.0), (CARRIAGE_NECK_FX[1], 0.0),
                           (CARRIAGE_NECK_FX[1], t), (CARRIAGE_NECK_FX[0], t)):
                b, a = t / 2 - fz, ax - fx  # desde el eje de torsión: X, Y
                pts.append(App.Vector(SCREW_X + b * math.cos(theta) - a * math.sin(theta),
                                      y0 + b * math.sin(theta) + a * math.cos(theta), z))
            sections.append(Part.makePolygon(pts + [pts[0]]))
        parts.append(Part.makeLoft(sections, True, True))
    carriage = parts[0].fuse(parts[1:]).removeSplitter()

    # Tuerca antijuego en dos mitades: brida sobre la oreja de arriba y bajo la
    # de abajo, cuerpo hacia adentro por el agujero de la oreja.
    nuts = []
    for side in (1, -1):
        seat = App.Vector(SCREW_X, SCREW_Y, axis_z + side * (f1 + CARRIAGE_T))
        outward = App.Vector(0, 0, side)
        nut = Part.makeCylinder(T8_FLANGE_DIAMETER / 2, T8_FLANGE_THICKNESS, seat, outward)
        nut = nut.fuse(Part.makeCylinder(T8_BODY_DIAMETER / 2, T8_LENGTH - T8_FLANGE_THICKNESS,
                                         seat, outward * -1))
        nut = nut.cut(Part.makeCylinder(SCREW_DIAMETER / 2, 2 * T8_LENGTH, seat - outward * T8_LENGTH, outward))
        nuts.append(nut.removeSplitter())

    pin_x0 = CUNA_X_MAX + CARRIAGE_PLATE[1]  # soldado a la cara exterior de la planchuela
    pin_y, pin_z = carriage_pin_point()
    pin = Part.makeCylinder(CARRIAGE_PIN_DIAMETER / 2, CARRIAGE_WEB_X + 3.0 - pin_x0,
                            App.Vector(pin_x0, pin_y, pin_z), App.Vector(1, 0, 0))
    return [carriage] + nuts + [pin]


def carriage_ear_faces():
    """Cara de abajo de la oreja inferior y de arriba de la superior, con la bandeja horizontal."""
    carriage_z = carriage_pin_point()[1]
    reach = CARRIAGE_TWIST[1] + CARRIAGE_T
    return carriage_z - reach, carriage_z + reach


def carriage_lift(angle):
    """Desplazamiento vertical del carro con la bandeja girada (positivo hacia arriba)."""
    a = math.radians(angle)
    return -CARRIAGE_PIN_RADIUS * math.sin(a) + CARRIAGE_PIN_RISE * (math.cos(a) - 1.0)


def limit_switch_trips():
    """Desplazamiento del carro (con signo) cuando cada rodillo conmuta."""
    low_face, high_face = carriage_ear_faces()
    half = LIMIT_ROLLER / 2
    lower = LIMIT_LOWER_ROLLER[1] + half - LIMIT_PRETRAVEL - low_face
    upper = LIMIT_UPPER_ROLLER[1] - half + LIMIT_PRETRAVEL - high_face
    return lower, upper


def make_limit_switches():
    """Dos finales de carrera: cuerpo contra el lateral detrás del husillo, palanca hasta el rodillo."""
    tx, ty, tz = LIMIT_BODY
    x0 = CHAMBER_WIDTH - tx
    xr = x0 + tx / 2 - LIMIT_ROLLER / 2
    y1 = LIMIT_BACK_GAP + ty
    kp08_top = KP08_LOWER_Z + 6.5
    switches = []
    for (roller_y, roller_z), lower in ((LIMIT_LOWER_ROLLER, True), (LIMIT_UPPER_ROLLER, False)):
        z0 = max(roller_z - tz / 2, kp08_top + LIMIT_KP08_GAP) if lower else roller_z - tz / 2
        body = Part.makeBox(tx, ty, tz, App.Vector(x0, LIMIT_BACK_GAP, z0))
        roller = Part.makeCylinder(LIMIT_ROLLER / 2, LIMIT_ROLLER, App.Vector(xr, roller_y, roller_z),
                                   App.Vector(1, 0, 0))
        lever = Part.makeBox(LIMIT_ROLLER, roller_y - y1, 0.8, App.Vector(xr, y1, roller_z - 0.4))
        switches.append(body.fuse([roller, lever]).removeSplitter())
    return switches


def reed_positions():
    """(nombre, función, inclinación, centro (Y, Z)) de cada reed."""
    axis = (PIVOT_Y, AXIS_ZS[REED_TRAY - 1])
    out = []
    for name, func, y, v, incl in REED_CENTERS:
        c = (y, CHAMBER_HEIGHT - v)
        if incl is None:
            incl = math.degrees(math.atan2(axis[1] - c[1], axis[0] - c[0]))
        out.append((name, func, incl, c))
    return out


def make_reeds():
    """Taco y reed de cada sensor, contra el lateral del husillo y girados según su inclinación."""
    length, width, thick = REED_BODY
    shapes = []
    for _, _, incl, (y, z) in reed_positions():
        for x0, dx in ((CHAMBER_WIDTH - REED_SPACER, REED_SPACER),
                       (CHAMBER_WIDTH - REED_SPACER - thick, thick)):
            box = Part.makeBox(dx, length, width, App.Vector(x0, -length / 2.0, -width / 2.0))
            box.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), incl)
            box.translate(App.Vector(0, y, z))
            shapes.append(box)
    return shapes


def make_magnet():
    """Imán de los reed en la cara exterior del brazo del husillo de la cuna superior, bandeja horizontal."""
    length, width, thick = REED_BODY
    top = cuna_bottom(AXIS_ZS[REED_TRAY - 1]) + CUNA_LEG
    y = PIVOT_Y + MAGNET_FROM_AXIS
    return Part.makeBox(thick, length, width,
                        App.Vector(CUNA_X_MAX, y - length / 2.0, top - 2.0 * MAGNET_FROM_TOP))


def precise_overrides():
    """Return replacement shapes keyed by editable component name."""

    axes = AXIS_ZS
    overrides = {FURNITURE: make_furniture()}
    for index, axis_z in enumerate(axes, start=1):
        overrides["cuna_brazo_bandeja_%d" % index] = [make_cuna(axis_z, index)] + (
            [make_magnet()] if index == REED_TRAY else []) + link_hardware(axis_z)
        overrides["eje_bandeja_%d" % index] = [make_stub(PIVOT_Y, axis_z, side) for side in ("izquierda", "derecha")]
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
    overrides["varilla_de_vinculo"] = make_flat_linkage()
    overrides["plenum_superior_ventilador"] = [make_fan_support()]
    overrides["deflector_inferior_bandejas_0p5mm"] = make_deflector()
    overrides["carro_plegado_corredera_perno"] = make_carriage()
    overrides["dos_finales_de_carrera"] = make_limit_switches()
    overrides["dos_reed"] = make_reeds()
    overrides["motorreductor_SP8_18"] = make_motor()
    overrides["caja_tablero"] = [make_panel_box()]
    overrides["caja_bomba_electrovalvula"] = make_pump_box()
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
    if name.startswith("cuna_brazo_bandeja_") or name == "varilla_de_vinculo":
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
        add_property(component, "App::PropertyLength", "LargoEjeMotor", "Cotas mecánicas", MOTOR_SHAFT_LENGTH)
        add_property(component, "App::PropertyLength", "AgujeroTechoDiametro", "Cotas mecánicas", ROOF_HOLE_DIAMETER)


def check_datums():
    """Verificaciones de cotas que no dependen de la geometría importada."""
    if fuente_calor.CHAMBER_WIDTH != CHAMBER_WIDTH:
        raise RuntimeError("fuente_calor.CHAMBER_WIDTH no coincide con el ancho de la cámara")
    if abs(KP08_BOSS_HALF - KP08_BOSS_HEIGHT / 2.0) > 1e-9:
        raise RuntimeError("KP08_BOSS_HALF no es la mitad de KP08_BOSS_HEIGHT")
    if abs(FAN_SUPPORT_WIDTH - 2 * FAN_TAB - CHAMBER_WIDTH) > 1e-9:
        raise RuntimeError("La chapa del ventilador no mide el ancho de la cámara más las pestañas")
    gap = MOTOR_SHAFT_END_Z - SCREW_TOP_Z
    if not 0.0 <= gap <= MOTOR_SHAFT_GAP_MAX:
        raise RuntimeError("El eje del motor queda a %.2f mm del husillo (hace falta 0 a %g)" % (gap, MOTOR_SHAFT_GAP_MAX))
    if ROOF_TOP_Z + MOTOR_FLANGE_T + MOTOR_LENGTH > LID_Z:
        raise RuntimeError("El motor no entra bajo la tapa superior")
    if MOTOR_X + MOTOR_DIAMETER / 2.0 > CHAMBER_WIDTH or MOTOR_X + MOTOR_FLANGE[1] / 2.0 > CHAMBER_WIDTH:
        raise RuntimeError("El motor o su brida tocan el lateral del husillo")
    if COUPLING_TOP_Z >= ROOF_TOP_Z or COUPLING_DIAMETER >= ROOF_HOLE_DIAMETER:
        raise RuntimeError("El acople no entra en el agujero del techo")
    fan_top = (CHAMBER_HEIGHT - FAN_LOWER_FROM_ROOF
               + (FAN_SUPPORT_LENGTH / 2 - FAN_SHIFT_DOWN + FAN_DIAMETER / 2) * math.sin(math.radians(FAN_SUPPORT_ANGLE))
               + (FAN_DEPTH - FAN_SUPPORT_THICKNESS) * math.cos(math.radians(FAN_SUPPORT_ANGLE)))
    if fan_top >= CHAMBER_HEIGHT or FAN_SUPPORT_LENGTH / 2 - FAN_SHIFT_DOWN - FAN_DIAMETER / 2 < 0:
        raise RuntimeError("El ventilador toca el techo o se sale de la chapa")
    for side in ("izquierda", "derecha"):
        if not 0.0 < stub_end_gap(side) < KFL08_PLATE_THICKNESS:
            raise RuntimeError("El muñón %s no termina dentro del KFL08" % side)
    for (lx, ly, lz) in (PANEL_BOX, PUMP_BOX):
        if ROOF_TOP_Z + lz > LID_Z:
            raise RuntimeError("Una caja del cajón no entra bajo la tapa superior")
    return datum_warnings()


def datum_warnings():
    """Cotas que dependen de medidas supuestas y hay que confirmar."""
    out = []
    # La brida tiene que tapar el agujero del techo: borde del agujero contra el óvalo de la brida.
    fl, fw = MOTOR_FLANGE
    r = ROOF_HOLE_DIAMETER / 2.0
    uncovered = (SCREW_X + r) - (MOTOR_X + fw / 2.0)
    if uncovered > 0 or (SCREW_X - r) < MOTOR_X - fw / 2.0:
        out.append("La brida supuesta (%g x %g) no tapa el agujero de Ø%g del techo: quedan %.1f mm del lado del lateral"
                   % (fl, fw, ROOF_HOLE_DIAMETER, uncovered))
    if SCREW_X + r > CHAMBER_WIDTH - 0.5:
        out.append("El agujero del techo queda a %.1f mm del lateral" % (CHAMBER_WIDTH - SCREW_X - r))
    return out


def build():
    warnings = check_datums()
    template = source_component_shapes()
    # Locate the source axes rather than accumulating offsets on each rebuild.
    for index, axis_z in enumerate(AXIS_ZS, start=1):
        axis = Part.makeCompound(template["eje_bandeja_%d" % index]).BoundBox
        delta = App.Vector(0, PIVOT_Y - (axis.YMin + axis.YMax) / 2.0,
                           axis_z - (axis.ZMin + axis.ZMax) / 2.0)
        for prefix in ("eje_bandeja_", "bandeja_", "cuna_brazo_bandeja_"):
            for shape in template[prefix + str(index)]:
                shape.translate(delta)
        # La bandeja sube con la cuna y se centra entre sus brazos.
        tray = Part.makeCompound(template["bandeja_%d" % index]).BoundBox
        dx = (CUNA_X_MIN + CUNA_X_MAX) / 2.0 - (tray.XMin + tray.XMax) / 2.0
        for shape in template["bandeja_%d" % index]:
            shape.translate(App.Vector(dx, 0, CUNA_RISE))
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
    add_property(root, "App::PropertyString", "DimensionesMueble", "Documentación", "Exterior %g x %g x %g mm; MDF %g mm; cajón %g x %g x %g mm" % (
        check_furniture(make_furniture()) + (BOARD_T, CHAMBER_WIDTH, DRAWER_DEPTH, DRAWER_HEIGHT)))
    add_property(root, "App::PropertyString", "PendienteMedicion", "Documentación", "Motorreductor SP 8-18: brida, diámetro y largo del eje; caja de bomba y electroválvula; carro y finales de carrera pendientes de ajuste; confirmar planchuela 20x260 y largos de cunas")
    add_property(root, "App::PropertyString", "STEPNeutral", "Documentación", os.path.basename(PRECISO_STEP_PATH))
    add_property(root, "App::PropertyStringList", "Advertencias", "Documentación", warnings)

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
        leaves = []  # (rótulo de la pieza o None, sólido)
        for item in shapes:
            piece_label, shape = item if isinstance(item, tuple) else (None, item)
            leaves.extend((piece_label, leaf) for leaf in leaf_solids(shape))
        if name == FURNITURE and CHAMBER_OMIT_LEFT_WALL:
            leaves = [(piece_label, leaf) for piece_label, leaf in leaves if leaf.BoundBox.XMax > 0.0]
        component.CantidadPiezas = len(leaves)
        total_leaves += len(leaves)
        for leaf_index, (piece_label, leaf) in enumerate(leaves, start=1):
            obj = doc.addObject("Part::Feature", "%s_pieza_%03d" % (name, leaf_index))
            obj.Label = piece_label or "%s / pieza %03d" % (label, leaf_index)
            obj.Shape = leaf
            component.addObject(obj)
            add_property(obj, "App::PropertyString", "Componente", "Identificación", name)
            add_property(obj, "App::PropertyString", "Familia", "Identificación", family)
            add_property(obj, "App::PropertyInteger", "IndiceSTEP", "Identificación", index)
            add_property(obj, "App::PropertyInteger", "IndicePieza", "Identificación", leaf_index)
            add_property(obj, "App::PropertyString", "EditableComo", "Identificación", "Part::Feature independiente; posición global conservada")
            if obj.ViewObject is not None:
                obj.ViewObject.ShapeColor = piece_color(name, obj.Name, family)
                obj.ViewObject.LineColor = (0.18, 0.18, 0.18)
                if name == FURNITURE:
                    obj.ViewObject.Transparency = WALL_TRANSPARENCY

    fuente_calor.add_to_document(doc, root, fuente_calor.chamber_origin())

    add_property(root, "App::PropertyInteger", "Subconjuntos", "Documentación", len(COMPONENTS))
    add_property(root, "App::PropertyInteger", "PiezasFragmentadas", "Documentación", total_leaves)
    doc.recompute()

    features = [
        obj for obj in doc.Objects
        if obj.TypeId == "Part::Feature" and not obj.Shape.isNull()
    ]
    if App.GuiUp:  # con interfaz, el STEP lleva los colores de cada pieza
        import ImportGui
        ImportGui.export(features, PRECISO_STEP_PATH)
    else:
        Part.export(features, PRECISO_STEP_PATH)
    doc.saveAs(FCSTD_PATH)
    print("FCStd generado: %s" % FCSTD_PATH)
    print("STEP preciso generado: %s" % PRECISO_STEP_PATH)
    print("DXF del deflector generado: %s" % export_deflector_dxf())
    print("Subconjuntos: %d; piezas fragmentadas: %d" % (len(COMPONENTS), total_leaves))
    return doc


if __name__ == "__main__":
    build()
