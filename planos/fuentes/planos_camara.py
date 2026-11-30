"""Planos de piezas de la cámara de la LibreIncu 150 v3: bandejas, rotación, aire, calor y humedad.

03-01 Cuna, 03-04 Varilla de vínculo, 04-01 Carro, 04-03 Perno del carro, planchuela y tacos de los reed,
05-01 Chapa soporte del ventilador, 05-02 Deflector, 06-01 Soporte de la nacedora, 06-02 Perfil L de la
budinera, 06-03 Contraplaca y 06-04 Chapa de impacto del agua.

Toma las cotas de LibreIncu_Rediseno_Despiece.py, fuente_calor.py, plantillas_perforacion.py y del
desarrollo del carro (carro_portatuercas_corredera-Body.dxf), con la hoja de planos_v3.py.
Uso: python3 -I planos/fuentes/planos_camara.py
"""

from __future__ import annotations

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import planos_v3 as V  # noqa: E402
from planos_v3 import FC, G, PL, PLANOS, RED, Sheet, View, fmt, table  # noqa: E402

CARRO_DXF = os.path.join(RED, "carro_portatuercas_corredera-Body.dxf")

# Fijaciones de piezas de chapa que no están en el CAD [S]
SHEET_HOLE = 4.5  # agujero de paso de los autoperforantes 4,2 en pestañas y perfiles
CUNA_CORNER = "inglete a 45°, soldadas"  # [S] esquinas de la cuna
L_BUDINERA_T = FC.L_T  # [S] espesor del perfil L de la budinera
SPLASH_R = 10.0  # [P] radio de las dos esquinas de las alas (ALT-INC001-12-02)
SPLASH_BEND_R = 2.0  # [P] radio de plegado
NOTES_X = 245.0


def notes(sh, x, y, lines, size=6.0, step=4.6, width=None):
    """Renglones de texto desde (x, y) hacia abajo; con `width` (caracteres) se cortan las líneas largas."""
    if width:
        import textwrap
        out = []
        for line in lines:
            out += textwrap.wrap(line, width, subsequent_indent="  ") or [""]
        lines = out
    for i, s in enumerate(lines):
        sh.text((x, y - step * i), s, size)
    return y - step * len(lines)


def read_dxf(path):
    """LINE, ARC y CIRCLE de un DXF (R12 o 2000): lista de ('line', p, q), ('arc', c, r, a0, a1), ('circle', c, r)."""
    lines = open(path, encoding="utf-8", errors="replace").read().split("\n")
    pairs = [(lines[i].strip(), lines[i + 1].strip()) for i in range(0, len(lines) - 1, 2)]
    start = [k for k, (c, v) in enumerate(pairs) if c == "2" and v == "ENTITIES"][0]
    ents, cur = [], None
    for c, v in pairs[start + 1:]:
        if c == "0":
            if cur:
                ents.append(cur)
            if v == "ENDSEC":
                break
            cur = {"type": v}
        elif cur is not None:
            cur.setdefault(c, v)
    out = []
    for e in ents:
        g = lambda k: float(e.get(k, 0.0))  # noqa: E731
        if e["type"] == "LINE":
            out.append(("line", (g("10"), g("20")), (g("11"), g("21"))))
        elif e["type"] == "ARC":
            out.append(("arc", (g("10"), g("20")), g("40"), g("50"), g("51")))
        elif e["type"] == "CIRCLE":
            out.append(("circle", (g("10"), g("20")), g("40")))
    return out


def save_all(sheets):
    out = []
    for make in sheets:
        sh = make()
        base = sh.save()
        out.append((sh.code, sh.title, os.path.relpath(base, PLANOS)))
        print("%s  %s" % (sh.code, os.path.relpath(base, PLANOS)))
    return out


