"""Planos de conjunto de la LibreIncu 150 v3 y árbol de planos.

LI150-V3-00 Conjunto general, 04-00 Conjunto rotación, 05-00 Conjunto aire, 06-00 Conjunto calor y
humedad y LI150-V3-AP Árbol de planos. Cotas de LibreIncu_Rediseno_Despiece.py y fuente_calor.py, con la
hoja de planos_v3.py. Uso: python3 -I planos/fuentes/planos_conjuntos.py
"""

from __future__ import annotations

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import planos_camara as C  # noqa: E402
import planos_v3 as V  # noqa: E402
from planos_v3 import FC, G, PL, Sheet, View, fmt, note, table  # noqa: E402

T, CW, CD, CH = V.T, V.CW, V.CD, V.CH
NX = 245.0


def chamber_side(v, z_top=None, drawer=True):
    """Corte de la cámara visto desde el lateral opuesto (u = Y, fondo a la derecha con mx=-1), v = Z."""
    z_top = G.LID_Z + T if z_top is None else z_top
    for b in ((-T, 0, -T, G.LID_Z), (0, CD, -T, 0), (0, CD, CH, CH + T), (CD - T, CD, G.ROOF_TOP_Z, G.LID_Z),
              (-T, CD, G.LID_Z, G.LID_Z + T), (CD, CD + T, -T, G.ROOF_TOP_Z)):
        if b[2] >= z_top:
            continue
        b = (b[0], b[1], b[2], min(b[3], z_top))
        v.fill_rect(b[0], b[2], b[1], b[3])
        v.rect(b[0], b[2], b[1], b[3], lw="contorno")


def cuna_side(v, z, dashed=False):
    """Brazo de la cuna en una vista lateral (u = Y): perfil de 400 × 10 con el eje."""
    y0 = G.PIVOT_Y - G.CUNA_DEPTH / 2
    zb = G.cuna_bottom(z)
    v.rect(y0, zb, y0 + G.CUNA_DEPTH, zb + G.CUNA_LEG, lw="fina", ls="--" if dashed else "-", layer="REFERENCIA")
    v.cross((G.PIVOT_Y, z), 6)


def fan_side(v):
    """Chapa del ventilador y ventilador en una vista lateral (u = Y, v = Z)."""
    low, high = PL.fan_sheet()[:2]
    v.line(low, high, lw="contorno")
    a = math.radians(G.FAN_SUPPORT_ANGLE)
    d, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))  # a lo largo hacia la puerta; hacia arriba
    c = G.FAN_SUPPORT_LENGTH / 2 - G.FAN_SHIFT_DOWN
    r = G.FAN_DIAMETER / 2
    h0, h1 = -G.FAN_SUPPORT_THICKNESS, G.FAN_DEPTH - G.FAN_SUPPORT_THICKNESS
    pts = [(low[0] + (c + s * r) * d[0] + h * n[0], low[1] + (c + s * r) * d[1] + h * n[1])
           for s, h in ((-1, h0), (1, h0), (1, h1), (-1, h1))]
    v.poly(pts, lw="fina")
    return low, high


def deflector_side(v):
    segments, lowest, backmost = V.deflector_profile()
    v.poly([segments[0][1], segments[0][0], segments[2][0], segments[2][1]], closed=False, lw="contorno")
    return lowest, backmost


def pan_side(v, dashed=False):
    """Budinera (corte por su centro), perfiles L, resistencia y contraplaca en una vista lateral (u = Y)."""
    y = FC.MODULE_Y
    ls = "--" if dashed else "-"
    bw, tw = FC.PAN_BASE_W / 2, FC.PAN_TOP_W / 2
    v.poly([(y - tw - FC.LIP_W, FC.Z_TOP), (y - tw, FC.Z_TOP), (y - tw, FC.Z_RIM), (y - bw, FC.Z_PAN),
            (y + bw, FC.Z_PAN), (y + tw, FC.Z_RIM), (y + tw, FC.Z_TOP), (y + tw + FC.LIP_W, FC.Z_TOP)], closed=False,
           lw="contorno", ls=ls)
    for s in (-1, 1):
        f = y + s * tw
        v.poly([(f, FC.Z_RIM), (f, FC.Z_L), (f + s * FC.L_LEG, FC.Z_L)], closed=False, lw="contorno", ls=ls)
    v.rect(y - FC.HEATER_W / 2, FC.Z_HEATER, y + FC.HEATER_W / 2, FC.Z_PAN, lw="fina", ls=ls)
    v.rect(y - bw - FC.BACK_T, FC.Z_BACK, y + bw + FC.BACK_T, FC.Z_HEATER, lw="fina", ls=ls)


