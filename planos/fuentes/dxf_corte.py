"""DXF de corte de las piezas de la LibreIncu 150 v3: geometría a 1:1 y cotas en su propia capa.

Escribe en Rediseno/planos/corte/ un DXF R12 por plano de pieza, con el nombre del plano y el sufijo
_corte. Solo lleva la pieza: sin rótulo, sin notas y sin rellenos (FreeCAD no importa los SOLID).

Capas:
  CORTE          contorno exterior y aberturas que se cortan
  PLEGADO        líneas de plegado (chapas)
  PASANTE_Dd     agujero pasante de diámetro d (el punto decimal se escribe con guion bajo: D4_5)
  AGUJERO_Dd_Pp  agujero ciego de diámetro d y profundidad p en la cara dibujada
  INFERIOR_...   lo mismo en la cara opuesta a la dibujada
  CANTO_Dd_Pp    agujero en un canto: línea desde el canto hacia adentro, del largo de la profundidad
  MARCA          centro de una pieza que se ubica y se marca con ella (finales de carrera, reed, bisagras)
  COTAS          cotas (líneas y textos)
  TEXTO          nombre de la pieza, marcas de los agujeros

Las coordenadas y las marcas son las de los planos (planos_v3.py, planos_perfiles.py, planos_camara.py).
Uso: python3 -I planos/fuentes/dxf_corte.py
"""

from __future__ import annotations

import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import chapa_ranurada as CR  # noqa: E402
import planos_camara as C  # noqa: E402
import planos_perfiles as PF  # noqa: E402
import planos_v3 as V  # noqa: E402
from planos_v3 import FC, G, PL, PLANOS, fmt, spread  # noqa: E402

OUT = os.path.join(PLANOS, "corte")
T, CW, CD, CH = V.T, V.CW, V.CD, V.CH
LAYER_COLORS = {"CORTE": 7, "PLEGADO": 5, "TORSION": 5, "MARCA": 6, "COTAS": 3, "TEXTO": 8}


def layer_num(x):
    return fmt(x).replace(",", "_")


class Piece:
    """Una pieza: entidades en coordenadas de la pieza (mm) y lo que se acota."""

    def __init__(self, label, ref_x="izq", ref_y="abajo"):
        self.label, self.ref_x, self.ref_y = label, ref_x, ref_y
        self.ents = []  # ('line', p, q, capa) | ('circle', c, r, capa) | ('arc', c, r, a0, a1, capa) | ('text', ...)
        self.xs, self.ys = set(), set()  # coordenadas que se acotan por coordenadas
        self.folds_x, self.folds_y = set(), set()
        self.dim_box = None  # contorno teórico para acotar (esquinas vivas), si difiere del dibujado
        self.num = fmt  # formato de los números de las cotas

    def line(self, p, q, layer="CORTE"):
        self.ents.append(("line", tuple(p), tuple(q), layer))

    def poly(self, pts, layer="CORTE", closed=True):
        pts = list(pts)
        for p, q in zip(pts, pts[1:] + (pts[:1] if closed else [])):
            self.line(p, q, layer)

    def rect(self, x0, y0, x1, y1, layer="CORTE"):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], layer)

    def circle(self, c, r, layer):
        self.ents.append(("circle", tuple(c), r, layer))

    def arc(self, c, r, a0, a1, layer="CORTE"):
        self.ents.append(("arc", tuple(c), r, a0, a1, layer))

    def text(self, p, s, h, layer="TEXTO", align="left"):
        self.ents.append(("text", tuple(p), s, h, layer, align))

    def hole(self, c, d, depth=None, face="cara", tag=None, dims=True):
        """Agujero de la cara: pasante si depth es None."""
        if depth is None:
            layer = "PASANTE_D%s" % layer_num(d)
        else:
            layer = "%s_D%s_P%s" % ("AGUJERO" if face == "cara" else "INFERIOR", layer_num(d), layer_num(depth))
        self.circle(c, d / 2, layer)
        if tag:
            self.text((c[0] + d / 2 + 1.5, c[1] + 1.5), tag, 3.0)
        if dims:
            self.xs.add(round(c[0], 3))
            self.ys.add(round(c[1], 3))

    def edge_hole(self, p, inward, d, depth, tag=None):
        """Agujero en un canto: línea desde el punto p del canto, `inward` = dirección hacia adentro."""
        layer = "CANTO_D%s_P%s" % (layer_num(d), layer_num(depth))
        q = (p[0] + inward[0] * depth, p[1] + inward[1] * depth)
        self.line(p, q, layer)
        n = (-inward[1], inward[0])
        for s in (1, -1):  # el ancho del agujero, en la misma capa
            self.line((p[0] + n[0] * s * d / 2, p[1] + n[1] * s * d / 2),
                      (q[0] + n[0] * s * d / 2, q[1] + n[1] * s * d / 2), layer)
        if tag:
            self.text((q[0] + 1.5, q[1] + 1.5), tag, 3.0)
        if inward[0] == 0:
            self.xs.add(round(p[0], 3))
        else:
            self.ys.add(round(p[1], 3))

    def mark(self, c, tag=None, k=5.0):
        self.line((c[0] - k, c[1]), (c[0] + k, c[1]), "MARCA")
        self.line((c[0], c[1] - k), (c[0], c[1] + k), "MARCA")
        if tag:
            self.text((c[0] + k + 1, c[1] + 1), tag, 3.0)
        self.xs.add(round(c[0], 3))
        self.ys.add(round(c[1], 3))

    def fold(self, p, q):
        self.line(p, q, "PLEGADO")
        if abs(p[0] - q[0]) < 1e-9:
            self.folds_x.add(round(p[0], 3))
        else:
            self.folds_y.add(round(p[1], 3))

    def bbox(self):
        pts = []
        for e in self.ents:
            if e[0] == "line":
                pts += [e[1], e[2]]
            elif e[0] == "circle":
                pts += [(e[1][0] - e[2], e[1][1] - e[2]), (e[1][0] + e[2], e[1][1] + e[2])]
            elif e[0] == "arc":
                (cx, cy), r, a0, a1 = e[1], e[2], e[3], e[4]
                a1 = a1 if a1 >= a0 else a1 + 360.0
                angs = [a0, a1] + [k * 90.0 for k in range(-4, 9) if a0 < k * 90.0 < a1]
                pts += [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in angs]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        return min(xs), min(ys), max(xs), max(ys)


