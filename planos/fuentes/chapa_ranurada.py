"""Plano LI150-V3-03-02: tira ranurada de bandeja (tira de plástico de la grilla de huevos).

Cada bandeja lleva 14 tiras iguales, 7 en cada sentido. Encastran por las
ranuras: las de un sentido van con las ranuras hacia arriba y las del otro, al
revés. Ranuras de 18 en una tira de 35: en cada cruce queda 1 de juego.

Escribe en Rediseno/planos/03-bandejas/ el PDF del plano y en
Rediseno/tira_ranurada_bandeja.dxf el desarrollo de una tira (1:1, solo el
contorno, capa CORTE), que es el que usan el despiece y el manual. El DXF de
corte acotado, en planos/corte/, lo escribe dxf_corte.py con contour().
Usa la hoja y el rótulo de planos_v3.py. Uso: python3 -I planos/fuentes/chapa_ranurada.py
"""

from __future__ import annotations

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from planos_v3 import GREY, PLANOS, RED, Sheet, View, fmt  # noqa: E402

LENGTH, HEIGHT = 390.0, 35.0
SLOTS = 7
PITCH = LENGTH / (SLOTS + 1)  # 48,75: ranuras centradas, 8 celdas
THICKNESS = 0.3  # [S] espesor del plástico
SLOT_W, SLOT_DEPTH = THICKNESS + 0.2, 18.0  # ranura: espesor más 0,2 de juego
R_MOUTH, R_CORNER = 3.5, 5.0  # boca de la ranura (guía el encastre) y esquinas
R_BOTTOM = SLOT_W / 2  # fondo de la ranura en media caña
PER_TRAY, TRAYS = 14, 3
SHEET_STOCK = (2000.0, 1000.0)  # [S] plancha comercial, para el aprovechamiento
MATERIAL = "Plástico 0,3 [S]"


def num(x):
    """Como fmt, con dos decimales (el paso es 48,75)."""
    return ("%.2f" % x).rstrip("0").rstrip(".").replace(".", ",")


def slot_centers():
    return [PITCH * (i + 1) for i in range(SLOTS)]


def contour():
    """Contorno cerrado en sentido antihorario: ('line', p, q) y ('arc', centro, r, a0, a1) en grados (a0 < a1)."""
    L, H, rc, rm, rb, w = LENGTH, HEIGHT, R_CORNER, R_MOUTH, R_BOTTOM, SLOT_W / 2
    out = [("line", (rc, 0.0), (L - rc, 0.0)), ("arc", (L - rc, rc), rc, -90.0, 0.0),
           ("line", (L, rc), (L, H - rc)), ("arc", (L - rc, H - rc), rc, 0.0, 90.0)]
    x = L - rc
    for c in reversed(slot_centers()):  # borde de arriba, de derecha a izquierda
        out.append(("line", (x, H), (c + w + rm, H)))
        out.append(("arc", (c + w + rm, H - rm), rm, 90.0, 180.0))
        out.append(("line", (c + w, H - rm), (c + w, H - SLOT_DEPTH + rb)))
        out.append(("arc", (c, H - SLOT_DEPTH + rb), rb, 180.0, 360.0))
        out.append(("line", (c - w, H - SLOT_DEPTH + rb), (c - w, H - rm)))
        out.append(("arc", (c - w - rm, H - rm), rm, 0.0, 90.0))
        x = c - w - rm
    out += [("line", (x, H), (rc, H)), ("arc", (rc, H - rc), rc, 90.0, 180.0),
            ("line", (0.0, H - rc), (0.0, rc)), ("arc", (rc, rc), rc, 180.0, 270.0)]
    return out


def check_contour(segs):
    """El contorno tiene que cerrar: cada tramo arranca donde terminó el anterior.

    Los arcos del fondo de las ranuras se recorren en sentido horario (de a1 a a0).
    """
    def ends(s):
        if s[0] == "line":
            return s[1], s[2]
        _, c, r, a0, a1 = s
        p = lambda a: (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))  # noqa: E731
        return p(a0), p(a1)
    near = lambda p, q: math.hypot(p[0] - q[0], p[1] - q[1]) < 1e-9  # noqa: E731
    start = here = ends(segs[0])[0]
    for s in segs:
        a, b = ends(s)
        if not (near(here, a) or near(here, b)):
            raise RuntimeError("El contorno no cierra en %s" % (here,))
        here = b if near(here, a) else a
    if not near(here, start):
        raise RuntimeError("El contorno no vuelve al comienzo")