# 04-00 Conjunto rotación ---------------------------------------------------------
def conjunto_rotacion():
    sh = Sheet("LI150-V3-04-00", "04-rotacion", "Conjunto rotación", "—", "1 u", 5, "A3")
    z_min = 420.0
    x_rear = 160.0
    v = View(sh, x_rear, 62 - z_min / 5, mx=-1)  # lateral del husillo visto desde adentro: fondo a la derecha
    i0 = len(sh.items)
    v.line((0, z_min), (0, G.LID_Z), lw="contorno")
    v.rect(0, CH, CD, CH + T, lw="contorno")
    v.fill_rect(0, CH, CD, CH + T)
    V.lateral_parts(v, True, "l", labels=False)
    for z in G.AXIS_ZS:
        cuna_side(v, z)
    z0 = (G.AXIS_ZS[0] + G.AXIS_ZS[-1] - G.LINKAGE_LENGTH) / 2 + G.LINK_Z_OFFSET
    v.rect(G.LINKAGE_Y - G.LINKAGE_WIDTH / 2, z0, G.LINKAGE_Y + G.LINKAGE_WIDTH / 2, z0 + G.LINKAGE_LENGTH,
           lw="contorno")
    for z in G.AXIS_ZS:
        v.circle((G.LINKAGE_Y, z + G.LINK_Z_OFFSET), G.LINK_BEARING[1])
        v.circle((G.LINKAGE_Y, z + G.LINK_Z_OFFSET), G.LINK_SCREW[0])
    pin = G.carriage_pin_point()
    v.circle(pin, G.CARRIAGE_PIN_DIAMETER, lw="contorno")
    lo, hi = G.carriage_ear_faces()
    v.rect(G.SCREW_Y - G.T8_FLANGE_DIAMETER / 2, lo, G.SCREW_Y + G.T8_FLANGE_DIAMETER / 2, hi, lw="contorno")
    v.line((G.SCREW_Y, pin[1]), (min(G.CARRIAGE_SLOT), pin[1]), lw="contorno")
    v.rect(G.SCREW_Y - G.COUPLING_DIAMETER / 2, G.COUPLING_BOTTOM_Z, G.SCREW_Y + G.COUPLING_DIAMETER / 2,
           G.COUPLING_TOP_Z, lw="fina")
    fl = G.MOTOR_FLANGE[0]
    v.rect(G.SCREW_Y - fl / 2, G.ROOF_TOP_Z, G.SCREW_Y + fl / 2, G.ROOF_TOP_Z + G.MOTOR_FLANGE_T, lw="fina")
    v.rect(G.SCREW_Y - G.MOTOR_DIAMETER / 2, G.ROOF_TOP_Z + G.MOTOR_FLANGE_T, G.SCREW_Y + G.MOTOR_DIAMETER / 2,
           G.ROOF_TOP_Z + G.MOTOR_FLANGE_T + G.MOTOR_LENGTH, ls="--", layer="REFERENCIA")
    v.line((0, G.LID_Z), (CD, G.LID_Z), ls="--", layer="REFERENCIA")
    (cx0, cy0), (cx1, cy1) = v.P(CD, z_min), v.P(0, G.LID_Z + 2)
    V.clip(sh, i0, cx0, cy0, cx1, cy1)
    v.breakline((CD, z_min), (0, z_min))
    # Cotas desde el techo y el fondo
    feats = [(G.SCREW_Y, G.SCREW_TOP_Z), (G.SCREW_Y, G.KP08_UPPER_Z), (G.SCREW_Y, G.KP08_LOWER_Z),
             G.LIMIT_UPPER_ROLLER, G.LIMIT_LOWER_ROLLER] + [(G.PIVOT_Y, z) for z in G.AXIS_ZS]
    v.ordinate("v", CH, feats, x_rear + 9, 1, zero="0 techo")
    labels = v.last_ordinate  # textos de esas cotas: los globos de la derecha no los pisan
    xl, xr = 45.0, 195.0  # columnas de globos
    balloons = [(4, v.P(G.SCREW_Y, G.ROOF_TOP_Z + 60), xr), (3, v.P(G.SCREW_Y, G.COUPLING_TOP_Z - 8), xr),
                (1, v.P(G.SCREW_Y, 850), xr), (5, v.P(G.SCREW_Y + 8, hi - 2), xr), (6, v.P(G.SCREW_Y - 6, lo + 1), xr),
                (8, v.P(*G.LIMIT_UPPER_ROLLER), xr), (2, v.P(G.SCREW_Y + 20, G.KP08_LOWER_Z), xr),
                (7, v.P(*pin), xl), (9, v.P(*G.reed_positions()[0][3]), xl), (12, v.P(G.PIVOT_Y, G.AXIS_ZS[1] + 15), xl),
                (10, v.P(G.LINKAGE_Y, z0 + 30), xl), (11, v.P(G.PIVOT_Y - 150, G.cuna_bottom(G.AXIS_ZS[0]) + 5), xl)]
    V.balloon_columns(sh, balloons, avoid={xr: labels}, knees={xr: x_rear + 2})
    v.ordinate("h", 0.0, [(G.SCREW_Y, G.LID_Z), (G.LINKAGE_Y, G.LID_Z), (G.PIVOT_Y, G.LID_Z)], v.P(0, G.LID_Z)[1] + 5,
               1, zero="0 fondo", dpt=(0, G.LID_Z))
    sh.text((v.P(CD / 2, 0)[0], 225), "Lateral del husillo visto desde adentro (cunas horizontales)", 7.5,
            ha="center", bold=True)
    rows = [
        (1, "Husillo Ø8 × %s con tuerca antijuego" % fmt(G.SCREW_LENGTH), "comercial", 1),
        (2, "Soporte KP08 (tornillo para madera %s)" % V.KP08_SCREW, "comercial", 2),
        (3, "Acople 8:8 Ø%s × %s" % (fmt(G.COUPLING_DIAMETER), fmt(G.COUPLING_LENGTH)), "comercial", 1),
        (4, "Motorreductor SP 8-18 con su brida", "LI150-V3-04-02", 1),
        (5, "Carro", "LI150-V3-04-01", 1),
        (6, "Tuerca T8 antijuego en dos mitades; tornillos M3 × 12 con tuerca", "comercial", "1 + 8"),
        (7, "Perno del carro y planchuela", "LI150-V3-04-03", 1),
        (8, "Final de carrera V-156-1C25", "comercial", 2),
        (9, "Reed con imán, sobre su taco", "comercial / 04-03", 2),
        (10, "Varilla de vínculo con 3 rulemanes R3ZZ", "LI150-V3-03-04", 1),
        (11, "Cuna", "LI150-V3-03-01", 3),
        (12, "Soporte KFL08 (tornillo para madera %s)" % V.KFL08_SCREW, "comercial", 6),
    ]
    y = table(sh, NX, 282, [(9, "c"), (92, "l"), (34, "l"), (13, "c")], rows, ("Pos.", "Pieza", "Plano", "Cant."),
              rh=4.4, size=5.8)
    C.notes(sh, NX, y - 7, width=80, lines=[
        "Husillo a %s del lateral del husillo y %s del fondo; termina a %s bajo el techo." % (
            fmt(G.SCREW_FROM_SIDE), fmt(G.SCREW_Y), fmt(G.SCREW_START_FROM_ROOF)),
        "KP08 con el centro a %s y %s del techo; el acople queda %s sobre el KP08 superior, dentro del agujero "
        "Ø%s del techo." % (fmt(G.KP08_UPPER_FROM_ROOF), fmt(G.KP08_LOWER_FROM_ROOF), fmt(G.COUPLING_KP08_GAP),
                            fmt(G.ROOF_HOLE_DIAMETER)),
        "Motor sobre el techo, en el cajón (punteado): montaje en LI150-V3-04-02.",
        "El perno del carro va %s sobre el eje de la bandeja superior, a %s del eje hacia el fondo; las orejas "
        "del carro pisan los rodillos de los finales de carrera." % (fmt(G.CARRIAGE_PIN_RISE),
                                                                     fmt(G.CARRIAGE_PIN_RADIUS)),
        "Varilla de vínculo con sus rulemanes en los tornillos M4 de las tres cunas, a %s del lateral; las tres "
        "bandejas giran juntas." % fmt(CW - G.LINKAGE_X - G.STEEL_THICKNESS),
        "Posiciones de los agujeros en el lateral: LI150-V3-01-01 y su hoja H2.",
    ])
    return sh


