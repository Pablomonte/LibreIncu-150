"""Parametric geometry for the LibreIncu mechanical redesign.

Coordinate system
-----------------
X: chamber width, left to right (470 mm clear)
Y: chamber depth, from the rear/fondo wall toward the door (500 mm)
Z: chamber height, base to top (970 mm)

The screw, P08/KP08 supports, limit switches, fan and plenum are represented
as fixed or reference envelopes. The screw and support datums are now explicit
from the as-built measurements supplied for this revision.
"""

from __future__ import annotations

from math import cos, radians, sin, atan2, degrees, hypot
from pathlib import Path

from build123d import Align, Box, Compound, Cylinder, Location
from cadgen import srgb
from cadgen.assembly import AssemblyHelper, label_shape
from cadgen.step_scene import import_step


# Chamber and tray datums ---------------------------------------------------
CHAMBER_WIDTH = 470.0
CHAMBER_DEPTH = 500.0
CHAMBER_HEIGHT = 970.0
TRAY_WIDTH = 400.0
TRAY_DEPTH = 400.0
TRAY_SIDE_CLEARANCE = 30.0
TRAY_AXIS_SPACING = 120.0
UPPER_AXIS_FROM_ROOF = 255.0
LOWER_AXIS_Z = CHAMBER_HEIGHT - UPPER_AXIS_FROM_ROOF - 2 * TRAY_AXIS_SPACING
AXIS_ZS = tuple(LOWER_AXIS_Z + i * TRAY_AXIS_SPACING for i in range(3))
PIVOT_Y = 260.0  # measured tray pivot axes from the rear/fondo wall
LINKAGE_Y = PIVOT_Y - 100.0  # measured lever arm from tray axis

# Carriage / fixed screw interface ----------------------------------------
SCREW_X = CHAMBER_WIDTH - 15.0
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
COUPLING_LENGTH = 32.0
COUPLING_CENTER_Z = SCREW_TOP_Z + COUPLING_LENGTH / 2.0
MOTOR_SHAFT_LENGTH = 30.0
COUPLING_STEP_PATH = Path(__file__).with_name("vendor") / "beam_coupling_bore8_to_8.step"
CARRIAGE_Z = LOWER_AXIS_Z - 55.0
TRAY_X_MIN = TRAY_SIDE_CLEARANCE
TRAY_X_MAX = TRAY_SIDE_CLEARANCE + TRAY_WIDTH
MECHANISM_CORRIDOR_X_MIN = TRAY_X_MAX
MECHANISM_CORRIDOR_WIDTH = CHAMBER_WIDTH - MECHANISM_CORRIDOR_X_MIN
LINKAGE_X = SCREW_X
LIMIT_SWITCH_BOTTOM_Z = 145.0
LIMIT_SWITCH_TOP_Z = 815.0

# Cuna/brazo layout -------------------------------------------------------
# Each tray has its own pair of side arms and end rails.  The arms sit below
# the 400 x 400 mm tray and share that tray's pivot axis, but are exported as a
# separate occurrence so the mechanism is visible and replaceable.
CUNA_ARM_WIDTH = 10.0
CUNA_ARM_HEIGHT = 10.0
CUNA_THICKNESS = 3.2
CUNA_ARM_DROP = 10.0
CUNA_ARM_OVERHANG = 4.0
CUNA_CROSSBAR_DEPTH = 10.0
CUNA_LEFT_X = TRAY_X_MIN - CUNA_ARM_OVERHANG
CUNA_RIGHT_X = TRAY_X_MAX - CUNA_ARM_WIDTH + CUNA_ARM_OVERHANG
LINK_PIN_START_X = MECHANISM_CORRIDOR_X_MIN - 10.0
LINK_PIN_LENGTH = 26.0
LINK_PIN_Z_OFFSET = 0.0
LINKAGE_WIDTH = 20.0
LINKAGE_LENGTH = 260.0  # Assumed interpretation: 20 mm wide, 26 cm long.
LINKAGE_X = 440.0  # Original lateral datum; awaiting measurement.