# 03-01 Cuna -------------------------------------------------------------------
def cuna():
    sh = Sheet("LI150-V3-03-01", "03-bandejas", "Cuna", "Perfil L 10 × 10 × 3,2", "3 u", 5, "A3")
    leg, t = G.CUNA_LEG, G.STEEL_THICKNESS
    W, D = G.CUNA_WIDTH, G.CUNA_DEPTH
    back = G.PIVOT_Y - D / 2  # Y de la cara exterior del travesaño del fondo
    pivot, link = G.PIVOT_Y - back, G.LINKAGE_Y - back  # desde el extremo del fondo
    out_h, out_o = G.stub_out("derecha"), G.stub_out("izquierda")
    # Planta: u = desde la cara exterior del brazo del husillo (a la izquierda), v = desde el frente (abajo)
    p = View(sh, 70, 110)
    p.rect(0, 0, W, D, lw="contorno")
    p.rect(t, t, W - t, D - t, lw="fina")
    p.rect(leg, leg, W - leg, D - leg, lw="contorno")
    for (u0, v0), (du, dv) in (((0, 0), (1, 1)), ((W, 0), (-1, 1)), ((0, D), (1, -1)), ((W, D), (-1, -1))):
        p.line((u0, v0), (u0 + du * leg, v0 + dv * leg), lw="fina")
    vp, vl = D - pivot, D - link
    for u0, u1, vv in ((-out_h, 0, vp), (W, W + out_o, vp)):
        p.rect(u0, vv - G.STUB_DIAMETER / 2, u1, vv + G.STUB_DIAMETER / 2, lw="contorno")
    # Tornillo de la varilla: cabeza adentro, tuerca, rulemán 624 (de la varilla) y autofrenante afuera
    sd, sl = G.LINK_SCREW
    hd, hh = G.LINK_SCREW_HEAD
    nut, bw, lock = G.LINK_NUT[1], G.LINK_BEARING[2], G.LINK_LOCKNUT[1]
    link_out = sl - t  # el tornillo sale de la cara exterior del brazo
    for u0, u1, w, ls in ((t, t + hh, hd, "-"), (-link_out, 0, sd, "-"), (-nut, 0, G.LINK_NUT[0], "-"),
                          (-nut - bw, -nut, G.LINK_BEARING[1], "--"),
                          (-nut - bw - lock, -nut - bw, G.LINK_LOCKNUT[0], "-")):
        p.rect(min(u0, u1), vl - w / 2, max(u0, u1), vl + w / 2, lw="contorno", ls=ls)
    p.line((-out_h - 12, vp), (W + out_o + 12, vp), "eje", "-.", layer="EJES")
    p.text((W + out_o + 12, vp), "eje", 6, dx=1, ha="left", va="center")
    p.dim((0, 0), (W, 0), "h", -8)
    p.dim((W, 0), (W, D), "v", 18)
    p.dim((-out_h, vp), (0, vp), "h", 6)
    p.dim((W, vp), (W + out_o, vp), "h", 6)
    p.dim((-link_out, vl), (0, vl), "h", 9)
    p.dim((0, D), (0, vp), "v", -12)
    p.dim((0, D), (0, vl), "v", -20)
    sh.text((p.P(W / 2, 0)[0], p.P(0, D)[1] + 8), "Planta (frente abajo, brazo del husillo a la izquierda)", 7.5,
            ha="center", bold=True)
    p.text((W / 2, D / 2), "travesaños y brazos: ala vertical afuera,\nala horizontal adentro y abajo", 6,
           ha="center", va="center")
    p.text((0, D - 20), "fondo", 6, dx=4, ha="left", va="top")
    rows = [
        (1, "Brazo del husillo", "L 10 × 10 × 3,2", 1, "%s; agujeros Ø%s del eje y Ø%s de la varilla" % (
            fmt(D), fmt(G.STUB_DIAMETER), fmt(G.LINK_HOLE_DIAMETER))),
        (2, "Brazo opuesto", "L 10 × 10 × 3,2", 1, "%s; agujero Ø%s del eje" % (fmt(D), fmt(G.STUB_DIAMETER))),
        (3, "Travesaño", "L 10 × 10 × 3,2", 2, fmt(W)),
        (4, "Muñón del lado del husillo", "barra Ø8", 1, "%s, soldado; sale %s" % (fmt(G.STUB_LENGTHS["derecha"]),
                                                                                 fmt(out_h))),
        (5, "Muñón del lado opuesto", "barra Ø8", 1, "%s, soldado; sale %s" % (fmt(G.STUB_LENGTHS["izquierda"]),
                                                                             fmt(out_o))),
        (6, "Tornillo de la varilla", "M4 × %s Allen" % fmt(G.LINK_SCREW[1]), 1,
         "con tuerca M4 contra el ala; afuera, rulemán y autofrenante"),
        (7, "Planchuela del perno del carro", "LI150-V3-04-03", "1 (sup.)", "soldada a la cara exterior"),
        (8, "Perno del carro", "LI150-V3-04-03", "1 (sup.)", "soldado a la planchuela"),
            (9, "Imán de los reed", "comercial", "1 (sup.)", "%s × %s, pegado" % (fmt(G.REED_BODY[0]), fmt(G.REED_BODY[1]))),
    ]
    y = table(sh, NOTES_X, 282, [(9, "c"), (44, "l"), (30, "l"), (14, "c"), (66, "l")], rows,
              ("Pos.", "Pieza", "Material o plano", "Cant.", "Medida"), rh=4.4, size=5.6)
    notes(sh, NOTES_X, y - 7, [
        "Por cuna. Las tres cunas son iguales; la superior lleva además 7, 8 y 9.",
        "Medidas por fuera; esquinas a %s." % CUNA_CORNER,
        "Agujeros en el ala vertical (plantilla LI150-V3-P-06): Ø%s de los muñones, centro a %s del borde de"
        % (fmt(G.STUB_DIAMETER), fmt(G.CUNA_HOLE_FROM_BOTTOM)),
        "abajo; Ø%s del tornillo de la varilla, centro a %s del borde de abajo." % (
            fmt(G.LINK_HOLE_DIAMETER), fmt(G.LINK_HOLE_FROM_BOTTOM)),
        "Tornillo de la varilla: cabeza adentro de la cuna, sobre el ala horizontal; el rulemán 624 va a",
        "presión en la varilla (LI150-V3-03-04) y la autofrenante lo retiene.",
        "Muñones: terminan dentro del KFL08, a %s del lateral." % fmt(G.stub_end_gap("derecha")),
        "Imán: canto contra el borde de arriba del brazo, a %s del eje hacia el fondo." % fmt(-G.MAGNET_FROM_AXIS),
        "Perno del carro: %s sobre el eje; la planchuela va a %s del extremo del fondo." % (
            fmt(G.CARRIAGE_PIN_RISE), fmt(G.PIVOT_Y - G.CARRIAGE_PIN_RADIUS - back)),
        "Brazos, agujeros, planchuela e imán: LI150-V3-03-01 H2.",
    ])
    return sh