# 05-00 Conjunto aire ---------------------------------------------------------------
def conjunto_aire():
    sh = Sheet("LI150-V3-05-00", "05-aire", "Conjunto aire", "—", "1 u", 5, "A3")
    x_rear = 175.0
    v = View(sh, x_rear, 40, mx=-1)
    chamber_side(v, z_top=CH + T)
    for z in G.AXIS_ZS:
        cuna_side(v, z, dashed=True)
    low, high = fan_side(v)
    lowest, backmost = deflector_side(v)
    pan_side(v, dashed=True)
    v.text((G.PIVOT_Y, G.AXIS_ZS[2] + 22), "bandejas (referencia)", 5.5, ha="center", va="bottom")
    v.text((FC.MODULE_Y, FC.Z_TOP + 6), "budinera", 5.5, ha="center", va="bottom")
    v.text((0, CH / 2), "fondo", 6, dx=4, ha="center", va="center", rot=90)
    v.text((CD, CH / 2), "puerta", 6, dx=-4, ha="center", va="center", rot=90)
    # Cotas
    v.ordinate("h", 0.0, [low, high], v.P(0, CH + T)[1] + 6, 1, zero="0 fondo", dpt=(0, CH + T))
    v.dim((high[0], CH + T), (CD, CH + T), "h", 16)  # chapa del ventilador desde la puerta
    v.ordinate("v", CH, [low], x_rear + 9, 1, zero="0 techo")
    v.ordinate("v", 0.0, [lowest], x_rear + 9, 1, zero="0 piso")
    v.ordinate("h", 0.0, [backmost], v.P(0, 0)[1] - 12, -1, zero="0 fondo", dpt=(0, -T))
    v.angle(low, 9, 0.0, G.FAN_SUPPORT_ANGLE, "%s°" % fmt(G.FAN_SUPPORT_ANGLE))
    xl = v.P(CD + T, 0)[0] - 13  # columna de globos del lado de la puerta
    a = math.radians(G.FAN_SUPPORT_ANGLE)
    c = G.FAN_SUPPORT_LENGTH / 2 - G.FAN_SHIFT_DOWN
    h = G.FAN_DEPTH / 2 - G.FAN_SUPPORT_THICKNESS
    fan = (low[0] + c * math.cos(a) - h * math.sin(a), low[1] + c * math.sin(a) + h * math.cos(a))  # centro
    V.balloon_columns(sh, [(2, v.P((low[0] + high[0]) / 2, (low[1] + high[1]) / 2), xl), (1, v.P(*fan), xl),
                           (3, v.P(lowest[0] - 20, lowest[1] + 10), xl)])
    sh.text((v.P(CD / 2, 0)[0], 282), "Corte por el centro de la cámara, visto desde el lateral opuesto", 7.5,
            ha="center", bold=True)
    rows = [(1, "Ventilador 6\" (Ø%s) 220 V" % fmt(G.FAN_DIAMETER), "comercial", 1),
            (2, "Chapa soporte del ventilador", "LI150-V3-05-01", 1),
            (3, "Deflector", "LI150-V3-05-02", 1),
            (4, "Autoperforante 4,2 × 13", "comercial", 12)]
    y = table(sh, NX, 282, [(9, "c"), (92, "l"), (34, "l"), (13, "c")], rows, ("Pos.", "Pieza", "Plano", "Cant."),
              rh=4.4, size=6)
    C.notes(sh, NX, y - 7, width=80, lines=[
        "Chapa del ventilador entre los laterales: borde alto contra el techo a %s de la puerta, borde bajo a %s de "
        "la puerta y %s del techo (%s°)." % (fmt(G.FAN_UPPER_FROM_DOOR), fmt(G.FAN_LOWER_FROM_DOOR),
                                             fmt(G.FAN_LOWER_FROM_ROOF), fmt(G.FAN_SUPPORT_ANGLE)),
        "Ventilador en la abertura de la chapa, corrido %s hacia el borde bajo." % fmt(G.FAN_SHIFT_DOWN),
        "Deflector bajo la bandeja inferior: paño vertical a %s del fondo, punto más bajo a %s del piso." % (
            fmt(G.DEFLECTOR_UPRIGHT_GAP), fmt(G.DEFLECTOR_LOWEST_Z)),
        "Cada pieza se fija con 3 autoperforantes por lado a los laterales (marcas V y D de LI150-V3-01-01 y 01-02).",
    ])
    return sh