# Deflector ---------------------------------------------------------------
DEFLECTOR_BASE_Z = 300.0
DEFLECTOR_BACK_GAP = 70.0
DEFLECTOR_REAR_Y = DEFLECTOR_BACK_GAP
DEFLECTOR_THICKNESS = 0.5
DEFLECTOR_CLEAR_WIDTH = 470.0
DEFLECTOR_TAB = 15.0
DEFLECTOR_TOTAL_WIDTH = DEFLECTOR_CLEAR_WIDTH + 2.0 * DEFLECTOR_TAB
DEFLECTOR_SEGMENTS = (115.0, 60.0, 50.0)
DEFLECTOR_INCLINATION = 20.0
DEFLECTOR_BENDS = (50.0, 20.0)
# The stated fold angles are applied successively in the same direction from
# the first plane: 50 + 20 = 70 degrees total between the first and last
# planes.
DEFLECTOR_FOLD_DIRECTION = -1.0
DEFLECTOR_BASE_ANGLE = 360.0 - DEFLECTOR_INCLINATION
DEFLECTOR_ABSOLUTE_ANGLES = (
    DEFLECTOR_BASE_ANGLE,
    DEFLECTOR_BASE_ANGLE + DEFLECTOR_FOLD_DIRECTION * DEFLECTOR_BENDS[0],
    DEFLECTOR_BASE_ANGLE
    + DEFLECTOR_FOLD_DIRECTION * sum(DEFLECTOR_BENDS),
)

# Upper fan/plenum reference envelope.  These dimensions are layout
# assumptions until the fan and the upper folded sheet are measured; this is
# intentionally a separate subsystem from the lower tray deflector.
PLENUM_Y = 0.0
PLENUM_DEPTH = 150.0
PLENUM_BASE_Z = CHAMBER_HEIGHT - 100.0
PLENUM_HEIGHT = 100.0
PLENUM_WALL_THICKNESS = 3.0
FAN_DIAMETER = 160.0
FAN_DEPTH = 38.0
FAN_CENTER_X = CHAMBER_WIDTH / 2.0
FAN_UPPER_FROM_DOOR = 80.0
FAN_LOWER_FROM_DOOR = 250.0
FAN_LOWER_FROM_ROOF = 150.0
FAN_CENTER_Y = CHAMBER_DEPTH - (FAN_UPPER_FROM_DOOR + FAN_LOWER_FROM_DOOR) / 2
FAN_DUCT_SHEET_THICKNESS = 0.5
FAN_DUCT_SHEET_LENGTH = hypot(FAN_LOWER_FROM_DOOR - FAN_UPPER_FROM_DOOR, FAN_LOWER_FROM_ROOF)
FAN_DUCT_SHEET_ANGLE = degrees(atan2(FAN_LOWER_FROM_ROOF, FAN_LOWER_FROM_DOOR - FAN_UPPER_FROM_DOOR))

# Simplified envelopes for the as-built parts. These are deliberately kept
# separate from the redesign geometry so they can later be replaced by measured
# or imported parts without changing the assembly datums.
WALL_REFERENCE_THICKNESS = 3.0
AXIS_DIAMETER = 8.0
SUPPORT_PLATE_THICKNESS = 8.5
SUPPORT_LENGTH = 48.0
SUPPORT_HEIGHT = 27.0
SUPPORT_BEARING_DIAMETER = 27.0
SUPPORT_BOLT_SPACING = 34.8
SUPPORT_BOLT_DIAMETER = 4.8
KP08_BASE_LENGTH = 55.0
KP08_BASE_WIDTH = 29.0
KP08_BASE_THICKNESS = 5.0
KP08_BOSS_DIAMETER = 27.0
KP08_BOSS_HEIGHT = 15.0
KP08_MOUNT_HOLE_SPACING = 42.0
KP08_MOUNT_HOLE_DIAMETER = 5.0
TRAY_BAR = 4.0
TRAY_GRID = 40.0