def draw_contour(view, segs, clip=None, lw="contorno"):
    """Dibuja el contorno en una vista; clip = (centro, radio) del modelo recorta las rectas (detalle)."""
    sh, k = view.sh, view.k
    for s in segs:
        if s[0] == "arc":
            _, c, r, a0, a1 = s
            if clip and math.hypot(c[0] - clip[0][0], c[1] - clip[0][1]) + r > clip[1]:
                continue
            sh.arc(view.P(*c), r * k, a0, a1, lw, layer="CONTORNO")
            continue
        _, p, q = s
        if clip:
            p, q = clip_segment(p, q, *clip)
            if p is None:
                continue
        view.line(p, q, lw=lw, layer="CONTORNO")


def clip_segment(p, q, c, r):
    """Parte del segmento p-q dentro del círculo (c, r), o (None, None)."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    fx, fy = p[0] - c[0], p[1] - c[1]
    a, b, cc = dx * dx + dy * dy, 2 * (fx * dx + fy * dy), fx * fx + fy * fy - r * r
    disc = b * b - 4 * a * cc
    if disc <= 0:
        return None, None
    t0, t1 = (-b - math.sqrt(disc)) / (2 * a), (-b + math.sqrt(disc)) / (2 * a)
    t0, t1 = max(t0, 0.0), min(t1, 1.0)
    if t0 >= t1:
        return None, None
    return (p[0] + t0 * dx, p[1] + t0 * dy), (p[0] + t1 * dx, p[1] + t1 * dy)


def leader(sh, at, to, text, size=6.5):
    """Línea de referencia desde un punto del dibujo (`at`, papel) hasta el texto (`to`, papel)."""
    sh.line(at, to, "cota", layer="COTAS")
    sh.circle(at, 0.35, "contorno", layer="COTAS")
    right = to[0] >= at[0]
    sh.line(to, (to[0] + (6 if right else -6), to[1]), "cota", layer="COTAS")
    sh.text((to[0] + (6.5 if right else -6.5), to[1]), text, size, ha="left" if right else "right", va="center",
            layer="COTAS")


def plano():
    segs = contour()
    check_contour(segs)
    sh = Sheet("LI150-V3-03-02", "03-bandejas", "Tira ranurada de bandeja", MATERIAL, "%d u" % (PER_TRAY * TRAYS), 2,
               size="A4")
    L, H = LENGTH, HEIGHT
    centers = slot_centers()

    # Vista 1:2 --------------------------------------------------------------
    v = View(sh, (sh.W - L / 2) / 2, 150.0)
    draw_contour(v, segs)
    for c in centers:
        v.line((c, H - SLOT_DEPTH - 2.5), (c, H + 2.5), lw="eje", ls="-.", layer="EJES")
    marks = [0.0] + centers + [L]
    for a, b in zip(marks, marks[1:]):
        v.dim((a, H), (b, H), "h", 7, text=num(b - a))
    v.dim((0, 0), (L, 0), "h", -8)
    v.dim((0, 0), (0, H), "v", -7)
    corner = (L - R_CORNER + R_CORNER * math.cos(math.radians(-45)), R_CORNER + R_CORNER * math.sin(math.radians(-45)))
    p = v.P(*corner)
    leader(sh, p, (p[0] + 7, p[1] - 9), "R%s (4×)" % num(R_CORNER))
    detail_c, detail_r = (centers[0], H - 10.0), 11.5
    sh.circle(v.P(*detail_c), detail_r * v.k, "fina", layer="REFERENCIA")
    q = v.P(detail_c[0] - detail_r * 0.71, detail_c[1] + detail_r * 0.71)
    sh.text((q[0] - 1, q[1] + 1), "A", 8, ha="right", va="bottom", bold=True)

    # Detalle A 4:1 ------------------------------------------------------------
    d = View(sh, 0, 0)
    d.k = 4.0
    center_paper = (78.0, 80.0)
    d.ox, d.oy = center_paper[0] - detail_c[0] * d.k, center_paper[1] - detail_c[1] * d.k
    draw_contour(d, segs, clip=(detail_c, detail_r))
    sh.circle(center_paper, detail_r * d.k, "fina", layer="REFERENCIA")
    c = centers[0]
    w = SLOT_W / 2
    d.line((c, H - SLOT_DEPTH - 1.5), (c, H + 1.5), lw="eje", ls="-.", layer="EJES")
    d.dim((c - w, H - 9), (c + w, H - 9), "h", 0.01, text=num(SLOT_W))
    d.dim((c, H - SLOT_DEPTH), (c + w, H), "v", 33)
    a = math.radians(135)
    p = d.P(c + w + R_MOUTH + R_MOUTH * math.cos(a), H - R_MOUTH + R_MOUTH * math.sin(a))
    leader(sh, p, (p[0] + 14, p[1] + 13), "R%s (2×)" % num(R_MOUTH))
    a = math.radians(225)
    p = d.P(c + R_BOTTOM * math.cos(a), H - SLOT_DEPTH + R_BOTTOM + R_BOTTOM * math.sin(a))
    leader(sh, p, (p[0] - 12, p[1] - 10), "R%s" % num(R_BOTTOM))
    sh.text((center_paper[0], center_paper[1] + detail_r * d.k + 3), "Detalle A (4:1)", 8, ha="center", bold=True)

    # Corte de la chapa 1:20 -------------------------------------------------
    SL, SW = SHEET_STOCK
    per_strip = int(SL // L)
    rows = math.ceil(PER_TRAY * TRAYS / per_strip)
    used = rows * HEIGHT
    k = View(sh, 165.0, 50.0)
    k.k = 1 / 20
    k.fill_rect(per_strip * L, 0, SL, used)
    k.fill_rect(0, used, SL, SW, color=(0.93, 0.93, 0.93))
    k.rect(0, 0, SL, SW, lw="contorno", layer="CONTORNO")
    for i in range(1, rows + 1):
        k.line((0, i * HEIGHT), (SL, i * HEIGHT), lw="fina", layer="CONTORNO")
    for j in range(1, per_strip + 1):
        k.line((j * L, 0), (j * L, used), lw="fina", layer="CONTORNO")
    k.dim((0, 0), (SL, 0), "h", -6)
    k.dim((0, 0), (0, SW), "v", -6)
    k.dim((SL, 0), (SL, used), "v", 6, text="%d × %s" % (rows, fmt(HEIGHT)))
    k.dim((0, used), (per_strip * L, used), "h", 4, text="%d × %s" % (per_strip, fmt(L)))
    k.text((SL / 2, (used + SW) / 2), "resto %s × %s" % (fmt(SW - used), fmt(SL)), 6.5, ha="center", va="center")
    top = k.P(0, SW)[1]
    sh.text((165.0, 128.0), "Tiras cortadas de plancha de plástico de %s [S]." % num(THICKNESS), 6.5)
    sh.text((165.0, 123.5), "Ranura = espesor de la plancha + 0,2; con otro espesor, cambiar el ancho.", 6.5)
    sh.text((k.P(SL / 2, 0)[0], top + 9), "Corte de una plancha de %s × %s (1:20)" % (fmt(SW), fmt(SL)), 8,
            ha="center", bold=True)
    sh.text((k.P(SL / 2, 0)[0], top + 4.5), "%d tiras de %s × %s: %d por bandeja y %d de repuesto"
            % (rows * per_strip, fmt(L), fmt(H), PER_TRAY, rows * per_strip - PER_TRAY * TRAYS), 6.5, ha="center")
    return sh, segs


def write_cut_dxf(segs, path):
    """DXF R12 en mm con el contorno de una tira (LINE y ARC, capa CORTE)."""
    n = lambda x: "%.4f" % x  # noqa: E731
    out = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009", "9", "$INSUNITS", "70", "4",
           "9", "$EXTMIN", "10", "0", "20", "0", "9", "$EXTMAX", "10", n(LENGTH), "20", n(HEIGHT),
           "0", "ENDSEC", "0", "SECTION", "2", "TABLES", "0", "TABLE", "2", "LAYER", "70", "1",
           "0", "LAYER", "2", "CORTE", "70", "0", "62", "7", "6", "CONTINUOUS",
           "0", "ENDTAB", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
    for s in segs:
        if s[0] == "line":
            _, p, q = s
            out += ["0", "LINE", "8", "CORTE", "10", n(p[0]), "20", n(p[1]), "30", "0",
                    "11", n(q[0]), "21", n(q[1]), "31", "0"]
        else:
            _, c, r, a0, a1 = s
            out += ["0", "ARC", "8", "CORTE", "10", n(c[0]), "20", n(c[1]), "30", "0", "40", n(r),
                    "50", n(a0 % 360), "51", n(a1 % 360 if a1 % 360 else 360.0)]
    out += ["0", "ENDSEC", "0", "EOF"]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="ascii", newline="\r\n") as fh:
        fh.write("\n".join(out) + "\n")


def main():
    sh, segs = plano()
    base = os.path.join(PLANOS, sh.folder, sh.name)
    sh.save_pdf(base + ".pdf")
    path = os.path.join(RED, "tira_ranurada_bandeja.dxf")
    write_cut_dxf(segs, path)
    print(os.path.relpath(path, RED))
    print(os.path.relpath(base + ".pdf", RED))


if __name__ == "__main__":
    main()