def add_dims(pc):
    """Cotas de la pieza en la capa COTAS: ancho y alto totales, y coordenadas de los agujeros y pliegues desde
    los cantos de referencia. Las líneas de referencia arrancan en el contorno, afuera de la pieza."""
    x0, y0, x1, y1 = pc.dim_box or pc.bbox()
    W, H = x1 - x0, y1 - y0
    h = max(2.5, min(7.0, max(W, H) / 110))
    tick = h * 0.6
    ents = []

    def line(p, q):
        ents.append(("line", p, q, "COTAS"))

    def text(p, s, rot=0.0, align="center"):
        ents.append(("text", p, s, h, "COTAS", align, rot))

    def linear(a, b, off, vertical):
        """Cota lineal entre a y b (valores del eje) corrida `off` del contorno."""
        if vertical:
            xb = x0 - off if off > 0 else x1 - off
            xe = x0 if off > 0 else x1
            for v in (a, b):
                line((xe, v), (xb - math.copysign(tick, off) * 0.5, v))
            line((xb, a), (xb, b))
            for v, s in ((a, 1), (b, -1)):
                line((xb, v), (xb - tick * 0.35, v + s * tick))
                line((xb, v), (xb + tick * 0.35, v + s * tick))
            text((xb - math.copysign(h * 0.4, off), (a + b) / 2), pc.num(abs(b - a)), rot=90.0)
        else:
            yb = y0 - off
            for u in (a, b):
                line((u, y0), (u, yb - tick * 0.5))
            line((a, yb), (b, yb))
            for u, s in ((a, 1), (b, -1)):
                line((u, yb), (u + s * tick, yb + tick * 0.35))
                line((u, yb), (u + s * tick, yb - tick * 0.35))
            text(((a + b) / 2, yb + h * 0.4), pc.num(abs(b - a)))

    def ordinate_x(values, datum, at_top):
        """Coordenadas en X desde `datum`, escritas arriba o abajo de la pieza."""
        if not values:
            return
        ye = y1 if at_top else y0
        s = 1 if at_top else -1
        knee, end = ye + s * 2 * h, ye + s * 3.5 * h
        vals = sorted(set(values) | {datum})
        pos = spread(vals, h * 1.4)
        for v, t in zip(vals, pos):
            line((v, ye + s * 0.5), (v, knee))
            line((v, knee), (t, end))
            label = "0" if abs(v - datum) < 1e-6 else pc.num(abs(v - datum))
            text((t + h * 0.5, end + s * 0.3 * h), label, rot=90.0, align="left" if at_top else "right")

    def ordinate_y(values, datum, at_right):
        if not values:
            return
        xe = x1 if at_right else x0
        s = 1 if at_right else -1
        knee, end = xe + s * 2 * h, xe + s * 3.5 * h
        vals = sorted(set(values) | {datum})
        pos = spread(vals, h * 1.4)
        for v, t in zip(vals, pos):
            line((xe + s * 0.5, v), (knee, v))
            line((knee, v), (end, t))
            label = "0" if abs(v - datum) < 1e-6 else pc.num(abs(v - datum))
            text((end + s * 0.3 * h, t - h * 0.35), label, align="left" if at_right else "right")

    dx = x0 if pc.ref_x == "izq" else x1
    dy = y0 if pc.ref_y == "abajo" else y1
    row_bottom = pc.ref_y != "arriba"
    ordinate_x(sorted(pc.xs | pc.folds_x), dx, at_top=not row_bottom)
    ordinate_y(sorted(pc.ys | pc.folds_y), dy, at_right=pc.ref_x == "der")
    # Totales: el ancho abajo (debajo de las coordenadas si van abajo) y el alto del lado libre
    linear(x0, x1, 9 * h if row_bottom else 3 * h, vertical=False)
    linear(y0, y1, 3 * h if pc.ref_x == "der" else -3 * h, vertical=True)
    pc.ents += ents
    # Rótulo de la pieza, debajo de las cotas
    pc.text((x0, y0 - (13 * h if row_bottom else 7 * h)), pc.label, h * 1.1, "TEXTO")
    return h