REFERENCE_COLOR = srgb("#B8C4D0", 0.16)
TRAY_COLOR = srgb("#687A8A", 1.0)
AXIS_COLOR = srgb("#B78A4A", 1.0)
LINKAGE_COLOR = srgb("#394552", 1.0)
DEFLECTOR_COLOR = srgb("#B7C1C8", 1.0)
PLENUM_COLOR = srgb("#9EABB5", 0.20)
DUCT_COLOR = srgb("#CBD4D9", 1.0)
FAN_COLOR = srgb("#252A2E", 1.0)


def _moved(shape, translation=(0.0, 0.0, 0.0), axis=(0.0, 0.0, 1.0), angle=0.0):
    return shape.moved(Location(translation, axis, angle))


def make_chamber_reference():
    """Open reference envelope; wall thickness is a declared placeholder."""

    t = WALL_REFERENCE_THICKNESS
    parts = [
        label_shape(
            Box(CHAMBER_WIDTH, t, CHAMBER_HEIGHT, align=(Align.MIN, Align.MIN, Align.MIN)).moved(
                Location((0, 0, 0))
            ),
            "pared_fondo",
            color=REFERENCE_COLOR,
        ),
        label_shape(
            Box(CHAMBER_WIDTH, t, CHAMBER_HEIGHT, align=(Align.MIN, Align.MIN, Align.MIN)).moved(
                Location((0, CHAMBER_DEPTH - t, 0))
            ),
            "pared_frente",
            color=REFERENCE_COLOR,
        ),
        label_shape(
            Box(t, CHAMBER_DEPTH, CHAMBER_HEIGHT, align=(Align.MIN, Align.MIN, Align.MIN)).moved(
                Location((0, 0, 0))
            ),
            "pared_izquierda",
            color=REFERENCE_COLOR,
        ),
        label_shape(
            Box(t, CHAMBER_DEPTH, CHAMBER_HEIGHT, align=(Align.MIN, Align.MIN, Align.MIN)).moved(
                Location((CHAMBER_WIDTH - t, 0, 0))
            ),
            "pared_derecha",
            color=REFERENCE_COLOR,
        ),
        label_shape(
            Box(CHAMBER_WIDTH, CHAMBER_DEPTH, t, align=(Align.MIN, Align.MIN, Align.MIN)).moved(
                Location((0, 0, 0))
            ),
            "piso_camara",
            color=REFERENCE_COLOR,
        ),
    ]
    return Compound(children=parts, label="camara_referencia")


def make_tray_local():
    """400 x 400 mm wire-grid tray, local origin at its pivot axis."""

    half = TRAY_WIDTH / 2.0
    y_min = -TRAY_DEPTH / 2.0
    y_max = TRAY_DEPTH / 2.0
    parts = [
        # side rails
        Box(TRAY_BAR, TRAY_DEPTH, TRAY_BAR, align=(Align.CENTER, Align.MIN, Align.MIN)).moved(
            Location((-half + TRAY_BAR / 2.0, y_min, 0))
        ),
        Box(TRAY_BAR, TRAY_DEPTH, TRAY_BAR, align=(Align.CENTER, Align.MIN, Align.MIN)).moved(
            Location((half - TRAY_BAR / 2.0, y_min, 0))
        ),
        # front and rear rails
        Box(TRAY_WIDTH, TRAY_BAR, TRAY_BAR, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
            Location((0, y_min, 0))
        ),
        Box(TRAY_WIDTH, TRAY_BAR, TRAY_BAR, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
            Location((0, y_max, 0))
        ),
    ]

    # Grid bars are separate solids so the assembly remains easy to inspect.
    grid = TRAY_GRID
    y = y_min + grid
    while y < y_max - grid / 2.0:
        parts.append(
            Box(TRAY_WIDTH - 2 * TRAY_BAR, 2.0, 2.0, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
                Location((0, y, TRAY_BAR))
            )
        )
        y += grid

    x = -half + grid
    while x < half - grid / 2.0:
        parts.append(
            Box(2.0, TRAY_DEPTH - 2 * TRAY_BAR, 2.0, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
                Location((x, 0.0, TRAY_BAR))
            )
        )
        x += grid

    return Compound(children=parts, label="bandeja_400x400")