def cuna_brazos():
    """03-01 H2: brazos de la cuna vistos desde afuera, a 1:2."""
    sh = Sheet("LI150-V3-03-01", "03-bandejas", "Cuna: brazos", "Perfil L 10 × 10 × 3,2", "3 u", 2, "A3",
               sheet="H2")
    leg, t = G.CUNA_LEG, G.STEEL_THICKNESS
    D = G.CUNA_DEPTH
    back = G.PIVOT_Y - D / 2
    pivot, link = G.PIVOT_Y - back, G.LINKAGE_Y - back
    # Brazo del husillo visto desde afuera: u desde el extremo del fondo (izquierda), v desde abajo
    b = View(sh, 40, 190)
    pw, pt_ = G.CARRIAGE_PLATE
    rise = G.CARRIAGE_PIN_RISE + G.CUNA_HOLE_FROM_BOTTOM
    plate_at = G.PIVOT_Y - G.CARRIAGE_PIN_RADIUS - back
    magnet = D / 2 + G.MAGNET_FROM_AXIS
    b.rect(0, 0, D, leg, lw="contorno")
    b.line((0, leg - t), (D, leg - t), ls="--", layer="OCULTAS")
    b.hole((pivot, G.CUNA_HOLE_FROM_BOTTOM), G.STUB_DIAMETER)
    b.hole((link, G.LINK_HOLE_FROM_BOTTOM), G.LINK_HOLE_DIAMETER)
    # Variante superior: planchuela del perno del carro e imán
    b.poly([(plate_at - pw / 2, 0), (plate_at + pw / 2, 0), (plate_at + pw / 2, rise)], closed=False,
           ls="--", layer="REFERENCIA")
    b.poly([(plate_at - pw / 2, rise), (plate_at - pw / 2, 0)], closed=False, ls="--", layer="REFERENCIA")
    b.arc((plate_at, rise), pw / 2, 0, 180, ls="--", layer="REFERENCIA")
    b.circle((plate_at, rise), G.CARRIAGE_PIN_DIAMETER, ls="--", layer="REFERENCIA")
    b.cross((plate_at, rise), 3)
    ml, mb = G.REED_BODY[0], G.REED_BODY[1]
    b.rect(magnet - ml / 2, leg - mb, magnet + ml / 2, leg, ls="--", layer="REFERENCIA")
    b.dim((0, 0), (D, 0), "h", -8)
    b.dim((0, leg), (link, leg), "h", 8)
    b.dim((0, leg), (pivot, leg), "h", 15)
    b.dim((0, leg), (magnet, leg), "h", 22)
    b.dim((0, 0), (plate_at, 0), "h", -15)
    b.dim((pivot, 0), (pivot, G.CUNA_HOLE_FROM_BOTTOM), "v", 8)
    b.dim((link, 0), (link, G.LINK_HOLE_FROM_BOTTOM), "v", 8)
    b.dim((plate_at + pw / 2, 0), (plate_at + pw / 2, rise), "v", 6)
    b.dim((D, 0), (D, leg), "v", 6)
    sh.text((b.P(0, 0)[0], b.P(0, leg)[1] + 33), "Brazo del husillo visto desde afuera", 7.5, bold=True)
    b.text((0, 0), "extremo del fondo", 5.5, dy=-20, ha="left", va="top")
    sh.text((b.P(0, 0)[0], b.P(0, 0)[1] - 27), "Punteado: planchuela del perno del carro e imán de los reed, solo en la"
            " cuna superior.", 6)
    # Brazo opuesto
    o = View(sh, 40, 95)
    o.rect(0, 0, D, leg, lw="contorno")
    o.line((0, leg - t), (D, leg - t), ls="--", layer="OCULTAS")
    o.hole((pivot, G.CUNA_HOLE_FROM_BOTTOM), G.STUB_DIAMETER)
    o.dim((0, leg), (pivot, leg), "h", 8)
    o.dim((0, 0), (D, 0), "h", -8)
    o.dim((pivot, 0), (pivot, G.CUNA_HOLE_FROM_BOTTOM), "v", 8)
    sh.text((40, 95 + leg / 2 + 14), "Brazo opuesto visto desde afuera", 7.5, bold=True)
    # Corte del perfil
    c = View(sh, 40, 50)
    c.poly([(0, 0), (leg, 0), (leg, t), (t, t), (t, leg), (0, leg)], lw="contorno")
    c.fill_rect(0, 0, leg, t)
    c.fill_rect(0, 0, t, leg)
    c.dim((0, 0), (leg, 0), "h", -5)
    c.dim((0, 0), (0, leg), "v", -5)
    sh.text((60, 54), "Corte del perfil L %s × %s × %s: ala vertical afuera, ala horizontal adentro y abajo."
            % (fmt(leg), fmt(leg), fmt(t)), 6)
    notes(sh, NOTES_X, 120, [
        "Muñón: agujero Ø%s, centro a %s del borde de abajo del ala vertical (plantilla LI150-V3-P-06)." % (
            fmt(G.STUB_DIAMETER), fmt(G.CUNA_HOLE_FROM_BOTTOM)),
        "Tornillo de la varilla: agujero Ø%s, centro a %s del borde de abajo." % (
            fmt(G.LINK_HOLE_DIAMETER), fmt(G.LINK_HOLE_FROM_BOTTOM)),
        "Distancias desde el extremo del fondo; el eje va en el centro del brazo.",
        "Planchuela y perno del carro: LI150-V3-04-03.",
        "Imán de los reed: %s × %s, canto contra el borde de arriba." % (fmt(G.REED_BODY[0]), fmt(G.REED_BODY[1])),
    ])
    return sh


# 03-04 Varilla de vínculo --------------------------------------------------------
def varilla():
    sh = Sheet("LI150-V3-03-04", "03-bandejas", "Varilla de vínculo", "Planchuela 20 × 3,2", "1 u", 2, "A4")
    L, Wd = G.LINKAGE_LENGTH, G.LINKAGE_WIDTH
    z0 = (G.AXIS_ZS[0] + G.AXIS_ZS[-1] - L) / 2
    holes = [z - z0 for z in G.AXIS_ZS]
    v = View(sh, 30, 130)
    v.rect(0, 0, L, Wd, lw="contorno")
    for u in holes:
        v.hole((u, Wd / 2), G.LINK_BEARING[1])
    v.line((-5, Wd / 2), (L + 5, Wd / 2), "eje", "-.", layer="EJES")
    v.dim((0, Wd), (holes[0], Wd), "h", 6)
    v.dim((0, Wd), (holes[1], Wd), "h", 12)
    v.dim((0, Wd), (holes[2], Wd), "h", 18)
    v.dim((0, 0), (L, 0), "h", -8)
    v.dim((L, 0), (L, Wd), "v", 8)
    v.text((holes[0], Wd / 2), "3 × Ø%s a presión" % fmt(G.LINK_BEARING[1]), 6, dy=-16, ha="center", va="top")
    c = View(sh, 20 + L / 2 + 25, 130)
    c.fill_rect(0, 0, G.STEEL_THICKNESS, Wd)
    c.rect(0, 0, G.STEEL_THICKNESS, Wd, lw="contorno")
    c.dim((0, 0), (G.STEEL_THICKNESS, 0), "h", -6)
    notes(sh, 20, 95, [
        "Agujeros a %s entre centros: los ejes de las tres bandejas." % fmt(G.TRAY_AXIS_SPACING),
        "En cada agujero, un rulemán 624 (%s × %s × %s) a presión, centrado en el espesor." % tuple(
            fmt(x) for x in G.LINK_BEARING),
        "Los rulemanes van en los tornillos M4 de las tres cunas, del lado del husillo; la cara de la",
        "planchuela queda a %s del lateral. Tornillos a %s del eje de cada bandeja, hacia el fondo, y %s" % (
            fmt(G.CHAMBER_WIDTH - G.LINKAGE_X - G.STEEL_THICKNESS), fmt(G.LINKAGE_ARM), fmt(G.LINK_Z_OFFSET)),
        "más arriba (LI150-V3-03-01).",
    ])
    return sh