# DXF R12 -----------------------------------------------------------------------
def write_dxf(path, pieces, gap=60.0):
    """Las piezas en fila, separadas `gap`, cada una con su origen en la esquina de abajo a la izquierda del
    contorno (salvo la primera, que queda en el origen de la pieza)."""
    out_ents = []
    xoff = 0.0
    for i, pc in enumerate(pieces):
        fx0, _, fx1, _ = pc.bbox()  # con las cotas
        shift = (0.0 if i == 0 else xoff - fx0, 0.0)
        for e in pc.ents:
            out_ents.append((e, shift))
        xoff = fx1 + shift[0] + gap
    layers = sorted({e[-1] if e[0] != "text" else e[4] for e, _ in out_ents})
    n = lambda v: "%.4f" % v  # noqa: E731
    rows = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009", "9", "$INSUNITS", "70", "4",
            "9", "$MEASUREMENT", "70", "1", "0", "ENDSEC",
            "0", "SECTION", "2", "TABLES",
            "0", "TABLE", "2", "LTYPE", "70", "1",
            "0", "LTYPE", "2", "CONTINUOUS", "70", "0", "3", "Solid line", "72", "65", "73", "0", "40", "0.0",
            "0", "ENDTAB", "0", "TABLE", "2", "LAYER", "70", str(len(layers))]
    for name in layers:
        color = LAYER_COLORS.get(name, 1 if name.startswith("PASANTE") else 4 if name.startswith("AGUJERO")
                                 else 2 if name.startswith("CANTO") else 30)
        rows += ["0", "LAYER", "2", name, "70", "0", "62", str(color), "6", "CONTINUOUS"]
    rows += ["0", "ENDTAB", "0", "TABLE", "2", "STYLE", "70", "1",
             "0", "STYLE", "2", "STANDARD", "70", "0", "40", "0.0", "41", "1.0", "50", "0.0", "71", "0",
             "42", "2.5", "3", "txt", "4", "", "0", "ENDTAB", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
    for e, (sx, sy) in out_ents:
        if e[0] == "line":
            _, p, q, layer = e
            rows += ["0", "LINE", "8", layer, "10", n(p[0] + sx), "20", n(p[1] + sy), "30", "0",
                     "11", n(q[0] + sx), "21", n(q[1] + sy), "31", "0"]
        elif e[0] == "circle":
            _, c, r, layer = e
            rows += ["0", "CIRCLE", "8", layer, "10", n(c[0] + sx), "20", n(c[1] + sy), "30", "0", "40", n(r)]
        elif e[0] == "arc":
            _, c, r, a0, a1, layer = e
            rows += ["0", "ARC", "8", layer, "10", n(c[0] + sx), "20", n(c[1] + sy), "30", "0", "40", n(r),
                     "50", "%.4f" % a0, "51", "%.4f" % a1]
        else:
            p, s, h, layer, align = e[1], e[2], e[3], e[4], e[5]
            rot = e[6] if len(e) > 6 else 0.0
            x, y = p[0] + sx, p[1] + sy
            rows += ["0", "TEXT", "8", layer, "10", n(x), "20", n(y), "30", "0", "40", n(h), "1",
                     s.replace("Ø", "%%c").replace("°", "%%d"), "50", "%.3f" % rot, "7", "STANDARD"]
            code = {"left": 0, "center": 1, "right": 2}[align]
            if code:
                rows += ["72", str(code), "11", n(x), "21", n(y), "31", "0"]
    rows += ["0", "ENDSEC", "0", "EOF"]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="cp1252", errors="replace", newline="\n") as fh:
        fh.write("\n".join(rows) + "\n")