def make_tray(index: int, angle: float = 0.0):
    x_center = TRAY_X_MIN + TRAY_WIDTH / 2.0
    tray = make_tray_local()
    return label_shape(
        _moved(tray, (x_center, PIVOT_Y, AXIS_ZS[index]), (1, 0, 0), angle),
        "bandeja",
        index + 1,
        color=TRAY_COLOR,
    )


def _angle_y(width, length, height, align, mirrored=False):
    outer = Box(width, length, height, align=align)
    cut_x = 0 if mirrored else CUNA_THICKNESS
    cavity = Box(width - CUNA_THICKNESS, length + 2, height - CUNA_THICKNESS,
                 align=align).moved(Location((cut_x, -1, CUNA_THICKNESS)))
    return outer - cavity


def _angle_x(length, width, height, align, mirrored=False):
    outer = Box(length, width, height, align=align)
    cut_y = 0 if mirrored else CUNA_THICKNESS
    cavity = Box(length + 2, width - CUNA_THICKNESS, height - CUNA_THICKNESS,
                 align=align).moved(Location((-1, cut_y, CUNA_THICKNESS)))
    return outer - cavity


def make_cuna(index: int, angle: float = 0.0):
    """Independent tray cradle/arm set, one occurrence per tray level."""

    z = -CUNA_ARM_DROP
    y_min = -TRAY_DEPTH / 2.0
    y_max = TRAY_DEPTH / 2.0
    parts = [
        label_shape(
            _angle_y(
                CUNA_ARM_WIDTH,
                TRAY_DEPTH,
                CUNA_ARM_HEIGHT,
                align=(Align.MIN, Align.MIN, Align.MIN),
            ).moved(Location((CUNA_LEFT_X, y_min, z))),
            "cuna_brazo:izquierda",
            color=LINKAGE_COLOR,
        ),
        label_shape(
            _angle_y(
                CUNA_ARM_WIDTH,
                TRAY_DEPTH,
                CUNA_ARM_HEIGHT,
                align=(Align.MIN, Align.MIN, Align.MIN), mirrored=True,
            ).moved(Location((CUNA_RIGHT_X, y_min, z))),
            "cuna_brazo:derecha",
            color=LINKAGE_COLOR,
        ),
        label_shape(
            _angle_x(
                TRAY_WIDTH + 2.0 * CUNA_ARM_OVERHANG,
                CUNA_CROSSBAR_DEPTH,
                CUNA_ARM_HEIGHT,
                align=(Align.MIN, Align.MIN, Align.MIN),
            ).moved(Location((CUNA_LEFT_X, y_min, z))),
            "cuna_travesano:fondo",
            color=LINKAGE_COLOR,
        ),
        label_shape(
            _angle_x(
                TRAY_WIDTH + 2.0 * CUNA_ARM_OVERHANG,
                CUNA_CROSSBAR_DEPTH,
                CUNA_ARM_HEIGHT,
                align=(Align.MIN, Align.MIN, Align.MIN), mirrored=True,
            ).moved(Location((CUNA_LEFT_X, y_max - CUNA_CROSSBAR_DEPTH, z))),
            "cuna_travesano:frente",
            color=LINKAGE_COLOR,
        ),
    ]
    cuna = Compound(children=parts, label="cuna_brazo_400x400")
    return label_shape(
        _moved(cuna, (0.0, PIVOT_Y, AXIS_ZS[index]), (1, 0, 0), angle),
        "cuna_brazo_bandeja",
        index + 1,
        color=LINKAGE_COLOR,
    )


def make_axis(index: int):
    axis = Cylinder(
        radius=AXIS_DIAMETER / 2.0,
        height=CHAMBER_WIDTH,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )
    return label_shape(
        _moved(axis, (0, PIVOT_Y, AXIS_ZS[index]), (0, 1, 0), 90),
        "eje_bandeja",
        index + 1,
        color=AXIS_COLOR,
    )


