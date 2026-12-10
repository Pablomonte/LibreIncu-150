"""Planos LI150-V3-01-08 y 02-02: perfiles U de chapa de los cantos del mueble y de la puerta.

Perfil U de chapa galvanizada de 0,5 (ALT-INC001-01-05): 18 de luz y alas de 18. Se dibujan a 1:1 el
corte y el desarrollo de cada perfil, cortado en el medio. Cantos [U]: delanteros de los laterales y de
la tapa inferior, y los cuatro de la puerta; el canto delantero del techo no lleva, porque el frente del
cajón apoya encima. Uso: python3 -I planos/fuentes/planos_perfiles.py
"""

from __future__ import annotations

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import planos_v3 as V  # noqa: E402
from planos_v3 import G, PLANOS, Sheet, View, fmt, table  # noqa: E402,F401

T, CH, CD = V.T, V.CH, V.CD
t, IN, FL, R, K = V.U_T, V.U_IN, V.U_FLANGE, V.U_R, V.U_K
WEB = IN + 2 * t  # alma por fuera


def flat():
    """Desarrollo: (ala, alma) planas, con el factor K y el radio interior del plegado a 90°."""
    ba = math.pi / 2 * (R + K * t)  # largo del pliegue en la fibra neutra
    ossb = R + t  # retroceso exterior
    f = FL - ossb + ba / 2
    w = WEB - 2 * ossb + ba
    return f, w


def blank(L, cuts):
    """Contorno del desarrollo (x a lo largo, y a lo ancho: ala 1, alma, ala 2).

    cuts[(punta, ala)] con punta 'i' o 'd' y ala 1 o 2: ('recto',), ('inglete',) o ('muesca', n).
    """
    f, w = flat()
    H, y2, y1 = 2 * f + w, f + w, f

    def left(c2, c1):
        path = {"recto": [(0, H), (0, y2)], "inglete": [(f, H), (0, y2)]}.get(c2[0])
        if c2[0] == "muesca":
            path = [(c2[1], H), (c2[1], y2), (0, y2)]
        p1 = {"recto": [(0, y1), (0, 0)], "inglete": [(0, y1), (f, 0)]}.get(c1[0])
        if c1[0] == "muesca":
            p1 = [(0, y1), (c1[1], y1), (c1[1], 0)]
        return path + p1

    lp = left(cuts[("i", 2)], cuts[("i", 1)])
    rp = [(L - x, y) for x, y in reversed(left(cuts[("d", 2)], cuts[("d", 1)]))]
    return lp + rp


def draw_blank(sh, ox, oy, L, cuts, show=95.0, gap=12.0, label=""):
    """Desarrollo cortado: se ven las dos puntas (`show` de cada una) y una rotura en el medio."""
    f, w = flat()
    H = 2 * f + w
    pts = blank(L, cuts)
    shift = L - 2 * show - gap

    def part(x):
        return x <= L / 2

    def P(x, y):
        return (ox + (x if part(x) else x - shift), oy + y)

    segs = list(zip(pts, pts[1:] + pts[:1]))
    for a, b in segs:
        for lo, hi in ((0.0, show), (L - show, L)):
            xa, xb = sorted((a[0], b[0]))
            if xb < lo or xa > hi:
                continue
            if abs(b[0] - a[0]) < 1e-9:
                sh.line(P(*a), P(*b), "contorno", layer="CORTE")
                continue
            t0 = (max(xa, lo) - a[0]) / (b[0] - a[0])
            t1 = (min(xb, hi) - a[0]) / (b[0] - a[0])
            q0 = (a[0] + t0 * (b[0] - a[0]), a[1] + t0 * (b[1] - a[1]))
            q1 = (a[0] + t1 * (b[0] - a[0]), a[1] + t1 * (b[1] - a[1]))
            sh.line(P(*q0), P(*q1), "contorno", layer="CORTE")
    for y in (f, f + w):  # pliegues
        for lo, hi in ((0.0, show), (L - show, L)):
            sh.line(P(lo, y), P(hi, y), "fina", "-.", layer="EJES")
    for x in (show, L - show):  # roturas
        px = P(x, 0)[0] + (2 if x == show else -2)
        sh.poly([(px, oy - 2), (px, oy + H / 2 - 3), (px - 2, oy + H / 2 - 1), (px + 2, oy + H / 2 + 1),
                 (px, oy + H / 2 + 3), (px, oy + H + 2)], closed=False, lw="fina", layer="CORTE")
    # Cotas
    v = View(sh, ox, oy)
    xr = 2 * show + gap
    v.dim((0, 0), (xr, 0), "h", -7, text=fmt(L))
    v.dim((xr, 0), (xr, f), "v", 6)
    v.dim((xr, f), (xr, f + w), "v", 6)
    v.dim((xr, f + w), (xr, H), "v", 6)
    v.dim((xr, 0), (xr, H), "v", 15)
    sh.text((ox, oy + H + 12), label, 7, bold=True)
    return P