def parse_hole(s):
    m = re.match(r"Ø([\d,]+) × ([\d,]+)", s)
    return (float(m.group(1).replace(",", ".")), float(m.group(2).replace(",", "."))) if m else None


# Piezas del mueble ----------------------------------------------------------------
def lateral(husillo):
    """Cara que mira a la cámara; canto trasero a la derecha en el lateral del husillo, como en el plano."""
    name = "Lateral del husillo" if husillo else "Lateral opuesto"
    pc = Piece("LI150-V3-01-0%d %s · MDF 18 · 1 u · cara que mira a la cámara" % (1 if husillo else 2, name),
               ref_x="der" if husillo else "izq")
    X = (lambda u: CD - u) if husillo else (lambda u: u)
    pc.rect(0, 0, CD, V.LAT_H)
    for mark, u, v, hole, _ in V.lateral_rows(husillo):
        hp = parse_hole(hole)
        if u is None:  # canto trasero
            pc.edge_hole((X(0.0), v), (-1 if husillo else 1, 0), hp[0], hp[1], mark)
        elif v is None:  # canto inferior
            pc.edge_hole((X(u), 0.0), (0, 1), hp[0], hp[1], mark)
        elif hp:
            pc.hole((X(u), v), hp[0], hp[1], tag=mark)
        else:
            pc.mark((X(u), v), mark)
    return pc


def tapa_superior():
    pc = Piece("LI150-V3-01-03 Tapa superior · MDF 18 · 1 u · vista desde arriba, frente abajo", ref_y="arriba")
    D = CD + T
    pc.rect(0, 0, V.OUT_W, D)
    for x in V.LID_HINGE_X:
        pc.mark(((V.OUT_W - T) - x, D), "B")
    return pc


def tapa_inferior():
    pc = Piece("LI150-V3-01-04 Tapa inferior · MDF 18 · 1 u · cara de arriba, frente abajo", ref_y="arriba")
    pc.rect(0, 0, V.OUT_W, CD)
    n = 1
    for u in (T / 2, V.OUT_W - T / 2):
        for y in V.DOWEL_Y:
            pc.hole((u, CD - y), V.DOWEL_D, V.DOWEL_FACE, tag="T%d" % n)
            n += 1
    n = 1
    for u in (V.FOOT_INSET, V.OUT_W - V.FOOT_INSET):
        for y in (V.FOOT_INSET, CD - V.FOOT_INSET):
            pc.hole((u, CD - y), V.PILOT_D, V.PILOT_FACE, face="inferior", tag="A%d" % n)
            n += 1
    for i, x in enumerate(V.BACK_SCREW_X, start=1):
        pc.edge_hole(((V.OUT_W - T) - x, CD), (0, -1), V.PILOT_D, V.PILOT_EDGE, "S%d" % i)
    return pc


def techo():
    pc = Piece("LI150-V3-01-05 Techo (divisor) · MDF 18 · 1 u · cara de arriba, frente abajo", ref_y="arriba")
    pc.rect(0, 0, CW, CD)
    pc.hole((CW - G.SCREW_X, CD - G.SCREW_Y), G.ROOF_HOLE_DIAMETER, tag="M")
    for tag, ((x, y), d) in zip(("PC", "PM"), G.ROOF_PASSES.values()):
        pc.hole((CW - x, CD - y), d, tag=tag)
    for i, x in enumerate(V.DOWEL_FRONT_X, start=1):
        pc.hole((CW - x, T / 2), V.DOWEL_D, V.DOWEL_FACE, tag="T%d" % i)
    n = 1
    for u, inward in ((0.0, (1, 0)), (CW, (-1, 0))):
        for y in V.DOWEL_Y:
            pc.edge_hole((u, CD - y), inward, V.DOWEL_D, V.DOWEL_EDGE, "C%d" % n)
            n += 1
    for i, x in enumerate(V.BACK_SCREW_X, start=1):
        pc.edge_hole((CW - x, CD), (0, -1), V.PILOT_D, V.PILOT_EDGE, "S%d" % i)
    return pc