# 04-01 Carro -------------------------------------------------------------------
def carro():
    sh = Sheet("LI150-V3-04-01", "04-rotacion", "Carro", "Chapa acero 3,2", "1 u", 1, "A3")
    ents = read_dxf(CARRO_DXF)
    v = View(sh, 70, 150)  # u = fx, v = fy del desarrollo
    for e in ents:
        if e[0] == "line":
            v.line(e[1], e[2], lw="contorno", layer="CORTE")
        elif e[0] == "arc":
            sh.arc(v.P(*e[1]), e[2] * v.k, e[3], e[4], "contorno", layer="CORTE")
        else:
            v.hole(e[1], 2 * e[2])
    f0, f1 = G.CARRIAGE_TWIST
    nx0, nx1 = G.CARRIAGE_NECK_FX
    for s in (1, -1):
        for fy, ls in ((f0, "--"), (f1, "-.")):
            v.line((nx0 - 6, s * fy), (nx1 + 6, s * fy), "fina", ls, layer="EJES")
        v.line((G.CARRIAGE_EAR_AXIS_FX, s * (f0 - 4)), (G.CARRIAGE_EAR_AXIS_FX, s * (G.CARRIAGE_RING_FY + 12)),
               "eje", "-.", layer="EJES")
    s0, s1 = G.CARRIAGE_SLOT_FX
    v.line((s0, 0), (s1, 0), "eje", "-.", layer="EJES")
    ax = G.CARRIAGE_EAR_AXIS_FX
    ry = G.CARRIAGE_RING_FY
    v.dim((ax, ry), (ax, -ry), "v", 42, text=fmt(2 * ry))
    v.dim((nx1 + 6, f0), (nx1 + 6, f1), "v", 14)
    v.dim((nx1 + 6, -f0), (nx1 + 6, f0), "v", 22)
    v.dim((s0, 0), (s1, 0), "h", -32, text="%s (recorrido del perno)" % fmt(s1 - s0))
    v.dim((s0, -ry), (ax, -ry), "h", -24)
    v.text((ax, ry), "Ø10,5", 6, dx=8, dy=6, ha="left")
    xs = [p for e in ents if e[0] == "line" for p in (e[1][0], e[2][0])]
    sh.text((v.P(min(xs), 0)[0], v.P(0, ry + 20)[1]), "Desarrollo (chapa plana)", 8, bold=True)
    rows = [("Agujero Ø10,5", "2", "tuerca T8 antijuego, en dos mitades"),
            ("Agujero Ø3,4", "8", "tornillos M3 × 12 con tuerca, de la brida de la tuerca"),
            ("Ranura de 8", "1", "perno del carro Ø%s (LI150-V3-04-03)" % fmt(G.CARRIAGE_PIN_DIAMETER))]
    y = table(sh, NOTES_X, 282, [(30, "l"), (10, "c"), (100, "l")], rows, ("Elemento", "Cant.", "Para"), rh=4.6)
    notes(sh, NOTES_X, y - 7, [
        "Contorno: carro_portatuercas_corredera-Body.dxf, sin cambios.",
        "1. Torcer cada cuello 90° entre las líneas de trazos (%s) y la de trazo y punto (%s), sobre el eje" % (
            fmt(f0), fmt(f1)),
        "    de la oreja (línea de trazo y punto vertical), con una plantilla.",
        "2. Plegar cada oreja 90° hacia el fondo sobre la línea de trazo y punto horizontal.",
        "Montado: el alma queda vertical, en el plano del husillo, y las orejas horizontales, centradas",
        "en el husillo; la ranura apunta al eje de la bandeja superior.",
        "Las orejas pisan los rodillos de los finales de carrera (LI150-V3-04-00).",
    ])
    return sh