# 06-00 Conjunto calor y humedad -----------------------------------------------------
def conjunto_calor():
    sh = Sheet("LI150-V3-06-00", "06-calor-humedad", "Conjunto calor y humedad", "—", "1 u", 2, "A3")
    # Frente (corte por el centro de la budinera, Y = MODULE_Y): u = 464 - X (husillo a la izquierda), v = Z
    ztop = 110.0
    f = View(sh, 40, 200)
    for b in ((-T, 0), (CW, CW + T)):
        f.fill_rect(b[0], -T, b[1], ztop)
        f.rect(b[0], -T, b[1], ztop, lw="contorno")
    f.fill_rect(0, -T, CW, 0)
    f.rect(0, -T, CW, 0, lw="contorno")
    for u0, s in ((0, 1), (CW, -1)):
        zt = FC.NURSERY_TOP_Z
        pts = [(u0, zt - FC.NURSERY_LEG), (u0 + s * FC.NURSERY_T, zt - FC.NURSERY_LEG),
               (u0 + s * FC.NURSERY_T, zt - FC.NURSERY_T), (u0 + s * FC.NURSERY_LEG, zt - FC.NURSERY_T),
               (u0 + s * FC.NURSERY_LEG, zt), (u0, zt)]
        f.poly(pts, lw="contorno")
    f.rect(FC.L_END_GAP, FC.Z_L, CW - FC.L_END_GAP, FC.Z_RIM, lw="fina")
    cu = CW / 2
    tl, bl = FC.PAN_TOP_L / 2, FC.PAN_BASE_L / 2
    f.poly([(cu - tl - FC.LIP_W, FC.Z_TOP), (cu - tl, FC.Z_TOP), (cu - tl, FC.Z_RIM), (cu - bl, FC.Z_PAN),
            (cu + bl, FC.Z_PAN), (cu + tl, FC.Z_RIM), (cu + tl, FC.Z_TOP), (cu + tl + FC.LIP_W, FC.Z_TOP)],
           closed=False, lw="contorno")
    f.rect(cu - FC.HEATER_L / 2, FC.Z_HEATER, cu + FC.HEATER_L / 2, FC.Z_PAN, lw="fina")
    f.rect(cu - FC.BACK_L / 2, FC.Z_BACK, cu + FC.BACK_L / 2, FC.Z_HEATER, lw="fina")
    xb = cu - (FC.PAN_BASE_L / 2 - FC.SPLASH_INSET)  # respaldo de la chapa de impacto, del lado del husillo
    z0 = FC.SPLASH_EDGE_Z
    zt = z0 + FC.SPLASH_BACK[2][1] - FC.SPLASH_BACK[0][1]
    f.rect(xb - FC.SPLASH_T, z0, xb, ztop, lw="contorno")
    f.breakline((xb - 6, ztop), (xb + 4, ztop))
    fz = FC.FUSE_Z
    fx = cu - (FC.PAN_BASE_L / 2 + FC.PAN_SLOPE_L * (fz - FC.Z_PAN))
    f.rect(fx - FC.FUSE_BODY_BACK, fz - FC.FUSE_BODY_D / 2, fx, fz + FC.FUSE_BODY_D / 2, lw="fina")
    f.dim((0, 0), (0, FC.NURSERY_TOP_Z), "v", -12)
    f.dim((FC.L_END_GAP, FC.Z_RIM), (CW - FC.L_END_GAP, FC.Z_RIM), "h", 26)
    f.dim((cu - tl, FC.Z_TOP), (cu + tl, FC.Z_TOP), "h", 14)
    f.dim((CW, 0), (CW, z0), "v", 8)
    f.dim((CW, 0), (CW, FC.Z_TOP), "v", 16)
    f.dim((CW, 0), (CW, FC.Z_PAN), "v", 24)
    xl = f.P(-T, 0)[0] - 15  # columna de globos a la izquierda, fuera de la cota de 55
    yt, yb = 274.0, f.P(0, -T)[1] - 8  # filas de globos arriba y abajo del frente
    V.balloon_columns(sh, [(1, f.P(FC.NURSERY_LEG / 2, FC.NURSERY_TOP_Z), xl), (6, f.P(xb - 1, ztop - 10), xl),
                           (7, f.P(fx - 3, fz), xl)])
    V.balloon_rows(sh, [(2, f.P(CW * 0.7, FC.Z_RIM - 6), yt), (3, f.P(cu + 60, FC.Z_PAN + 25), yt),
                        (4, f.P(cu + 40, FC.Z_HEATER + 2), yb), (5, f.P(cu + 100, FC.Z_BACK + 0.7), yb)])
    sh.text((f.P(CW / 2, 0)[0], 283), "Frente: corte por el centro de la budinera, sin la puerta", 7.5, ha="center",
            bold=True)
    # Corte lateral por el centro de la cámara, visto desde el lateral opuesto (fondo a la derecha)
    s_ = View(sh, 285, 75, mx=-1)
    chamber_side(s_, z_top=ztop)
    s_.rect(FC.NURSERY_Y[0], FC.NURSERY_TOP_Z - FC.NURSERY_LEG, FC.NURSERY_Y[1], FC.NURSERY_TOP_Z, ls="--",
            layer="REFERENCIA")
    pan_side(s_)
    y = FC.MODULE_Y
    s_.dim((0, FC.Z_TOP), (y, FC.Z_TOP), "h", 10)
    s_.dim((y - FC.PAN_TOP_W / 2, FC.Z_TOP), (y + FC.PAN_TOP_W / 2, FC.Z_TOP), "h", 4)
    s_.dim((0, 0), (FC.NURSERY_Y[0], 0), "h", -6)
    s_.dim((FC.NURSERY_Y[0], 0), (FC.NURSERY_Y[1], 0), "h", -6)
    sh.text((s_.P(CD / 2, 0)[0], 160), "Corte por el centro de la cámara, visto desde el lateral opuesto", 7.5,
            ha="center", bold=True)
    rows = [(1, "Soporte de la nacedora", "LI150-V3-06-01", 2),
            (2, "Perfil L de la budinera", "LI150-V3-06-02", 2),
            (3, "Budinera %s × %s × %s" % (fmt(FC.PAN_TOP_L), fmt(FC.PAN_TOP_W), fmt(FC.PAN_H)), "comercial", 1),
            (4, "Resistencia plana %s × %s" % (fmt(FC.HEATER_L), fmt(FC.HEATER_W)), "comercial", 1),
            (5, "Contraplaca", "LI150-V3-06-03", 1),
            (6, "Chapa de impacto del agua", "LI150-V3-06-04", 1),
            (7, "Fusible térmico KSD301A NC 175 °C", "comercial", 1),
            (8, "Remache pop de aluminio 3,2 × 8 (fusible)", "comercial", 2)]
    yy = table(sh, 296, 282, [(9, "c"), (63, "l"), (31, "l"), (10, "c")], rows, ("Pos.", "Pieza", "Plano", "Cant."),
               rh=4.4, size=5.4)
    C.notes(sh, 296, yy - 7, width=58, size=5.5, step=4.2, lines=[
        "Soportes de la nacedora en los laterales, cara de arriba a %s del piso." % fmt(FC.NURSERY_TOP_Z),
        "Perfiles L sobre los soportes, %s de juego en cada punta; la budinera se remacha a su ala vertical y "
        "apoya el labio en su borde." % fmt(FC.L_END_GAP),
        "Centro de la budinera a %s del fondo." % fmt(FC.MODULE_Y),
        "Resistencia contra la base de la budinera, apretada por la contraplaca; la contraplaca se remacha a "
        "los costados de la budinera.",
        "Fusible remachado a la punta de la budinera del lado del husillo, en serie con la resistencia.",
        "Chapa de impacto en la misma punta, borde del respaldo a %s del piso; recibe el chorro del aspersor."
        % fmt(FC.SPLASH_EDGE_Z),
    ])
    return sh