def section(sh, ox, oy, board_label):
    """Corte del perfil U a 1:1 sobre el canto de una placa de 18 (punteada)."""
    pts = [(0, 0), (WEB, 0), (WEB, FL), (WEB - t, FL), (WEB - t, t), (t, t), (t, FL), (0, FL)]
    P = lambda p: (ox + p[0], oy + p[1])  # noqa: E731
    for r in ((0, 0, WEB, t), (0, 0, t, FL), (WEB - t, 0, WEB, FL)):
        sh.fill([P((r[0], r[1])), P((r[2], r[1])), P((r[2], r[3])), P((r[0], r[3]))], (0.2, 0.2, 0.2))
    sh.poly([P(p) for p in pts], lw="contorno")
    sh.poly([P((t, t)), P((t + IN, t)), P((t + IN, FL + 12)), P((t, FL + 12))], closed=False, ls="--",
            layer="REFERENCIA")
    v = View(sh, ox, oy)
    v.dim((t, FL + 6), (t + IN, FL + 6), "h", 4, text=fmt(IN))
    v.dim((WEB, 0), (WEB, FL), "v", 6)
    v.dim((0, 0), (WEB, 0), "h", -5)
    sh.text((ox + WEB / 2, oy + FL + 14), board_label, 6, ha="center", va="bottom")
    sh.text((ox + WEB + 14, oy + 2), "chapa %s" % fmt(t), 6, va="center")
    sh.text((ox + WEB + 14, oy - 2.5), "radio interior %s" % fmt(R), 6, va="center")