def frente_cajon():
    pc = Piece("LI150-V3-01-06 Frente del cajón · MDF 18 · 1 u · visto desde adelante")
    H = G.DRAWER_HEIGHT
    pc.rect(0, 0, CW, H)
    pc.edge_hole((0.0, H / 2), (1, 0), V.DOWEL_D, V.DOWEL_EDGE, "C1")
    pc.edge_hole((CW, H / 2), (-1, 0), V.DOWEL_D, V.DOWEL_EDGE, "C2")
    for i, x in enumerate(V.DOWEL_FRONT_X, start=3):
        pc.edge_hole((CW - x, 0.0), (0, 1), V.DOWEL_D, V.DOWEL_EDGE, "C%d" % i)
    return pc


def fondo():
    pc = Piece("LI150-V3-01-07 Fondo · MDF 18 · 1 u · visto desde atrás; S avellanados Ø%s × %s° de este lado"
               % (fmt(V.BACK_CSK_D), fmt(V.BACK_CSK_ANGLE)))
    FH = V.LAT_H + T
    pc.rect(0, 0, V.OUT_W, FH)
    n = 1
    holes = [(u, z + T) for u in (T / 2, V.OUT_W - T / 2) for z in V.BACK_SCREW_Z]
    holes += [(x + T, T / 2) for x in V.BACK_SCREW_X] + [(x + T, V.ROOF_MID + T) for x in V.BACK_SCREW_X]
    for c in holes:
        pc.hole(c, V.BACK_SCREW_HOLE, tag="S%d" % n)
        pc.circle(c, V.BACK_CSK_D / 2, "AVELLANADO_D%s" % layer_num(V.BACK_CSK_D))
        n += 1
    for name, ((x, z), d) in G.BACK_PASSES.items():
        pc.hole((x + T, z + T), d, tag=V.BACK_PASS_TAGS[name])
    return pc


def placa_puerta():
    pc = Piece("LI150-V3-02-01 Placa puerta · MDF 18 · 1 u · cara de afuera; B y G: marcar con la pieza")
    pc.rect(0, 0, V.OUT_W, V.DOOR_H)
    for i, v in enumerate((V.DOOR_HINGE_FROM_END, V.DOOR_H - V.DOOR_HINGE_FROM_END), start=1):
        pc.mark((0.0, v), "B%d" % i)
    pc.hole((V.OUT_W - V.KNOB_FROM_EDGE, V.KNOB_FROM_BOTTOM), V.KNOB_HOLE, tag="PL")
    return pc


# Chapas y perfiles ---------------------------------------------------------------
def perfil_u(label, L, cuts):
    f, w = PF.flat()
    pc = Piece(label)
    pc.poly(PF.blank(L, cuts))
    for y in (f, f + w):
        pc.fold((0.0, y), (L, y))
    for (end, ala), c in cuts.items():  # puntos de las muescas, para acotarlas
        if c[0] == "muesca":
            pc.xs.add(round(c[1] if end == "i" else L - c[1], 3))
    return pc


def perfiles_mueble():
    n_top = G.LID_Z - CH
    a = {("i", 1): ("recto",), ("i", 2): ("recto",), ("d", 1): ("recto",), ("d", 2): ("muesca", n_top)}
    b = {("i", 1): ("recto",), ("i", 2): ("muesca", T), ("d", 1): ("recto",), ("d", 2): ("muesca", T)}
    return [perfil_u("LI150-V3-01-08 A · Perfil U del lateral · chapa galv. 0,5 · 2 u", V.LAT_H, a),
            perfil_u("LI150-V3-01-08 B · Perfil U de la tapa inferior · chapa galv. 0,5 · 1 u", V.OUT_W, b)]


def perfiles_puerta():
    m = {(e, a): ("inglete",) for e in "id" for a in (1, 2)}
    return [perfil_u("LI150-V3-02-02 A · Perfil U de la puerta · chapa galv. 0,5 · 2 u", V.DOOR_H, m),
            perfil_u("LI150-V3-02-02 B · Perfil U de la puerta · chapa galv. 0,5 · 2 u", V.OUT_W, m)]


def cuna():
    leg, D, W = G.CUNA_LEG, G.CUNA_DEPTH, G.CUNA_WIDTH
    back = G.PIVOT_Y - D / 2
    out = []
    stub = (G.PIVOT_Y - back, G.CUNA_HOLE_FROM_BOTTOM, G.STUB_DIAMETER)
    link = (G.LINKAGE_Y - back, G.LINK_HOLE_FROM_BOTTOM, G.LINK_HOLE_DIAMETER)
    for label, holes in (("Brazo del husillo · 1 u por cuna", (link, stub)),
                         ("Brazo opuesto · 1 u por cuna", (stub,))):
        pc = Piece("LI150-V3-03-01 %s · L 10 × 10 × 3,2, ala vertical; extremos a 45°" % label)
        pc.rect(0, 0, D, leg)
        for u, h, d in holes:
            pc.hole((u, h), d)
        out.append(pc)
    pc = Piece("LI150-V3-03-01 Travesaño · 2 u por cuna · L 10 × 10 × 3,2; extremos a 45°")
    pc.rect(0, 0, W, leg)
    out.append(pc)
    return out