# 00 Conjunto general ---------------------------------------------------------------
def conjunto_general():
    sh = Sheet("LI150-V3-00", "", "Conjunto general", "—", "1 u", 10, "A3")
    TOT = G.LID_Z + 2 * T
    # Frente sin puerta: u = 482 - X, v = Z + 18
    f = View(sh, 45, 60)
    for b in ((0, T, T, G.LID_Z + T), (V.OUT_W - T, V.OUT_W, T, G.LID_Z + T), (0, V.OUT_W, 0, T),
              (T, V.OUT_W - T, CH + T, CH + 2 * T), (0, V.OUT_W, G.LID_Z + T, TOT)):
        f.rect(b[0], b[2], b[1], b[3], lw="contorno")
    X = lambda x: V.OUT_W - T - x  # noqa: E731
    for z in G.AXIS_ZS:
        zb = G.cuna_bottom(z) + T
        f.rect(X(G.CUNA_X_MAX), zb, X(G.CUNA_X_MIN), zb + G.CUNA_LEG, lw="fina")
    f.line((X(G.SCREW_X), G.SCREW_BOTTOM_Z + T), (X(G.SCREW_X), G.SCREW_TOP_Z + T), "fina")
    f.rect(X(G.MOTOR_X) - G.MOTOR_DIAMETER / 2, G.ROOF_TOP_Z + T, X(G.MOTOR_X) + G.MOTOR_DIAMETER / 2,
           G.ROOF_TOP_Z + T + G.MOTOR_LENGTH, lw="fina")
    bx, by = G.panel_box_origin()
    f.rect(X(bx + G.PANEL_BOX[0]), G.ROOF_TOP_Z + T, X(bx), G.ROOF_TOP_Z + T + G.PANEL_BOX[2], lw="fina")
    f.rect(T, FC.Z_PAN + T, V.OUT_W - T, FC.Z_TOP + T, ls="--", layer="REFERENCIA")
    for u in (V.FOOT_INSET, V.OUT_W - V.FOOT_INSET):
        f.rect(u - V.FOOT_D / 2, -V.FOOT_H, u + V.FOOT_D / 2, 0, lw="contorno")
    f.dim((0, -V.FOOT_H), (V.OUT_W, -V.FOOT_H), "h", -6)
    f.dim((0, 0), (0, TOT), "v", -8)
    f.dim((V.OUT_W, T), (V.OUT_W, CH + T), "v", 8)
    f.dim((V.OUT_W, CH + 2 * T), (V.OUT_W, G.LID_Z + T), "v", 8)
    f.dim((T, CH / 2), (V.OUT_W - T, CH / 2), "h", 0.01)
    sh.text((f.P(V.OUT_W / 2, 0)[0], f.P(0, TOT)[1] + 8), "Frente, sin puerta", 8, ha="center", bold=True)
    # Corte lateral: u = Y (fondo a la derecha), v = Z
    s_ = View(sh, 215, 60 + T / 10, mx=-1)
    chamber_side(s_)
    for z in G.AXIS_ZS:
        cuna_side(s_, z)
    fan_side(s_)
    deflector_side(s_)
    pan_side(s_)
    s_.rect(by, G.ROOF_TOP_Z, by + G.PANEL_BOX[1], G.ROOF_TOP_Z + G.PANEL_BOX[2], lw="fina")
    (px, py), (plx, ply, plz) = G.PUMP_BOX_ORIGIN, G.PUMP_BOX
    s_.rect(py, G.ROOF_TOP_Z, py + ply, G.ROOF_TOP_Z + plz, lw="fina")
    s_.line((G.SCREW_Y, G.SCREW_BOTTOM_Z), (G.SCREW_Y, G.SCREW_TOP_Z), "fina")
    s_.dim((-T, -T), (CD + T, -T), "h", -6)
    s_.dim((CD + T, -T), (CD + T, G.LID_Z + T), "v", -8)
    sh.text((s_.P(CD / 2, 0)[0], f.P(0, TOT)[1] + 8), "Corte por el centro, visto desde el lateral opuesto", 8,
            ha="center", bold=True)
    low, high = PL.fan_sheet()[:2]
    lowest, _ = V.deflector_profile()[1:]
    balloons = []
    for view, x0, x1, pts in ((f, f.P(0, 0)[0] - 19, f.P(V.OUT_W, 0)[0] + 21,
                               [(1, (T / 2, 600)), (7, (V.OUT_W / 2, G.ROOF_TOP_Z + T + 60)),
                                (3, (X(G.CUNA_X_MIN) - 40, G.cuna_bottom(G.AXIS_ZS[1]) + T + 5)),
                                (4, (X(G.SCREW_X), 750)), (6, (V.OUT_W / 2, FC.Z_TOP + T))]),
                              (s_, s_.P(CD + T, 0)[0] - 17, s_.P(-T, 0)[0] + 15,
                               [(5, ((low[0] + high[0]) / 2, (low[1] + high[1]) / 2)), (5, (lowest[0], lowest[1] + 3)),
                                (2, (CD + T / 2, 500))])):
        mid = (x0 + x1) / 2
        for num, to in pts:
            q = view.P(*to)
            balloons.append((num, q, x0 if q[0] < mid else x1))
    V.balloon_columns(sh, balloons, avoid={f.P(0, 0)[0] - 19: [f.P(0, TOT / 2)[1]]})  # texto de la cota de 1140
    rows = [(1, "Mueble", "LI150-V3-01-00"), (2, "Puerta", "LI150-V3-02-00"), (3, "Bandejas (3)", "LI150-V3-03-00"),
            (4, "Rotación", "LI150-V3-04-00"), (5, "Aire", "LI150-V3-05-00"), (6, "Calor y humedad", "LI150-V3-06-00"),
            (7, "Cajón y tablero eléctrico y de control", "LI150-V3-07-00")]
    y = table(sh, 290, 282, [(10, "c"), (70, "l"), (32, "l")], rows, ("Pos.", "Conjunto", "Plano"), rh=4.6)
    C.notes(sh, 290, y - 7, width=62, lines=[
        "Exterior %s × %s × %s sobre patas de %s." % (fmt(V.OUT_W), fmt(CD + 2 * T), fmt(TOT), fmt(V.FOOT_H)),
        "Cámara %s × %s × %s; cajón %s × %s × %s sobre el techo." % (fmt(CW), fmt(CD), fmt(CH), fmt(CW),
                                                                    fmt(G.DRAWER_DEPTH), fmt(G.DRAWER_HEIGHT)),
        "Tres bandejas con los ejes a %s del fondo y a %s, %s y %s del techo." % (
            fmt(G.PIVOT_Y), *(fmt(CH - z) for z in reversed(G.AXIS_ZS))),
        "Árbol de planos: LI150-V3-AP.",
    ])
    return sh