def make_kl08_support(index: int, side: str):
    """Vertical KFL08 (KL08 alias) oval support envelope at each side wall.

    Catalog dimensions used here: H=48, L=27, A=8.5, J=34.8, N=4.8,
    shaft diameter 8 mm. The FreeCAD despiece adds the actual through bores;
    this generated assembly keeps the support as a labeled multi-solid
    envelope so it remains robust in the build123d path.
    """

    x = 0.0 if side == "izquierda" else CHAMBER_WIDTH - SUPPORT_PLATE_THICKNESS
    straight = SUPPORT_LENGTH - SUPPORT_HEIGHT
    plate = Box(
        SUPPORT_PLATE_THICKNESS,
        SUPPORT_HEIGHT,
        straight,
        align=(Align.MIN, Align.CENTER, Align.CENTER),
    ).moved(Location((x, PIVOT_Y, AXIS_ZS[index])))
    end_a = Cylinder(
        radius=SUPPORT_HEIGHT / 2.0,
        height=SUPPORT_PLATE_THICKNESS,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    ).moved(Location((x, PIVOT_Y, AXIS_ZS[index] - straight / 2.0), (0, 1, 0), 90))
    end_b = Cylinder(
        radius=SUPPORT_HEIGHT / 2.0,
        height=SUPPORT_PLATE_THICKNESS,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    ).moved(Location((x, PIVOT_Y, AXIS_ZS[index] + straight / 2.0), (0, 1, 0), 90))
    bearing = Cylinder(
        radius=SUPPORT_BEARING_DIAMETER / 2.0,
        height=SUPPORT_PLATE_THICKNESS,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    ).moved(Location((x, PIVOT_Y, AXIS_ZS[index]), (0, 1, 0), 90))
    support = Compound(children=[plate, end_a, end_b, bearing], label="soporte_KFL08")
    return label_shape(support, "soporte_KFL08", index + 1, side, color=LINKAGE_COLOR)


def make_kp08_support(center_z: float, name: str):
    """P08/KP08 support envelope with the catalog dimensions.

    The reference gives d=8, A=15, H=29, E=42, F=55, D=27, B=13,
    L=15 and K=5 mm. The support is placed with its bearing axis on Z.
    """

    base = Box(
        KP08_BASE_THICKNESS,
        KP08_BASE_LENGTH,
        13.0,
        align=(Align.MIN, Align.CENTER, Align.CENTER),
    ).moved(Location((CHAMBER_WIDTH - KP08_BASE_THICKNESS, SCREW_Y, center_z)))
    web = Box(
        15.0 - KP08_BASE_THICKNESS, KP08_BOSS_DIAMETER, 13.0,
        align=(Align.MIN, Align.CENTER, Align.CENTER),
    ).moved(Location((SCREW_X, SCREW_Y, center_z)))
    boss = Cylinder(
        radius=KP08_BOSS_DIAMETER / 2.0,
        height=KP08_BOSS_HEIGHT,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    ).moved(Location((SCREW_X, SCREW_Y, center_z - KP08_BOSS_HEIGHT / 2.0)))
    return label_shape(
        Compound(children=[base, web, boss], label=name),
        name,
        color=LINKAGE_COLOR,
    )


def make_screw_interface():
    """Measured screw, KP08 locations and the imported 8:8 motor coupling."""

    screw = Cylinder(
        radius=SCREW_DIAMETER / 2.0,
        height=SCREW_LENGTH,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    ).moved(Location((SCREW_X, SCREW_Y, SCREW_BOTTOM_Z)))
    top_support = make_kp08_support(KP08_UPPER_Z, "soporte_KP08_superior")
    bottom_support = make_kp08_support(KP08_LOWER_Z, "soporte_KP08_inferior")
    coupling = import_step(str(COUPLING_STEP_PATH)).moved(
        Location((SCREW_X, SCREW_Y, COUPLING_CENTER_Z), (0, 1, 0), 90)
    )
    motor_shaft = Cylinder(
        radius=SCREW_DIAMETER / 2.0,
        height=MOTOR_SHAFT_LENGTH,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    ).moved(Location((SCREW_X, SCREW_Y, COUPLING_CENTER_Z + COUPLING_LENGTH / 2.0)))
    interface = Compound(
        children=[screw, top_support, bottom_support, coupling, motor_shaft],
        label="mecanismo_husillo_preciso",
    )
    interface.color = LINKAGE_COLOR
    return interface