# 04-03 Piezas chicas de la rotación -----------------------------------------------
def piezas_rotacion():
    sh = Sheet("LI150-V3-04-03", "04-rotacion", "Perno del carro, planchuela y tacos de los reed", "ver lista", "—",
               1, "A4", name="perno-planchuela-y-tacos")
    pw, pt_ = G.CARRIAGE_PLATE
    rise = G.CARRIAGE_PIN_RISE + G.CUNA_HOLE_FROM_BOTTOM
    pin_len = G.CARRIAGE_WEB_X + 3.0 - (G.CUNA_X_MAX + pt_)
    # 1. Planchuela: vista de frente y de canto
    a = View(sh, 30, 80)
    a.poly([(0, rise), (0, 0), (pw, 0), (pw, rise)], closed=False, lw="contorno")
    a.arc((pw / 2, rise), pw / 2, 0, 180, lw="contorno")
    a.cross((pw / 2, rise), 4)
    a.dim((0, 0), (pw, 0), "h", -6)
    a.dim((pw, 0), (pw, rise), "v", 8)
    a.dim((pw, 0), (pw, rise + pw / 2), "v", 16)
    a.text((pw / 2, rise), "R%s" % fmt(pw / 2), 6, dx=2, dy=8, ha="left")
    a2 = View(sh, 75, 80)
    a2.fill_rect(0, 0, pt_, rise + pw / 2)
    a2.rect(0, 0, pt_, rise + pw / 2, lw="contorno")
    a2.dim((0, 0), (pt_, 0), "h", -6)
    sh.text((30, 150), "1. Planchuela del perno del carro", 7.5, bold=True)
    notes(sh, 30, 144, ["Planchuela %s × %s; 1 u." % (fmt(pw), fmt(pt_)),
                        "Soldada a la cara exterior del brazo del husillo de la", "cuna superior (LI150-V3-03-01)."],
          size=6, step=4.2)
    # 2. Perno del carro
    b = View(sh, 110, 100)
    d = G.CARRIAGE_PIN_DIAMETER
    b.rect(0, -d / 2, pin_len, d / 2, lw="contorno")
    b.line((-4, 0), (pin_len + 4, 0), "eje", "-.", layer="EJES")
    b.dim((0, d / 2), (pin_len, d / 2), "h", 6)
    b.dim((pin_len, -d / 2), (pin_len, d / 2), "v", 6, text="Ø%s" % fmt(d))
    sh.text((110, 150), "2. Perno del carro", 7.5, bold=True)
    notes(sh, 110, 144, ["Barra de acero Ø%s (la ranura del carro mide 8); 1 u." % fmt(d),
                         "Soldado a la planchuela, con el centro a %s del" % fmt(rise),
                         "borde de abajo de la cuna (%s sobre el eje)." % fmt(G.CARRIAGE_PIN_RISE),
                         "Del otro lado del carro: arandela plana M8 y",
                         "arandela de retención a presión Ø8."],
          size=6, step=4.2)
    # 3. Taco de los reed
    L, B = G.REED_BODY[0], G.REED_BODY[1]
    c = View(sh, 200, 90)
    c.rect(0, 0, L, B, lw="contorno")
    c.dim((0, 0), (L, 0), "h", -6)
    c.dim((L, 0), (L, B), "v", 6)
    c2 = View(sh, 200, 70)
    c2.rect(0, 0, L, G.REED_SPACER, lw="contorno")
    c2.dim((L, 0), (L, G.REED_SPACER), "v", 6)
    sh.text((200, 150), "3. Taco de los reed", 7.5, bold=True)
    notes(sh, 200, 144, ["Madera o plástico, %s × %s × %s; 2 u." % (fmt(L), fmt(B), fmt(G.REED_SPACER)),
                         "Entre el lateral y cada reed: deja 8 entre el", "reed y el imán."], size=6, step=4.2)
    return sh


# 05-01 Chapa soporte del ventilador ------------------------------------------------
def fan_tab_cut():
    """Punto del largo de la chapa desde el que la pestaña se corta contra el techo, y el ángulo."""
    a = math.radians(G.FAN_SUPPORT_ANGLE)
    s = (G.FAN_LOWER_FROM_ROOF - G.FAN_TAB * math.cos(a)) / math.sin(a)
    return s, a


def chapa_ventilador():
    sh = Sheet("LI150-V3-05-01", "05-aire", "Chapa soporte del ventilador", "Chapa 0,5", "1 u", 2, "A3")
    Wt, L, tab = G.FAN_SUPPORT_WIDTH, G.FAN_SUPPORT_LENGTH, G.FAN_TAB
    s_cut, a = fan_tab_cut()
    v = View(sh, 30, 45)  # u a lo ancho (lateral del husillo a la izquierda), v desde el borde bajo
    pts = [(0, 0), (Wt, 0), (Wt, s_cut), (Wt - tab, L), (tab, L), (0, s_cut)]
    v.poly(pts, lw="contorno")
    for u in (tab, Wt - tab):
        v.line((u, 0), (u, L), "fina", "-.", layer="EJES")
    fc = (Wt / 2, L / 2 - G.FAN_SHIFT_DOWN)
    v.hole(fc, G.FAN_DIAMETER)
    holes = [f * L for f in PL.FAN_SCREW_FRACTIONS]
    for i, s in enumerate(holes, start=1):
        for u, side in ((tab / 2, "r"), (Wt - tab / 2, "l")):
            v.hole((u, s), SHEET_HOLE, "V%d" % i, side=side)
    v.dim((0, 0), (Wt, 0), "h", -10)
    v.dim((0, 0), (tab, 0), "h", -4)
    v.dim((Wt - tab, L), (Wt, L), "h", 5)
    v.dim((Wt, 0), (Wt, L), "v", 22)
    v.dim((Wt, 0), (Wt, s_cut), "v", 12)
    v.dim((Wt / 2, 0), (Wt / 2, fc[1]), "v", 0.01)
    v.dim((0, 0), (0, holes[0]), "v", -8)
    v.dim((0, 0), (0, holes[1]), "v", -15)
    v.dim((0, 0), (0, holes[2]), "v", -22)
    v.text((fc[0], fc[1]), "Ø%s" % fmt(G.FAN_DIAMETER), 7, dx=4, dy=-8, ha="left")
    v.text((Wt / 2, 0), "borde bajo (hacia el fondo)", 6, dy=-16, ha="center", va="top")
    v.text((Wt / 2, L), "borde alto (contra el techo, hacia la puerta)", 6, dy=3, ha="center", va="bottom")
    sh.text((v.P(0, 0)[0], v.P(0, L)[1] + 12), "Desarrollo, visto desde arriba", 8, bold=True)
    # Perfil montado: u desde la puerta (hacia el fondo, a la derecha), v hacia arriba con el techo en 0
    low = (G.FAN_LOWER_FROM_DOOR, -G.FAN_LOWER_FROM_ROOF)
    high = (G.FAN_UPPER_FROM_DOOR, 0.0)
    pv2 = View(sh, 45, 262)
    pv2.line(low, high, lw="contorno")
    pv2.line((0, 0), (G.FAN_LOWER_FROM_DOOR + 30, 0), ls="--", layer="REFERENCIA")
    pv2.text((G.FAN_LOWER_FROM_DOOR + 30, 0), "techo", 6, dx=1, ha="left", va="center")
    pv2.line((0, 0), (0, -G.FAN_LOWER_FROM_ROOF - 15), ls="--", layer="REFERENCIA")
    pv2.text((0, -G.FAN_LOWER_FROM_ROOF - 15), "puerta", 6, ha="center", va="top")
    pv2.dim((0, 0), (G.FAN_UPPER_FROM_DOOR, 0), "h", 5)
    pv2.dim((0, 0), (G.FAN_LOWER_FROM_DOOR, 0), "h", 11)
    pv2.dim(low, (G.FAN_LOWER_FROM_DOOR, 0), "v", 8)
    pv2.angle(low, 12, 180.0 - G.FAN_SUPPORT_ANGLE, 180.0, "%s°" % fmt(G.FAN_SUPPORT_ANGLE))
    sh.text((45, 280), "Montada, vista desde el lateral opuesto", 8, bold=True)
    notes(sh, 305, 160, width=62, lines=[
        "Pestañas de %s plegadas 90° hacia arriba (lado del techo) sobre las líneas de trazo y punto;" % fmt(tab),
        "se cortan en diagonal contra el techo desde %s del borde bajo." % fmt(s_cut),
        "V1 a V3: Ø%s; autoperforante 4,2 × 13 al lateral (LI150-V3-01-01 y 01-02, marcas V)." % fmt(SHEET_HOLE),
        "Abertura del ventilador corrida %s del centro hacia el borde bajo; sus agujeros, con el ventilador." % fmt(
            G.FAN_SHIFT_DOWN),
        "Desarrollo nominal: %s = ancho de la cámara (%s) y dos pestañas." % (fmt(Wt), fmt(G.CHAMBER_WIDTH)),
    ])
    return sh