# AP Árbol de planos ----------------------------------------------------------------
TREE = [
    ("LI150-V3-01-00", "Conjunto mueble", [("01-01", "Lateral del husillo"), ("01-02", "Lateral opuesto"),
                                           ("01-03", "Tapa superior"), ("01-04", "Tapa inferior"),
                                           ("01-05", "Techo (divisor)"), ("01-06", "Frente del cajón"),
                                           ("01-07", "Fondo"), ("01-08", "Perfiles de chapa de los cantos")]),
    ("LI150-V3-02-00", "Conjunto puerta", [("02-01", "Placa puerta"), ("02-02", "Perfil U de la puerta")]),
    ("LI150-V3-03-00", "Conjunto bandeja", [("03-01", "Cuna"), ("03-02", "Chapa ranurada de bandeja"),
                                            ("03-03", "Malla y cortes de maple"), ("03-04", "Varilla de vínculo"),
                                            ("03-05", "Fleje une cunas"), ("03-06", "Bandeja nacedora (piso)")]),
    ("LI150-V3-04-00", "Conjunto rotación", [("04-01", "Carro"), ("04-02", "Montaje del motor"),
                                             ("04-03", "Perno del carro, planchuela y tacos de los reed")]),
    ("LI150-V3-05-00", "Conjunto aire", [("05-01", "Chapa soporte del ventilador"), ("05-02", "Deflector")]),
    ("LI150-V3-06-00", "Conjunto calor y humedad", [("06-01", "Soporte de la nacedora"),
                                                    ("06-02", "Perfil L de la budinera"), ("06-03", "Contraplaca"),
                                                    ("06-04", "Chapa de impacto del agua"),
                                                    ("06-05", "Ménsula del aspersor"),
                                                    ("06-06", "Caja de bomba y electroválvula")]),
    ("LI150-V3-07-00", "Cajón y tablero eléctrico y de control", [("07-01", "Gabinete de la placa Olivia")]),
]
TEMPLATES = [("P-01", "Lateral del husillo, parte superior"), ("P-02", "Lateral del husillo, parte inferior"),
             ("P-03", "Lateral opuesto, parte superior"), ("P-04", "Lateral opuesto, parte inferior"),
             ("P-05", "Techo"), ("P-06", "Cunas"), ("P-07", "Chapa soporte del ventilador")]