def make_carriage():
    """First-pass folded carriage and its slider/pin interface."""

    # The carriage is placed beside the screw, with the long axis pointing
    # toward the tray linkage.  It is intentionally an envelope until the
    # folded part is measured from the physical assembly.
    vertical_plate = Box(
        MECHANISM_CORRIDOR_WIDTH,
        6,
        58,
        align=(Align.MIN, Align.CENTER, Align.CENTER),
    ).moved(
        Location((MECHANISM_CORRIDOR_X_MIN, SCREW_Y, CARRIAGE_Z))
    )
    horizontal_plate = Box(
        MECHANISM_CORRIDOR_WIDTH,
        38,
        6,
        align=(Align.MIN, Align.CENTER, Align.CENTER),
    ).moved(
        Location((MECHANISM_CORRIDOR_X_MIN, SCREW_Y + 19, CARRIAGE_Z + 18))
    )
    nut_a = Cylinder(radius=12, height=12, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
        Location((SCREW_X, SCREW_Y, CARRIAGE_Z - 10))
    )
    nut_b = Cylinder(radius=12, height=12, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
        Location((SCREW_X, SCREW_Y, CARRIAGE_Z + 8))
    )
    follower_pin = Cylinder(
        radius=5,
        height=LINK_PIN_LENGTH,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    ).moved(
        Location((LINK_PIN_START_X, SCREW_Y - 10, CARRIAGE_Z + 18), (0, 1, 0), 90)
    )
    carriage = Compound(
        children=[vertical_plate, horizontal_plate, nut_a, nut_b, follower_pin],
        label="carro_plegado_corredera_perno",
    )
    carriage.color = LINKAGE_COLOR
    return carriage


def make_limit_switches():
    """Two mechanical end-stop envelopes kept in the side mechanism corridor."""

    parts = []
    for name, z in (
        ("final_carrera_abajo", LIMIT_SWITCH_BOTTOM_Z),
        ("final_carrera_arriba", LIMIT_SWITCH_TOP_Z),
    ):
        switch = Box(
            18.0,
            14.0,
            28.0,
            align=(Align.MIN, Align.CENTER, Align.CENTER),
        ).moved(Location((MECHANISM_CORRIDOR_X_MIN + 8.0, SCREW_Y + 22.0, z)))
        parts.append(label_shape(switch, name, color=LINKAGE_COLOR))
    return Compound(children=parts, label="dos_finales_de_carrera")


def make_linkage():
    """Flat synchronisation link, three bushings and tray pins."""

    rod = Box(
        CUNA_THICKNESS, LINKAGE_WIDTH, LINKAGE_LENGTH,
        align=(Align.MIN, Align.CENTER, Align.MIN),
    ).moved(Location((LINKAGE_X, LINKAGE_Y, (AXIS_ZS[0] + AXIS_ZS[-1] - LINKAGE_LENGTH) / 2)))
    for axis_z in AXIS_ZS:
        hole = Cylinder(
            radius=4.0, height=CUNA_THICKNESS + 2,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        ).moved(Location((LINKAGE_X - 1, LINKAGE_Y, axis_z), (0, 1, 0), 90))
        rod = rod - hole
    parts = [rod]
    for i, z in enumerate(AXIS_ZS):
        bushing = Cylinder(radius=9.0, height=12.0,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
        ).moved(Location((LINKAGE_X, LINKAGE_Y, z), (0, 1, 0), 90))
        bore = Cylinder(radius=4.0, height=14.0,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        ).moved(Location((LINKAGE_X - 1, LINKAGE_Y, z), (0, 1, 0), 90))
        bushing = bushing - bore
        pin = Cylinder(
            radius=4.0,
            height=LINK_PIN_LENGTH,
            align=(Align.CENTER, Align.CENTER, Align.MIN),
        ).moved(
            Location((LINK_PIN_START_X, LINKAGE_Y, z + LINK_PIN_Z_OFFSET), (0, 1, 0), 90)
        )
        parts.extend([label_shape(bushing, "buje_varilla", i + 1), label_shape(pin, "perno_varilla", i + 1)])
    linkage = Compound(children=parts, label="varilla_tres_bujes_tres_pernos")
    linkage.color = LINKAGE_COLOR
    return linkage