def chapa_ranurada():
    """Una tira: el contorno de chapa_ranurada.py, con las ranuras abiertas arriba."""
    pc = Piece("LI150-V3-03-02 Chapa ranurada de bandeja · %s · %d u · %d ranuras de %s × %s"
               % (CR.MATERIAL[0].lower() + CR.MATERIAL[1:], CR.PER_TRAY * CR.TRAYS, CR.SLOTS, fmt(CR.SLOT_W),
                  fmt(CR.SLOT_DEPTH)))
    pc.num = CR.num  # paso de 48,75
    segs = CR.contour()
    CR.check_contour(segs)
    for e in segs:
        if e[0] == "line":
            pc.line(e[1], e[2])
        else:
            _, c, r, a0, a1 = e
            pc.arc(c, r, a0 % 360.0, a1 % 360.0 or 360.0)
    pc.xs.update(round(c, 3) for c in CR.slot_centers())
    pc.ys.add(round(CR.HEIGHT - CR.SLOT_DEPTH, 3))  # fondo de las ranuras
    return pc


def varilla():
    L, Wd = G.LINKAGE_LENGTH, G.LINKAGE_WIDTH
    z0 = (G.AXIS_ZS[0] + G.AXIS_ZS[-1] - L) / 2
    pc = Piece("LI150-V3-03-04 Varilla de vínculo · planchuela 20 × 3,2 · 1 u · agujeros a presión del rulemán R3ZZ")
    pc.rect(0, 0, L, Wd)
    for z in G.AXIS_ZS:
        pc.hole((z - z0, Wd / 2), G.LINK_BEARING[1])
    return pc


def carro():
    pc = Piece("LI150-V3-04-01 Carro · chapa acero 3,2 · 1 u · desarrollo")
    for e in C.read_dxf(C.CARRO_DXF):
        if e[0] == "line":
            pc.line(e[1], e[2])
        elif e[0] == "arc":
            pc.arc(e[1], e[2], e[3], e[4])
        else:
            pc.hole(e[1], 2 * e[2])
    f0, f1 = G.CARRIAGE_TWIST
    nx0, nx1 = G.CARRIAGE_NECK_FX
    for s in (1, -1):
        pc.line((nx0, s * f0), (nx1, s * f0), "TORSION")
        pc.fold((nx0, s * f1), (nx1, s * f1))
    return pc


def piezas_rotacion():
    pw, pt_ = G.CARRIAGE_PLATE
    rise = G.CARRIAGE_PIN_RISE + G.CUNA_HOLE_FROM_BOTTOM
    a = Piece("LI150-V3-04-03 Planchuela del perno del carro · planchuela %s × %s · 1 u" % (fmt(pw), fmt(pt_)))
    a.poly([(0, rise), (0, 0), (pw, 0), (pw, rise)], closed=False)
    a.arc((pw / 2, rise), pw / 2, 0.0, 180.0)
    a.mark((pw / 2, rise), None, k=2.0)
    b = Piece("LI150-V3-04-03 Taco de los reed · madera o plástico, espesor %s · 2 u" % fmt(G.REED_SPACER))
    b.rect(0, 0, G.REED_BODY[0], G.REED_BODY[1])
    return [a, b]


def chapa_ventilador():
    Wt, L, tab = G.FAN_SUPPORT_WIDTH, G.FAN_SUPPORT_LENGTH, G.FAN_TAB
    s_cut, _ = C.fan_tab_cut()
    pc = Piece("LI150-V3-05-01 Chapa soporte del ventilador · chapa 0,5 · 1 u · desarrollo visto desde arriba")
    pc.poly([(0, 0), (Wt, 0), (Wt, s_cut), (Wt - tab, L), (tab, L), (0, s_cut)])
    pc.circle((Wt / 2, L / 2 - G.FAN_SHIFT_DOWN), G.FAN_DIAMETER / 2, "CORTE")
    pc.xs.add(round(Wt / 2, 3))
    pc.ys.add(round(L / 2 - G.FAN_SHIFT_DOWN, 3))
    for i, f in enumerate(PL.FAN_SCREW_FRACTIONS, start=1):
        for u in (tab / 2, Wt - tab / 2):
            pc.hole((u, f * L), C.SHEET_HOLE, tag="V%d" % i)
    for u in (tab, Wt - tab):
        pc.fold((u, 0.0), (u, L))
    pc.ys.add(round(s_cut, 3))
    return pc