# 05-02 Deflector --------------------------------------------------------------------
def deflector():
    sh = Sheet("LI150-V3-05-02", "05-aire", "Deflector", "Aluminio 0,5", "1 u", 2, "A3")
    tab = G.DEFLECTOR_TAB
    Wt = G.CHAMBER_WIDTH + 2 * tab
    seg = G.DEFLECTOR_SEGMENTS
    L = sum(seg)
    folds = [seg[0], seg[0] + seg[1]]
    bends = G.DEFLECTOR_BENDS
    v = View(sh, 40, 70)  # u a lo ancho, v desde el borde del paño de 115 (hacia la puerta)
    outline = [(0, 0), (Wt, 0)]
    for y, b in zip(folds, bends):
        w = tab * math.tan(math.radians(b / 2))
        outline += [(Wt, y - w), (Wt - tab, y), (Wt, y + w)]
    outline += [(Wt, L), (0, L)]
    for y, b in reversed(list(zip(folds, bends))):
        w = tab * math.tan(math.radians(b / 2))
        outline += [(0, y + w), (tab, y), (0, y - w)]
    v.poly(outline, lw="contorno")
    for u in (tab, Wt - tab):
        v.line((u, 0), (u, L), "fina", "-.", layer="EJES")
    for y in folds:
        v.line((tab, y), (Wt - tab, y), "fina", "-.", layer="EJES")
    mids = [seg[0] / 2, seg[0] + seg[1] / 2, folds[1] + seg[2] / 2]
    for i, y in enumerate(mids, start=1):
        for u, side in ((tab / 2, "r"), (Wt - tab / 2, "l")):
            v.hole((u, y), SHEET_HOLE, "D%d" % i, side=side)
    v.dim((0, 0), (Wt, 0), "h", -10)
    v.dim((0, 0), (tab, 0), "h", -4)
    v.dim((Wt, 0), (Wt, folds[0]), "v", 10)
    v.dim((Wt, folds[0]), (Wt, folds[1]), "v", 10)
    v.dim((Wt, folds[1]), (Wt, L), "v", 10)
    v.dim((Wt, 0), (Wt, L), "v", 18)
    for i, y in enumerate(mids):
        v.dim((0, 0), (0, y), "v", -6 - 7 * i)
    for y, b in zip(folds, bends):
        v.text((Wt / 2, y), "pliegue %s°" % fmt(b), 6, dy=1.2, ha="center", va="bottom")
    v.text((Wt / 2, 0), "borde del paño de %s (hacia la puerta, abajo)" % fmt(seg[0]), 6, dy=-15, ha="center",
           va="top")
    sh.text((v.P(0, 0)[0], v.P(0, L)[1] + 8), "Desarrollo, visto desde arriba (lado de las pestañas)", 8, bold=True)
    # Perfil montado, visto desde el lateral opuesto: fondo a la derecha (u = Y), v = Z
    segments, lowest, backmost = V.deflector_profile()
    pv = View(sh, 400, 115 - G.DEFLECTOR_LOWEST_Z / 2, mx=-1)
    pv.line((0, 270), (0, 450), ls="--", layer="REFERENCIA")
    pv.text((0, 450), "fondo", 6, ha="center", va="bottom")
    chain = [segments[0][1], segments[0][0], segments[2][0], segments[2][1]]
    pv.poly(chain, closed=False, lw="contorno")
    pv.dim((0, backmost[1]), backmost, "h", 0.01)
    for (a_, b_, n), length in zip(segments, seg):
        m = ((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2)
        pv.text(m, fmt(length), 6, dx=-n[0] * 5 * pv.mx, dy=-n[1] * 5, ha="center", va="center")
    pv.text(segments[0][0], "%s°" % fmt(bends[0]), 6, dx=2, dy=-4, ha="left", va="top")
    pv.text(segments[2][0], "%s°" % fmt(bends[1]), 6, dx=2, ha="left", va="center")
    pv.line((lowest[0] - 10, lowest[1]), (lowest[0] + 10, lowest[1]), "fina", "--", layer="REFERENCIA")
    pv.text(lowest, "punto más bajo:\n%s del piso" % fmt(G.DEFLECTOR_LOWEST_Z), 6, dy=-3, ha="center", va="top")
    sh.text((300, 200), "Montado, visto desde el lateral opuesto", 8, bold=True)
    notes(sh, 305, 86, width=62, lines=[
        "Paño de %s inclinado %s° hacia la puerta; pliegues de %s° y %s° en el mismo sentido: el paño de %s"
        % (fmt(seg[0]), fmt(G.DEFLECTOR_INCLINATION), fmt(bends[0]), fmt(bends[1]), fmt(seg[2])),
        "queda vertical, a %s del fondo; punto más bajo a %s del piso." % (fmt(G.DEFLECTOR_UPRIGHT_GAP),
                                                                       fmt(G.DEFLECTOR_LOWEST_Z)),
        "Pestañas de %s plegadas 90° hacia arriba, del lado de adentro de los pliegues;" % fmt(tab),
        "cortes en V en cada pliegue (abertura igual al ángulo del pliegue).",
        "D1 a D3: Ø%s; autoperforante 4,2 × 13 al lateral (LI150-V3-01-01 y 01-02, marcas D)." % fmt(SHEET_HOLE),
        "DXF de corte: Deflector_Aire.dxf. Desarrollo nominal, sin compensar el radio de plegado.",
    ])
    return sh


# 06-01 Soporte de la nacedora ------------------------------------------------------
def soporte_nacedora():
    sh = Sheet("LI150-V3-06-01", "06-calor-humedad", "Soporte de la nacedora", "Perfil L 20 × 20 × 3,2", "2 u", 2,
               "A4")
    L = FC.NURSERY_Y[1] - FC.NURSERY_Y[0]
    leg, t = FC.NURSERY_LEG, FC.NURSERY_T
    screws = PL.nursery_screws()
    zt = FC.NURSERY_TOP_Z
    v = View(sh, 25, 90)  # ala vertical vista de frente: u a lo largo, v desde el borde de abajo del ala
    v.rect(0, 0, L, leg, lw="contorno")
    v.line((0, leg - t), (L, leg - t), ls="--", layer="OCULTAS")
    for s in screws:
        v.hole((s[0] - FC.NURSERY_Y[0], s[1] - (zt - leg)), SHEET_HOLE)
    hs = [s[0] - FC.NURSERY_Y[0] for s in screws]
    hz = screws[0][1] - (zt - leg)
    v.dim((0, leg), (hs[0], leg), "h", 6)
    v.dim((0, leg), (hs[1], leg), "h", 12)
    v.dim((0, leg), (hs[2], leg), "h", 18)
    v.dim((0, 0), (L, 0), "h", -8)
    v.dim((L, 0), (L, hz), "v", 6)
    v.dim((L, 0), (L, leg), "v", 13)
    v.text((hs[0], hz), "3 × Ø%s" % fmt(SHEET_HOLE), 6, dy=-6, ha="center", va="top")
    c = View(sh, 25, 30)
    c.poly([(0, 0), (t, 0), (t, leg - t), (leg, leg - t), (leg, leg), (0, leg)], lw="contorno")
    c.fill_rect(0, 0, t, leg)
    c.fill_rect(t, leg - t, leg, leg)
    c.dim((0, leg), (leg, leg), "h", 5)
    c.dim((0, 0), (0, leg), "v", -5)
    sh.text((60, 45), "Corte: ala vertical contra el lateral, ala horizontal hacia adentro,", 6)
    sh.text((60, 40.5), "cara de arriba a %s del piso." % fmt(zt), 6)
    notes(sh, 160, 70, [
        "Uno por lateral, de %s a %s del fondo." % (fmt(FC.NURSERY_Y[0]), fmt(FC.NURSERY_Y[1])),
        "Agujeros Ø%s en el ala vertical: autoperforante 4,2 × 13" % fmt(SHEET_HOLE),
        "al lateral (LI150-V3-01-01 y 01-02, marcas N).",
        "Sostiene los perfiles L de la budinera (LI150-V3-06-02).",
    ], size=6)
    return sh


# 06-02 Perfil L de la budinera -------------------------------------------------------
def perfil_budinera():
    sh = Sheet("LI150-V3-06-02", "06-calor-humedad", "Perfil L de la budinera", "Perfil L 20 × 20 × %s"
               % fmt(L_BUDINERA_T), "2 u", 2, "A4")
    L, leg, t = FC.L_LENGTH, FC.L_LEG, L_BUDINERA_T
    v = View(sh, 25, 100)
    v.rect(0, 0, L, leg, lw="contorno")
    v.line((0, t), (L, t), ls="--", layer="OCULTAS")
    v.dim((0, 0), (L, 0), "h", -8)
    v.dim((L, 0), (L, leg), "v", 6)
    v.line((L / 2, -5), (L / 2, leg + 5), "eje", "-.", layer="EJES")
    sh.text((25, 100 + leg / 2 + 12), "Ala vertical vista de frente", 7, bold=True)
    c = View(sh, 25, 40)
    c.poly([(0, 0), (leg, 0), (leg, t), (t, t), (t, leg), (0, leg)], lw="contorno")
    c.fill_rect(0, 0, leg, t)
    c.fill_rect(0, 0, t, leg)
    c.dim((0, 0), (leg, 0), "h", -5)
    c.dim((0, 0), (0, leg), "v", -5)
    notes(sh, 60, 60, [
        "Largo %s: %s de juego contra cada lateral (cámara de %s), para sacar la budinera con los perfiles." % (
            fmt(L), fmt(FC.L_END_GAP), fmt(G.CHAMBER_WIDTH)),
        "Ala horizontal hacia afuera, apoyada en los soportes de la nacedora (LI150-V3-06-01).",
        "Ala vertical contra la pared larga de la budinera, bajo el labio: remaches pop de aluminio Ø3,2,",
        "con los agujeros marcados con la budinera.",
    ], size=6)
    return sh


# 06-03 Contraplaca ----------------------------------------------------------------
def contraplaca():
    sh = Sheet("LI150-V3-06-03", "06-calor-humedad", "Contraplaca", "Chapa acero %s" % fmt(FC.BACK_T), "1 u", 2,
               "A4")
    W, bend_y = FC.backplate_flat_width()
    L = FC.BACK_L
    ang = FC.backplate_bend_angle()
    v = View(sh, 25, 50)  # u a lo largo, v a lo ancho
    v.rect(0, 0, L, W, lw="contorno")
    for y in (W / 2 - bend_y, W / 2 + bend_y):
        v.line((0, y), (L, y), "fina", "-.", layer="EJES")
    v.rect((L - FC.HEATER_L) / 2, (W - FC.HEATER_W) / 2, (L + FC.HEATER_L) / 2, (W + FC.HEATER_W) / 2, ls="--",
           layer="REFERENCIA")
    v.text((L / 2, W / 2), "resistencia %s × %s" % (fmt(FC.HEATER_L), fmt(FC.HEATER_W)), 6, ha="center",
           va="center")
    v.dim((0, 0), (L, 0), "h", -8)
    v.dim((L, 0), (L, W), "v", 18)
    v.dim((L, 0), (L, W / 2 - bend_y), "v", 8)
    v.dim((L, W / 2 - bend_y), (L, W / 2 + bend_y), "v", 8)
    sh.text((25, 50 + W / 2 + 8), "Desarrollo", 7.5, bold=True)
    # Corte montado
    half = FC.PAN_BASE_W / 2
    rise = FC.backplate_rise()
    c = View(sh, 228, 105)
    pts_r = [(half, 0), (half + FC.BACK_T, 0), (half + FC.BACK_T, FC.BACK_T + 0),
             (half + FC.BACK_T + FC.PAN_SLOPE_W * rise, FC.BACK_T + FC.HEATER_T + rise),
             (half + FC.PAN_SLOPE_W * rise, FC.BACK_T + FC.HEATER_T + rise), (half, FC.BACK_T)]
    for s in (1, -1):
        c.poly([(s * x, y) for x, y in pts_r], lw="contorno")
    c.rect(-half - FC.BACK_T, 0, half + FC.BACK_T, FC.BACK_T, lw="contorno")
    c.rect(-FC.HEATER_W / 2, FC.BACK_T, FC.HEATER_W / 2, FC.BACK_T + FC.HEATER_T, ls="--", layer="REFERENCIA")
    c.dim((-half - FC.BACK_T, 0), (half + FC.BACK_T, 0), "h", -6)
    c.angle((half + FC.BACK_T, FC.BACK_T), 8, 0.0, ang, "%s°" % fmt(ang))
    sh.text((172, 140), "Corte montado bajo la budinera", 7.5, bold=True)
    notes(sh, 172, 80, width=52, size=5.8, lines=[
        "Dos pliegues de %s° hacia arriba: las pestañas siguen la pared" % fmt(ang),
        "de la budinera y se remachan a sus costados.",
        "Radio interior %s, K %s: ajustar a la plegadora." % (fmt(FC.BACK_BEND_R), fmt(FC.BACK_K)),
        "Remaches con la budinera. DXF: fuente_calor/contraplaca_desarrollo.dxf.",
    ])
    return sh


# 06-04 Chapa de impacto del agua ----------------------------------------------------
def chapa_impacto():
    sh = Sheet("LI150-V3-06-04", "06-calor-humedad", "Chapa de impacto del agua", "Aluminio %s" % fmt(FC.SPLASH_T),
               "1 u", 2, "A3")
    back, wing = FC.SPLASH_BACK, FC.SPLASH_WING
    outline = [back[0], back[1], wing[1], wing[2], wing[3], (-wing[3][0], wing[3][1]), (-wing[2][0], wing[2][1]),
               (-wing[1][0], wing[1][1])]
    xmin = min(p[0] for p in outline)
    v = View(sh, 40 - xmin / 2, 60)
    v.poly(outline, lw="contorno")
    for s in (1, -1):
        v.line((s * back[1][0], back[1][1]), (s * back[2][0], back[2][1]), "fina", "-.", layer="EJES")
    v.line((0, 30), (0, 285), "eje", "-.", layer="EJES")
    v.dim((-wing[1][0], 0), (wing[1][0], 0), "h", -10)
    v.dim((-back[1][0], back[1][1]), (back[1][0], back[1][1]), "h", 0.01)
    v.dim((-back[2][0], back[2][1]), (back[2][0], back[2][1]), "h", 6)
    v.dim((-wing[3][0], wing[3][1]), (wing[3][0], wing[3][1]), "h", 13)
    v.dim((wing[1][0], 0), (wing[2][0], wing[2][1]), "v", 10)
    v.dim((wing[2][0], 0), (wing[2][0], back[2][1]), "v", 22)
    v.dim((-wing[1][0], 0), (-wing[1][0], back[1][1]), "v", -8)
    for s in (1, -1):
        m = ((back[1][0] + back[2][0]) / 2 * s, (back[1][1] + back[2][1]) / 2)
        ang = math.degrees(math.atan2(back[2][1] - back[1][1], s * (back[2][0] - back[1][0])))
        v.text(m, "pliegue 90° hacia abajo", 6, dx=-s * 3, ha="center", va="bottom", rot=ang if s > 0 else ang - 180)
    sh.text((40, 60 + 275 / 2 + 10), "Desarrollo", 8, bold=True)
    notes(sh, 300, 150, width=60, lines=[
        "Respaldo trapezoidal de %s abajo y %s arriba, entre los dos pliegues." % (
            fmt(2 * back[1][0]), fmt(2 * back[2][0])),
        "Alas plegadas 90° hacia abajo; esquinas de las alas R%s; radio de plegado %s." % (fmt(SPLASH_R),
                                                                                       fmt(SPLASH_BEND_R)),
        "Va en la punta de la budinera del lado del husillo, con el borde de abajo del respaldo a %s del piso;"
        % fmt(FC.SPLASH_EDGE_Z),
        "el aspersor apunta al respaldo (LI150-V3-06-00).",
    ])
    return sh


SHEETS = [cuna, cuna_brazos, varilla, carro, piezas_rotacion, chapa_ventilador, deflector, soporte_nacedora, perfil_budinera,
          contraplaca, chapa_impacto]


def main():
    G.check_datums()
    return save_all(SHEETS)


if __name__ == "__main__":
    main()