def _legacy_fan_plenum():
    """Upper fan and air-distribution plenum, separate from the lower deflector."""

    t = PLENUM_WALL_THICKNESS
    panels = [
        label_shape(
            Box(
                CHAMBER_WIDTH,
                PLENUM_DEPTH,
                t,
                align=(Align.MIN, Align.MIN, Align.MIN),
            ).moved(Location((0.0, PLENUM_Y, CHAMBER_HEIGHT - t))),
            "plenum_techo",
            color=PLENUM_COLOR,
        ),
        label_shape(
            Box(
                CHAMBER_WIDTH,
                t,
                PLENUM_HEIGHT,
                align=(Align.MIN, Align.MIN, Align.MIN),
            ).moved(Location((0.0, PLENUM_Y + PLENUM_DEPTH - t, PLENUM_BASE_Z))),
            "plenum_pared_fondo",
            color=PLENUM_COLOR,
        ),
        label_shape(
            Box(
                t,
                PLENUM_DEPTH,
                PLENUM_HEIGHT,
                align=(Align.MIN, Align.MIN, Align.MIN),
            ).moved(Location((0.0, PLENUM_Y, PLENUM_BASE_Z))),
            "plenum_lateral_izquierda",
            color=PLENUM_COLOR,
        ),
        label_shape(
            Box(
                t,
                PLENUM_DEPTH,
                PLENUM_HEIGHT,
                align=(Align.MIN, Align.MIN, Align.MIN),
            ).moved(Location((CHAMBER_WIDTH - t, PLENUM_Y, PLENUM_BASE_Z))),
            "plenum_lateral_derecha",
            color=PLENUM_COLOR,
        ),
    ]

    fan = Cylinder(
        radius=FAN_DIAMETER / 2.0,
        height=FAN_DEPTH,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    ).moved(Location((FAN_CENTER_X, FAN_CENTER_Y, CHAMBER_HEIGHT - FAN_DEPTH)))
    fan.color = FAN_COLOR

    duct_sheet = Box(
        CHAMBER_WIDTH - 2.0 * t,
        FAN_DUCT_SHEET_LENGTH,
        FAN_DUCT_SHEET_THICKNESS,
        align=(Align.MIN, Align.MIN, Align.MIN),
    ).moved(
        Location((t, PLENUM_Y + 20.0, PLENUM_BASE_Z + 25.0), (1, 0, 0), FAN_DUCT_SHEET_ANGLE)
    )
    duct_sheet.color = DUCT_COLOR

    return Compound(
        children=panels + [fan, label_shape(duct_sheet, "chapa_conducto_superior", color=DUCT_COLOR)],
        label="plenum_superior_ventilador",
    )


def make_fan_plenum():
    """Measured inclined support with centred Ø160 fan envelope beneath it.

    Sheet width/thickness and fan depth retain their provisional values.
    """
    length = FAN_DUCT_SHEET_LENGTH
    sheet = Box(CHAMBER_WIDTH - 2 * PLENUM_WALL_THICKNESS, length,
                FAN_DUCT_SHEET_THICKNESS, align=(Align.CENTER, Align.MIN, Align.MAX))
    opening = Cylinder(radius=FAN_DIAMETER / 2, height=FAN_DUCT_SHEET_THICKNESS + 2,
                       align=(Align.CENTER, Align.CENTER, Align.CENTER)).moved(Location((0, length / 2, 0)))
    sheet = sheet - opening
    fan = Cylinder(radius=FAN_DIAMETER / 2, height=FAN_DEPTH,
                   align=(Align.CENTER, Align.CENTER, Align.MAX)).moved(
                       Location((0, length / 2, -FAN_DUCT_SHEET_THICKNESS)))
    pose = Location((FAN_CENTER_X, CHAMBER_DEPTH - FAN_LOWER_FROM_DOOR,
                     CHAMBER_HEIGHT - FAN_LOWER_FROM_ROOF), (1, 0, 0), FAN_DUCT_SHEET_ANGLE)
    return Compound(children=[
        label_shape(sheet.moved(pose), "chapa_soporte_inclinada", color=DUCT_COLOR),
        label_shape(fan.moved(pose), "ventilador_160mm_envolvente", color=FAN_COLOR),
    ], label="plenum_superior_ventilador")