def deflector():
    tab = G.DEFLECTOR_TAB
    Wt = G.CHAMBER_WIDTH + 2 * tab
    seg, bends = G.DEFLECTOR_SEGMENTS, G.DEFLECTOR_BENDS
    L = sum(seg)
    folds = [seg[0], seg[0] + seg[1]]
    pc = Piece("LI150-V3-05-02 Deflector · aluminio 0,5 · 1 u · desarrollo, pestañas hacia arriba")
    outline = [(0, 0), (Wt, 0)]
    for y, b in zip(folds, bends):
        w = tab * math.tan(math.radians(b / 2))
        outline += [(Wt, y - w), (Wt - tab, y), (Wt, y + w)]
    outline += [(Wt, L), (0, L)]
    for y, b in reversed(list(zip(folds, bends))):
        w = tab * math.tan(math.radians(b / 2))
        outline += [(0, y + w), (tab, y), (0, y - w)]
    pc.poly(outline)
    for u in (tab, Wt - tab):
        pc.fold((u, 0.0), (u, L))
    for y in folds:
        pc.fold((tab, y), (Wt - tab, y))
    for i, y in enumerate([seg[0] / 2, seg[0] + seg[1] / 2, folds[1] + seg[2] / 2], start=1):
        for u in (tab / 2, Wt - tab / 2):
            pc.hole((u, y), C.SHEET_HOLE, tag="D%d" % i)
    return pc


def soporte_nacedora():
    L = FC.NURSERY_Y[1] - FC.NURSERY_Y[0]
    leg = FC.NURSERY_LEG
    pc = Piece("LI150-V3-06-01 Soporte de la nacedora · L 20 × 20 × 3,2, ala vertical · 2 u")
    pc.rect(0, 0, L, leg)
    for s in PL.nursery_screws():
        pc.hole((s[0] - FC.NURSERY_Y[0], s[1] - (FC.NURSERY_TOP_Z - leg)), C.SHEET_HOLE)
    return pc


def perfil_budinera():
    pc = Piece("LI150-V3-06-02 Perfil L de la budinera · L 20 × 20 × %s, ala vertical · 2 u" % fmt(C.L_BUDINERA_T))
    pc.rect(0, 0, FC.L_LENGTH, FC.L_LEG)
    return pc


def contraplaca():
    W, bend_y = FC.backplate_flat_width()
    pc = Piece("LI150-V3-06-03 Contraplaca · chapa acero %s · 1 u · pliegues de %s° hacia arriba"
               % (fmt(FC.BACK_T), fmt(FC.backplate_bend_angle())))
    pc.rect(0, 0, FC.BACK_L, W)
    for y in (W / 2 - bend_y, W / 2 + bend_y):
        pc.fold((0.0, y), (FC.BACK_L, y))
    return pc


def fillet_poly(pts, radii):
    """Contorno con esquinas redondeadas: radii[i] para el vértice i (0 = esquina viva). Líneas y arcos."""
    n = len(pts)
    segs = []
    tangents = []
    for i in range(n):
        p0, p, p1 = pts[i - 1], pts[i], pts[(i + 1) % n]
        r = radii[i]
        if not r:
            tangents.append((p, p, None))
            continue
        a = (p0[0] - p[0], p0[1] - p[1])
        b = (p1[0] - p[0], p1[1] - p[1])
        la, lb = math.hypot(*a), math.hypot(*b)
        ua, ub = (a[0] / la, a[1] / la), (b[0] / lb, b[1] / lb)
        ang = math.acos(max(-1.0, min(1.0, ua[0] * ub[0] + ua[1] * ub[1])))
        d = r / math.tan(ang / 2)
        ta = (p[0] + ua[0] * d, p[1] + ua[1] * d)
        tb = (p[0] + ub[0] * d, p[1] + ub[1] * d)
        bis = (ua[0] + ub[0], ua[1] + ub[1])
        lbis = math.hypot(*bis)
        c = (p[0] + bis[0] / lbis * r / math.sin(ang / 2), p[1] + bis[1] / lbis * r / math.sin(ang / 2))
        tangents.append((ta, tb, c))
    for i in range(n):
        ta, tb, c = tangents[i]
        nxt = tangents[(i + 1) % n][0]
        if c is not None:
            a0 = math.degrees(math.atan2(ta[1] - c[1], ta[0] - c[0]))
            a1 = math.degrees(math.atan2(tb[1] - c[1], tb[0] - c[0]))
            cross = (ta[0] - c[0]) * (tb[1] - c[1]) - (ta[1] - c[1]) * (tb[0] - c[0])
            segs.append(("arc", c, radii[i], a0, a1) if cross > 0 else ("arc", c, radii[i], a1, a0))
        segs.append(("line", tb, nxt))
    return segs