def perfiles_mueble():
    sh = Sheet("LI150-V3-01-08", "01-mueble", "Perfiles de chapa de los cantos", "Chapa galv. 0,5", "3 u", 1, "A3")
    f, w = flat()
    n_top = G.LID_Z - CH  # techo y frente del cajón: 130 desde arriba
    section(sh, 40, 238, "canto de la placa (18)")
    sh.text((40, 278), "Corte del perfil", 8, bold=True)
    cuts_a = {("i", 1): ("recto",), ("i", 2): ("recto",), ("d", 1): ("recto",), ("d", 2): ("muesca", n_top)}
    show = 150.0
    H = 2 * f + w
    ya, yb = 160.0, 62.0
    draw_blank(sh, 40, ya, V.LAT_H, cuts_a, show=show, label="A. Lateral: canto delantero (2 u, una por lateral)")
    v = View(sh, 40, ya)
    xr = 2 * show + 12.0
    v.dim((xr - n_top, H), (xr, H), "h", 6)
    sh.text((40, ya - 16), "abajo (tapa inferior)", 6, va="top")
    sh.text((40 + xr, ya - 16), "arriba (tapa superior)", 6, ha="right", va="top")
    sh.text((40, ya - 22), "Ala 2 (cara interior del lateral): se corta en los %s de arriba, donde apoyan el techo y "
            "el frente del cajón." % fmt(n_top), 6, va="top")
    cuts_b = {("i", 1): ("recto",), ("i", 2): ("muesca", T), ("d", 1): ("recto",), ("d", 2): ("muesca", T)}
    draw_blank(sh, 40, yb, V.OUT_W, cuts_b, show=show, label="B. Tapa inferior: canto delantero (1 u)")
    v = View(sh, 40, yb)
    v.dim((0, H), (T, H), "h", 6)
    v.dim((xr - T, H), (xr, H), "h", 6)
    sh.text((40, yb - 16), "Ala 2 (cara de arriba): se corta %s en cada punta, donde apoyan los laterales." % fmt(T),
            6, va="top")
    rows = [("A", "Canto delantero de cada lateral", fmt(V.LAT_H), 2, "ala interior cortada %s arriba" % fmt(n_top)),
            ("B", "Canto delantero de la tapa inferior", fmt(V.OUT_W), 1, "ala de arriba cortada %s en cada punta"
             % fmt(T))]
    y = table(sh, 245, 270, [(10, "c"), (58, "l"), (14, "c"), (10, "c"), (70, "l")], rows,
              ("Perfil", "Canto", "Largo", "Cant.", "Cortes"), rh=4.6, size=6.0)
    for i, s in enumerate((
        "Desarrollo %s × largo; pliegues a 90° hacia el mismo lado (línea de trazo y punto)." % fmt(2 * f + w),
        "Desarrollo con radio interior %s y factor K %s: ajustar a la plegadora." % (fmt(R), fmt(K)),
        "El perfil se calza en el canto antes de montar la puerta; el burlete va sobre el alma.",
        "El perfil del lateral queda a tope con el de la tapa inferior.",
        "Canto delantero del techo sin perfil: el frente del cajón apoya encima.",
    )):
        sh.text((245, y - 7 - 4.6 * i), s, 6)
    return sh


def perfiles_puerta():
    sh = Sheet("LI150-V3-02-02", "02-puerta", "Perfil U de la puerta", "Chapa galv. 0,5", "4 u", 1, "A3")
    f, w = flat()
    section(sh, 40, 238, "canto de la puerta (18)")
    sh.text((40, 278), "Corte del perfil", 8, bold=True)
    miter = {(e, a): ("inglete",) for e in "id" for a in (1, 2)}
    draw_blank(sh, 40, 160, V.DOOR_H, miter, label="A. Cantos largos (2 u)")
    draw_blank(sh, 40, 62, V.OUT_W, miter, label="B. Cantos cortos (2 u)")
    for oy in (160, 62):
        v = View(sh, 40, oy)
        v.dim((0, 0), (f, 0), "h", -14)
    rows = [("A", "Cantos de las bisagras y del cierre", fmt(V.DOOR_H), 2, "alas a 45° en las dos puntas"),
            ("B", "Cantos de arriba y de abajo", fmt(V.OUT_W), 2, "alas a 45° en las dos puntas")]
    y = table(sh, 245, 270, [(10, "c"), (58, "l"), (14, "c"), (10, "c"), (70, "l")], rows,
              ("Perfil", "Canto", "Largo", "Cant.", "Cortes"), rh=4.6, size=6.0)
    for i, s in enumerate((
        "Largo por el alma; las alas se cortan a 45° y se encuentran en las esquinas de la puerta.",
        "Desarrollo %s × largo; pliegues a 90° hacia el mismo lado (línea de trazo y punto)." % fmt(2 * f + w),
        "Desarrollo con radio interior %s y factor K %s: ajustar a la plegadora." % (fmt(R), fmt(K)),
        "Las bisagras y el gancho del cierre se atornillan a través del perfil.",
    )):
        sh.text((245, y - 7 - 4.6 * i), s, 6)
    return sh


SHEETS = [perfiles_mueble, perfiles_puerta]


def main():
    out = []
    for make in SHEETS:
        sh = make()
        base = sh.save()
        out.append((sh.code, sh.title, os.path.relpath(base, PLANOS)))
        print("%s  %s" % (sh.code, os.path.relpath(base, PLANOS)))
    return out


if __name__ == "__main__":
    main()