def _deflector_segment(length: float, absolute_angle: float, start_y: float, start_z: float, name: str):
    central = Box(
        DEFLECTOR_CLEAR_WIDTH,
        length,
        DEFLECTOR_THICKNESS,
        align=(Align.MIN, Align.MIN, Align.MIN),
    ).moved(Location((0, start_y, start_z), (1, 0, 0), absolute_angle))
    left_tab = Box(
        DEFLECTOR_TAB,
        length,
        DEFLECTOR_THICKNESS,
        align=(Align.MIN, Align.MIN, Align.MIN),
    ).moved(Location((-DEFLECTOR_TAB, start_y, start_z), (1, 0, 0), absolute_angle))
    right_tab = Box(
        DEFLECTOR_TAB,
        length,
        DEFLECTOR_THICKNESS,
        align=(Align.MIN, Align.MIN, Align.MIN),
    ).moved(Location((DEFLECTOR_CLEAR_WIDTH, start_y, start_z), (1, 0, 0), absolute_angle))
    return label_shape(Compound(children=[central, left_tab, right_tab], label=name), name, color=DEFLECTOR_COLOR)


def make_deflector():
    """Three-plane aluminium deflector, nominal folded state."""

    y = DEFLECTOR_REAR_Y
    z = DEFLECTOR_BASE_Z
    pieces = []
    for index, (length, angle) in enumerate(zip(DEFLECTOR_SEGMENTS, DEFLECTOR_ABSOLUTE_ANGLES), start=1):
        pieces.append(_deflector_segment(length, angle, y, z, f"deflector_plano_{index}"))
        direction = radians(angle)
        y += length * cos(direction)
        z += length * sin(direction)
    return Compound(children=pieces, label="deflector_aire_aluminio_0p5mm")


def make_assembly():
    asm = AssemblyHelper("LibreIncu_rediseno")
    asm.add(make_chamber_reference(), "camara_referencia")
    for index in range(3):
        asm.add(make_axis(index), "eje_bandeja", index + 1)
        asm.add(make_tray(index), "bandeja", index + 1)
        asm.add(make_cuna(index), "cuna_brazo_bandeja", index + 1)
        asm.add(make_kl08_support(index, "izquierda"), "soporte_KL08", index + 1, "izquierda")
        asm.add(make_kl08_support(index, "derecha"), "soporte_KL08", index + 1, "derecha")
    asm.add(make_screw_interface(), "mecanismo_husillo_preciso")
    asm.add(make_carriage(), "carro_plegado_corredera_perno")
    asm.add(make_limit_switches(), "dos_finales_de_carrera")
    asm.add(make_linkage(), "varilla_tres_bujes_tres_pernos")
    asm.add(make_fan_plenum(), "plenum_superior_ventilador")
    asm.add(make_deflector(), "deflector_inferior_bandejas_0p5mm")
    return asm.build()


def deflector_flat_pattern_points():
    """Nominal flat pattern contour, before bend allowance compensation."""

    total_length = sum(DEFLECTOR_SEGMENTS)
    return [
        (0.0, 0.0),
        (DEFLECTOR_TOTAL_WIDTH, 0.0),
        (DEFLECTOR_TOTAL_WIDTH, total_length),
        (0.0, total_length),
    ]


def deflector_bend_positions():
    first = DEFLECTOR_SEGMENTS[0]
    second = first + DEFLECTOR_SEGMENTS[1]
    return (first, second)