def chapa_impacto():
    back, wing = FC.SPLASH_BACK, FC.SPLASH_WING
    outline = [back[0], back[1], wing[1], wing[2], wing[3], (-wing[3][0], wing[3][1]), (-wing[2][0], wing[2][1]),
               (-wing[1][0], wing[1][1])]
    xmin = min(p[0] for p in outline)
    pts = [(x - xmin, y) for x, y in outline]
    radii = [0, 0, C.SPLASH_R, C.SPLASH_R, 0, 0, C.SPLASH_R, C.SPLASH_R]
    pc = Piece("LI150-V3-06-04 Chapa de impacto del agua · aluminio %s · 1 u · alas plegadas 90° hacia abajo; "
               "esquinas R%s" % (fmt(FC.SPLASH_T), fmt(C.SPLASH_R)))
    pc.dim_box = (0.0, 0.0, max(p[0] for p in pts), max(p[1] for p in pts))  # cotas a las esquinas vivas
    for s in fillet_poly(pts, radii):
        if s[0] == "line":
            pc.line(s[1], s[2])
        else:
            pc.arc(s[1], s[2], s[3], s[4])
    for sgn in (1, -1):
        p, q = (sgn * back[1][0] - xmin, back[1][1]), (sgn * back[2][0] - xmin, back[2][1])
        pc.line(p, q, "PLEGADO")
        pc.xs |= {round(p[0], 3), round(q[0], 3)}
        pc.ys |= {round(p[1], 3), round(q[1], 3)}
    return pc


# Archivos: plano -> piezas ------------------------------------------------------
FILES = [
    ("01-mueble", "LI150-V3-01-01_lateral-del-husillo", lambda: [lateral(True)]),
    ("01-mueble", "LI150-V3-01-02_lateral-opuesto", lambda: [lateral(False)]),
    ("01-mueble", "LI150-V3-01-03_tapa-superior", lambda: [tapa_superior()]),
    ("01-mueble", "LI150-V3-01-04_tapa-inferior", lambda: [tapa_inferior()]),
    ("01-mueble", "LI150-V3-01-05_techo-divisor", lambda: [techo()]),
    ("01-mueble", "LI150-V3-01-06_frente-del-cajon", lambda: [frente_cajon()]),
    ("01-mueble", "LI150-V3-01-07_fondo", lambda: [fondo()]),
    ("01-mueble", "LI150-V3-01-08_perfiles-de-chapa-de-los-cantos", perfiles_mueble),
    ("02-puerta", "LI150-V3-02-01_placa-puerta", lambda: [placa_puerta()]),
    ("02-puerta", "LI150-V3-02-02_perfil-u-de-la-puerta", perfiles_puerta),
    ("03-bandejas", "LI150-V3-03-01_cuna", cuna),
    ("03-bandejas", "LI150-V3-03-02_chapa-ranurada-de-bandeja", lambda: [chapa_ranurada()]),
    ("03-bandejas", "LI150-V3-03-04_varilla-de-vinculo", lambda: [varilla()]),
    ("04-rotacion", "LI150-V3-04-01_carro", lambda: [carro()]),
    ("04-rotacion", "LI150-V3-04-03_perno-planchuela-y-tacos", piezas_rotacion),
    ("05-aire", "LI150-V3-05-01_chapa-soporte-del-ventilador", lambda: [chapa_ventilador()]),
    ("05-aire", "LI150-V3-05-02_deflector", lambda: [deflector()]),
    ("06-calor-humedad", "LI150-V3-06-01_soporte-de-la-nacedora", lambda: [soporte_nacedora()]),
    ("06-calor-humedad", "LI150-V3-06-02_perfil-l-de-la-budinera", lambda: [perfil_budinera()]),
    ("06-calor-humedad", "LI150-V3-06-03_contraplaca", lambda: [contraplaca()]),
    ("06-calor-humedad", "LI150-V3-06-04_chapa-de-impacto-del-agua", lambda: [chapa_impacto()]),
]


def main():
    G.check_datums()
    for old in os.listdir(OUT) if os.path.isdir(OUT) else []:
        if old.endswith("_corte.dxf"):
            os.remove(os.path.join(OUT, old))
    written = []
    for folder, name, make in FILES:
        pieces = make()
        for pc in pieces:
            add_dims(pc)
        path = os.path.join(OUT, name + "_corte.dxf")
        write_dxf(path, pieces)
        written.append(path)
        print(os.path.relpath(path, PLANOS))
    return written


if __name__ == "__main__":
    main()