def arbol():
    sh = Sheet("LI150-V3-AP", "", "Árbol de planos", "—", "—", 1, "A3", name="arbol")
    x0, x1, x2 = 25.0, 90.0, 175.0
    rows = sum(len(c[2]) for c in TREE) + len(TREE)
    step = min(4.6, 240.0 / rows)
    y = 272.0
    top = y
    blocks = []
    for code, title, kids in TREE:
        yc_top = y
        for kc, kt in kids:
            sh.line((x2 - 6, y), (x2 - 1, y), "fina", layer="TEXTO")
            sh.text((x2, y), "LI150-V3-%s  %s" % (kc, kt), 6, va="center")
            y -= step
        yk = (yc_top + y + step) / 2
        sh.line((x2 - 6, yc_top), (x2 - 6, y + step), "fina", layer="TEXTO")
        sh.line((x1 + 72, yk), (x2 - 6, yk), "fina", layer="TEXTO")
        sh.text((x1, yk), code, 6.5, va="center", bold=True)
        sh.text((x1, yk - 3.2), title, 5.5, va="center")
        blocks.append(yk)
        y -= step * 0.8
    sh.line((x1 - 6, blocks[0]), (x1 - 6, blocks[-1]), "fina", layer="TEXTO")
    for yk in blocks:
        sh.line((x1 - 6, yk), (x1 - 1, yk), "fina", layer="TEXTO")
    ym = (blocks[0] + blocks[-1]) / 2
    sh.line((x0 + 30, ym), (x1 - 6, ym), "fina", layer="TEXTO")
    sh.text((x0, ym), "LI150-V3-00", 7, va="center", bold=True)
    sh.text((x0, ym - 3.5), "Conjunto general", 5.5, va="center")
    sh.text((x0, top + 6), "Planos de la LibreIncu 150 v3", 8, bold=True)
    ty = 272.0
    sh.text((300, ty), "Plantillas de perforación (1:1)", 7, bold=True)
    for i, (c, t_) in enumerate(TEMPLATES):
        sh.text((300, ty - 6 - 4.6 * i), "LI150-V3-%s  %s" % (c, t_), 6)
    C.notes(sh, 300, ty - 6 - 4.6 * len(TEMPLATES) - 8, width=55, lines=[
        "Código LI150-V3-CC-PP: CC conjunto, PP pieza; 00 es el plano de conjunto.",
        "Los detalles a otra escala van en otra hoja del mismo plano, con el código seguido de H2, H3.",
        "Cada plano en PDF. Las piezas que se cortan tienen además su DXF de corte a 1:1 en corte/.",
    ])
    return sh


SHEETS = [conjunto_general, conjunto_rotacion, conjunto_aire, conjunto_calor, arbol]


def main():
    G.check_datums()
    return C.save_all(SHEETS)


if __name__ == "__main__":
    main()
