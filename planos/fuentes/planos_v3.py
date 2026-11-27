"""Planos de fabricación de la LibreIncu 150 v3: mueble, puerta y cajón, y la hoja común a todos los planos.

Toma las cotas de LibreIncu_Rediseno_Despiece.py, fuente_calor.py y
plantillas_perforacion.py (sin FreeCAD) y escribe en Rediseno/planos/ un PDF y
un DXF por plano, con el nombre LI150-V3-CC-PP_nombre. El DXF lleva las vistas
en tamaño real y el rótulo escalado. Uso: python3 -I planos/fuentes/planos_v3.py

Las fijaciones del mueble y de la puerta (tarugos, tornillos del fondo,
bisagras, cierre y patas) se definen acá: no se dibujan en el CAD.
Coordenadas del CAD: X ancho, Y profundidad desde el fondo, Z altura desde el
piso de la cámara; el lateral del husillo está en X = CHAMBER_WIDTH, que visto
desde la puerta es el de la izquierda.
"""

from __future__ import annotations

import datetime
import math
import os
import sys
from unittest import mock

import matplotlib

matplotlib.use("Agg")
matplotlib.rcParams["lines.scale_dashes"] = False
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Arc, Circle, Polygon  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
PLANOS = os.path.dirname(HERE)
RED = os.path.dirname(PLANOS)
sys.path.insert(0, RED)
for _name in ("FreeCAD", "Part"):  # solo se leen constantes de los generadores
    sys.modules.setdefault(_name, mock.MagicMock())
import LibreIncu_Rediseno_Despiece as G  # noqa: E402
import fuente_calor as FC  # noqa: E402
import plantillas_perforacion as PL  # noqa: E402

REV = "R00"
FECHA = datetime.date.today().strftime("%d/%m/%Y")

# Mueble ----------------------------------------------------------------------
T = G.BOARD_T
CW, CD, CH = G.CHAMBER_WIDTH, G.CHAMBER_DEPTH, G.CHAMBER_HEIGHT
OUT_W = CW + 2 * T  # 500
LAT_H = G.LID_Z  # 1104: los laterales van de la tapa inferior a la tapa superior
ROOF_MID = CH + T / 2  # mitad del espesor del techo

# Tarugos Ø8 x 40: 13 en la cara y 28 en el canto [S]
DOWEL_D, DOWEL_FACE, DOWEL_EDGE = 8.0, 13.0, 28.0
DOWEL_L = 40.0
DOWEL_Y = (50.0, 250.0, 450.0)  # [S] laterales con la tapa inferior y con el techo, desde el fondo
DOWEL_FRONT = (CD - T / 2, G.ROOF_TOP_Z + G.DRAWER_HEIGHT / 2)  # laterales con el frente del cajón: (Y, Z)
DOWEL_FRONT_X = (116.0, 348.0)  # [S] frente del cajón con el techo: X
# Tornillos para madera 4 x 40 del fondo, cabeza fresada: agujero Ø4,5 avellanado en el fondo y
# pre-agujero en el canto de la otra placa [S]
BACK_SCREW, BACK_SCREW_HOLE = "4 × 40", 4.5
BACK_SCREW_L = 40.0
BACK_CSK_D, BACK_CSK_ANGLE = 8.5, 90.0  # [S] avellanado para la cabeza fresada de 4
BACK_SCREW_Z = (50.0, 250.0, 450.0, 650.0, 850.0, 1050.0)  # [S] en el canto de cada lateral
BACK_SCREW_X = (82.0, 232.0, 382.0)  # [S] en el canto de la tapa inferior y del techo
# Pre-agujeros de los tornillos para madera de 4 [S]
PILOT_D = 3.0
PILOT_FACE = 12.0  # en una cara: KFL08, KP08 y patas
PILOT_EDGE = 25.0  # en el canto: tornillos del fondo
# Tornillos de los soportes de rodamiento: para madera, cabeza tanque [U]; largo [S]
KFL08_SCREW = "4 × 20"  # brida de 8,5 + 11,5 en el lateral
KP08_SCREW = "4 × 16"  # base de 5 + 11 en el lateral
# Patas de goma Ø40 x 20 bajo la tapa inferior: centro a 40 de los cantos [S]
FOOT_D, FOOT_H, FOOT_INSET = 40.0, 20.0, 40.0
FOOT_SCREW = "4 × 25"  # [S] tornillo para madera por la arandela de la pata
# Prensacables de la caja del tablero, en su cara trasera [S]
GLAND = "PG13,5"
# Pases del fondo: marca de cada uno (G.BACK_PASSES)
BACK_PASS_TAGS = {"desagote de la caja de bomba": "DG", "cable de alimentación": "PA", "entrada de agua": "PE"}
# Perfiles U de chapa galvanizada 0,5 en los cantos (INTI ALT-INC001-01-05): 18 de luz y alas de 18 [U]
U_T, U_IN, U_FLANGE, U_R = 0.5, 18.0, 18.0, 0.5
U_K = 0.4  # [S] factor K del plegado
# Bisagras ficha 63 x 50 (hojas de 63 x 25) [S]
HINGE_L, HINGE_LEAF = 63.0, 25.0
LID_HINGE_X = (OUT_W - T - G.LID_HINGE_FROM_SIDE, -T + G.LID_HINGE_FROM_SIDE)  # centros, en X
DOOR_H = T + CH + T  # 1010
DOOR_HINGE_FROM_END = 120.0  # [S] centro de cada bisagra desde el canto superior e inferior de la puerta
LATCH_FROM_BOTTOM = DOOR_H / 2  # [S] cierre de tracción en el lateral opuesto, a media altura de la puerta
SEAL = (2, CW, 2, CH)  # burlete tipo D de 18: 2 x 464 + 2 x 974

SIZES = {"A3": (420.0, 297.0), "A4": (297.0, 210.0), "A3V": (297.0, 420.0), "A4V": (210.0, 297.0)}
PT = 72 / 25.4  # puntos por mm
LW = {"contorno": 0.5, "fina": 0.25, "cota": 0.18, "eje": 0.18}
DASH = {"-": "-", "--": (0, (3 * PT, 1.5 * PT)), "-.": (0, (8 * PT, 1.5 * PT, 1.5 * PT, 1.5 * PT))}
LTYPE = {"-": "CONTINUOUS", "--": "DASHED", "-.": "CENTER"}
LAYERS = {"CONTORNO": 7, "OCULTAS": 8, "EJES": 1, "COTAS": 4, "REFERENCIA": 8, "AGUJEROS": 5, "CORTE": 9,
          "TEXTO": 7, "ROTULO": 7}
GREY = (0.82, 0.82, 0.82)


def fmt(x):
    s = ("%.1f" % x).rstrip("0").rstrip(".")
    return ("0" if s in ("-0", "") else s).replace(".", ",")


def slug(text):
    out = text.lower()
    for a, b in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("ñ", "n"), ("(", ""), (")", ""), (":", "")):
        out = out.replace(a, b)
    return "-".join(w for w in out.replace(",", " ").split())


# Hoja ------------------------------------------------------------------------
class Sheet:
    """Dibujo en mm de papel que se escribe a PDF y a DXF (este, en tamaño real)."""

    def __init__(self, code, folder, title, material, qty, scale, size="A3", name=None, sheet=None):
        """`sheet`: hoja de un detalle a otra escala ("H2", "H3"...); la hoja 1 no lleva sufijo."""
        self.folder, self.title = folder, title
        self.code = code if not sheet else "%s %s" % (code, sheet)
        self.name = "%s_%s" % (code if not sheet else "%s-%s" % (code, sheet), slug(name or title))
        self.material, self.qty, self.scale = material, qty, scale
        self.W, self.H = SIZES[size]
        self.items = []
        self.line((10, 10), (self.W - 10, 10), "contorno", layer="ROTULO")
        self.line((self.W - 10, 10), (self.W - 10, self.H - 10), "contorno", layer="ROTULO")
        self.line((self.W - 10, self.H - 10), (10, self.H - 10), "contorno", layer="ROTULO")
        self.line((10, self.H - 10), (10, 10), "contorno", layer="ROTULO")
        self.title_block()

    def line(self, p, q, lw="fina", ls="-", layer="CONTORNO"):
        self.items.append(("line", tuple(p), tuple(q), lw, ls, layer))

    def poly(self, pts, closed=True, **kw):
        pts = list(pts)
        for p, q in zip(pts, pts[1:] + (pts[:1] if closed else [])):
            self.line(p, q, **kw)

    def circle(self, c, r, lw="fina", ls="-", layer="CONTORNO"):
        self.items.append(("circle", tuple(c), r, lw, ls, layer))

    def arc(self, c, r, a0, a1, lw="fina", ls="-", layer="CONTORNO"):
        self.items.append(("arc", tuple(c), r, a0, a1, lw, ls, layer))

    def fill(self, pts, color=GREY, layer="CORTE"):
        self.items.append(("fill", [tuple(p) for p in pts], color, layer))

    def text(self, p, s, size=6.5, ha="left", va="baseline", rot=0, bold=False, layer="TEXTO"):
        self.items.append(("text", tuple(p), s, size, ha, va, rot, bold, layer))

    def title_block(self):
        cells = [(36, "código", self.code, True), (80, "título", self.title, True),
                 (34, "material", self.material, False), (14, "cant.", self.qty, False),
                 (16, "escala", "1:%g" % self.scale, False), (32, "revisión y fecha", "%s %s" % (REV, FECHA), False)]
        h = 9.0
        x = self.W - 10 - sum(c[0] for c in cells)
        y = 10.0
        self.line((x, y + h), (self.W - 10, y + h), "contorno", layer="ROTULO")
        self.line((x, y), (x, y + h), "contorno", layer="ROTULO")
        for w, label, value, bold in cells:
            self.text((x + 1, y + h - 1), label, 3.6, va="top", layer="ROTULO")
            self.text((x + w / 2, y + 2.6), value, 7.5 if bold else 7, ha="center", bold=bold, layer="ROTULO")
            x += w
            self.line((x, y), (x, y + h), "fina", layer="ROTULO")
        self.text((self.W - 10 - sum(c[0] for c in cells), y + h + 2), "Cotas en mm", 7, layer="ROTULO")

    # Salidas -----------------------------------------------------------------
    def save_pdf(self, path):
        fig = plt.figure(figsize=(self.W / 25.4, self.H / 25.4))
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, self.W)
        ax.set_ylim(0, self.H)
        ax.set_aspect("equal")
        ax.axis("off")
        for it in sorted(self.items, key=lambda i: i[0] != "fill"):
            kind = it[0]
            if kind == "line":
                _, p, q, lw, ls, _ = it
                ax.plot([p[0], q[0]], [p[1], q[1]], color="k", lw=LW[lw] * PT, ls=DASH[ls], solid_capstyle="butt")
            elif kind == "circle":
                _, c, r, lw, ls, _ = it
                ax.add_patch(Circle(c, r, fill=False, lw=LW[lw] * PT, ls=DASH[ls]))
            elif kind == "arc":
                _, c, r, a0, a1, lw, ls, _ = it
                ax.add_patch(Arc(c, 2 * r, 2 * r, theta1=a0, theta2=a1, lw=LW[lw] * PT, ls=DASH[ls]))
            elif kind == "fill":
                _, pts, color, _ = it
                ax.add_patch(Polygon(pts, closed=True, fc=color, ec="none"))
            else:
                _, p, s, size, ha, va, rot, bold, _ = it
                ax.text(p[0], p[1], s, fontsize=size, ha=ha, va=va, rotation=rot, rotation_mode="anchor",
                        fontweight="bold" if bold else "normal", family="DejaVu Sans")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        fig.savefig(path, metadata={"CreationDate": None})
        plt.close(fig)

    def save_dxf(self, path):
        k = self.scale
        n = lambda v: "%.3f" % (v * k)  # noqa: E731
        out = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009", "9", "$DWGCODEPAGE", "3", "ANSI_1252",
               "9", "$INSUNITS", "70", "4", "9", "$LTSCALE", "40", "%g" % k,
               "9", "$EXTMIN", "10", "0", "20", "0", "9", "$EXTMAX", "10", n(self.W), "20", n(self.H),
               "0", "ENDSEC", "0", "SECTION", "2", "TABLES",
               "0", "TABLE", "2", "LTYPE", "70", "3",
               "0", "LTYPE", "2", "CONTINUOUS", "70", "0", "3", "Solid line", "72", "65", "73", "0", "40", "0.0",
               "0", "LTYPE", "2", "DASHED", "70", "0", "3", "__ __ __", "72", "65", "73", "2", "40", "4.5",
               "49", "3.0", "49", "-1.5",
               "0", "LTYPE", "2", "CENTER", "70", "0", "3", "____ _ ____", "72", "65", "73", "4", "40", "12.5",
               "49", "8.0", "49", "-1.5", "49", "1.5", "49", "-1.5",
               "0", "ENDTAB", "0", "TABLE", "2", "LAYER", "70", str(len(LAYERS))]
        for name, color in LAYERS.items():
            out += ["0", "LAYER", "2", name, "70", "0", "62", str(color), "6", "CONTINUOUS"]
        out += ["0", "ENDTAB", "0", "TABLE", "2", "STYLE", "70", "1",
                "0", "STYLE", "2", "STANDARD", "70", "0", "40", "0.0", "41", "1.0", "50", "0.0", "71", "0",
                "42", "2.5", "3", "txt", "4", "", "0", "ENDTAB", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
        for it in self.items:
            kind = it[0]
            if kind == "line":
                _, p, q, _, ls, layer = it
                out += ["0", "LINE", "8", layer, "6", LTYPE[ls], "10", n(p[0]), "20", n(p[1]), "30", "0",
                        "11", n(q[0]), "21", n(q[1]), "31", "0"]
            elif kind == "circle":
                _, c, r, _, ls, layer = it
                out += ["0", "CIRCLE", "8", layer, "6", LTYPE[ls], "10", n(c[0]), "20", n(c[1]), "30", "0", "40", n(r)]
            elif kind == "arc":
                _, c, r, a0, a1, _, ls, layer = it
                out += ["0", "ARC", "8", layer, "6", LTYPE[ls], "10", n(c[0]), "20", n(c[1]), "30", "0", "40", n(r),
                        "50", "%.3f" % a0, "51", "%.3f" % a1]
            elif kind == "fill":
                _, pts, _, layer = it
                if len(pts) == 4:  # SOLID: el orden de R12 es 1, 2, 4, 3
                    order = (pts[0], pts[1], pts[3], pts[2])
                else:
                    order = (pts[0], pts[1], pts[2], pts[2])
                out += ["0", "SOLID", "8", layer]
                for i, p in enumerate(order):
                    out += [str(10 + i), n(p[0]), str(20 + i), n(p[1]), str(30 + i), "0"]
            else:
                _, p, s, size, ha, va, rot, _, layer = it
                h = size / PT * 0.72  # altura de mayúscula en mm de papel
                lines = s.split("\n")
                step = size / PT * 1.25
                ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
                halign = {"left": 0, "center": 1, "right": 2}[ha]
                valign = {"baseline": 0, "bottom": 1, "center": 2, "top": 3}[va]
                shift = {"top": 0, "center": (len(lines) - 1) / 2, "bottom": len(lines) - 1,
                         "baseline": len(lines) - 1}[va]
                for i, line in enumerate(lines):
                    d = (shift - i) * step
                    q = (p[0] - d * sa, p[1] + d * ca)
                    out += ["0", "TEXT", "8", layer, "10", n(q[0]), "20", n(q[1]), "30", "0", "40", n(h),
                            "1", line, "50", "%.3f" % rot]
                    if halign or valign:
                        out += ["72", str(halign), "73", str(valign), "11", n(q[0]), "21", n(q[1]), "31", "0"]
        out += ["0", "ENDSEC", "0", "EOF"]
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="cp1252", errors="replace", newline="\r\n") as fh:
            fh.write("\n".join(out) + "\n")

    def save(self):
        base = os.path.join(PLANOS, self.folder, self.name)
        self.save_pdf(base + ".pdf")
        self.save_dxf(base + ".dxf")
        return base


class View:
    """Vista a la escala de la hoja: (u, v) del modelo -> mm de papel."""

    def __init__(self, sh, ox, oy, mx=1, my=1):
        self.sh, self.ox, self.oy, self.mx, self.my = sh, ox, oy, mx, my
        self.k = 1.0 / sh.scale

    def P(self, u, v):
        return (self.ox + self.mx * u * self.k, self.oy + self.my * v * self.k)

    def line(self, a, b, lw="fina", ls="-", layer="CONTORNO"):
        self.sh.line(self.P(*a), self.P(*b), lw, ls, layer)

    def poly(self, pts, closed=True, **kw):
        self.sh.poly([self.P(*p) for p in pts], closed, **kw)

    def rect(self, u0, v0, u1, v1, **kw):
        self.poly([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], **kw)

    def fill_rect(self, u0, v0, u1, v1, color=GREY):
        self.sh.fill([self.P(u0, v0), self.P(u1, v0), self.P(u1, v1), self.P(u0, v1)], color)

    def circle(self, c, d, **kw):
        self.sh.circle(self.P(*c), d / 2 * self.k, **kw)

    def cross(self, c, k=1.6, layer="EJES"):
        x, y = self.P(*c)
        self.sh.line((x - k, y), (x + k, y), "eje", layer=layer)
        self.sh.line((x, y - k), (x, y + k), "eje", layer=layer)

    def hole(self, c, d, tag=None, side="r", hidden=False, size=5.0, dy=0.0):
        """Agujero a escala, cruz de centro y marca."""
        r = d / 2 * self.k
        x, y = self.P(*c)
        self.sh.circle((x, y), r, "contorno" if not hidden else "fina", "--" if hidden else "-", layer="AGUJEROS")
        k = r + 1.2
        self.sh.line((x - k, y), (x + k, y), "eje", layer="EJES")
        self.sh.line((x, y - k), (x, y + k), "eje", layer="EJES")
        if tag:
            off = {"r": (k + 0.5, dy, "left", "center"), "l": (-k - 0.5, dy, "right", "center"),
                   "u": (0, k + 0.5 + dy, "center", "bottom"), "d": (0, -k - 0.5 + dy, "center", "top")}[side]
            self.sh.text((x + off[0], y + off[1]), tag, size, ha=off[2], va=off[3])

    def text(self, c, s, size=6.0, dx=0.0, dy=0.0, **kw):
        x, y = self.P(*c)
        self.sh.text((x + dx, y + dy), s, size, **kw)

    def dim(self, a, b, kind, off, text=None, size=6.5):
        """Cota lineal entre dos puntos del modelo: 'h' mide en u, 'v' en v; off en mm de papel."""
        sh = self.sh
        pa, pb = self.P(*a), self.P(*b)
        value = abs(a[0] - b[0]) if kind == "h" else abs(a[1] - b[1])
        label = text if text is not None else fmt(value)
        i, j = (0, 1) if kind == "h" else (1, 0)  # i: eje medido en el papel; j: eje de la línea de cota
        base = max(pa[j], pb[j]) if off > 0 else min(pa[j], pb[j])
        c = base + off
        for p in (pa, pb):
            s = 1 if c > p[j] else -1
            e0, e1 = p[j] + s * 0.8, c + s * 1.5
            if kind == "h":
                sh.line((p[0], e0), (p[0], e1), "cota", layer="COTAS")
            else:
                sh.line((e0, p[1]), (e1, p[1]), "cota", layer="COTAS")
        x0, x1 = sorted((pa[i], pb[i]))
        inside = x1 - x0 >= 7.0
        L, Hh = 2.2, 0.42

        def pt(t, w):
            return (t, w) if kind == "h" else (w, t)

        if inside:
            sh.line(pt(x0, c), pt(x1, c), "cota", layer="COTAS")
            heads = ((x0, 1), (x1, -1))
        else:
            sh.line(pt(x0 - 5, c), pt(x1 + 5, c), "cota", layer="COTAS")
            heads = ((x0, -1), (x1, 1))
        for t, s in heads:
            sh.fill([pt(t, c), pt(t + s * L, c + Hh), pt(t + s * L, c - Hh)], (0, 0, 0), layer="COTAS")
        mid = (x0 + x1) / 2 if inside else x1 + 6
        ha = "center" if inside else "left"
        if kind == "h":
            sh.text((mid, c + 0.7), label, size, ha=ha, va="bottom", layer="COTAS")
        else:
            sh.text((c - 0.7, mid), label, size, ha=ha, va="bottom", rot=90, layer="COTAS")

    def balloon(self, at, to, number, r=3.0):
        """Globo con el número de posición: centro `at` en mm de papel, flecha a `to` del modelo."""
        balloon_paper(self.sh, at, self.P(*to), number, r)

    def ang(self, a):
        """Ángulo del modelo (grados) en el papel, según el sentido de los ejes de la vista."""
        if self.mx < 0:
            a = 180.0 - a
        if self.my < 0:
            a = -a
        return a

    def arc(self, c, r, a0, a1, **kw):
        """Arco de radio r (modelo) entre los ángulos a0 y a1 del modelo, en sentido antihorario del modelo."""
        b0, b1 = self.ang(a0), self.ang(a1)
        if self.mx * self.my < 0:
            b0, b1 = b1, b0
        self.sh.arc(self.P(*c), r * self.k, b0, b1, **kw)

    def ordinate(self, kind, datum, feats, at, side=1, size=5.0, zero="0", gap=None, dpt=None):
        """Cotas por coordenadas desde `datum` (valor del modelo, en v si kind='v' o en u si kind='h').

        feats: puntos (u, v) del modelo. Cada uno lleva una línea de referencia hasta `at` (x del papel si
        'v', y si 'h') y su valor; los textos que se pisan se separan con un quiebre de la línea.
        """
        sh = self.sh
        i = 1 if kind == "v" else 0  # eje del papel en que se mide
        gap = gap or size / PT * 1.45
        dz = self.P(*dpt) if dpt else (self.P(0, datum) if kind == "v" else self.P(datum, 0))
        pts = [(self.P(*f), abs((f[1] if kind == "v" else f[0]) - datum)) for f in feats]
        rows = [(dz, None)] + pts
        # Agrupar los textos que se pisan, centrados en el promedio de sus posiciones
        groups = [[r[0][i], [k]] for k, r in enumerate(rows)]
        groups.sort(key=lambda g: g[0])
        changed = True
        while changed:
            changed = False
            for a in range(len(groups) - 1):
                g, h = groups[a], groups[a + 1]
                top_g = g[0] + (len(g[1]) - 1) * gap / 2
                bot_h = h[0] - (len(h[1]) - 1) * gap / 2
                if bot_h - top_g < gap:
                    n = len(g[1]) + len(h[1])
                    g[0] = (g[0] * len(g[1]) + h[0] * len(h[1])) / n
                    g[1] = sorted(g[1] + h[1], key=lambda k: rows[k][0][i])
                    del groups[a + 1]
                    changed = True
                    break
        place = {}
        for c, ks in groups:
            for j, k in enumerate(ks):
                place[k] = c + (j - (len(ks) - 1) / 2) * gap
        knee = at - side * 3.5
        self.last_ordinate = [place[k] for k in range(len(rows))]
        for k, (p, value) in enumerate(rows):
            t = place[k]
            if kind == "v":
                start = p[0] + side * 0.8
                sh.line((start, p[1]), (knee, p[1]), "cota", layer="COTAS")
                sh.line((knee, p[1]), (at, t), "cota", layer="COTAS")
                sh.text((at + side * 0.8, t), zero if value is None else fmt(value), size,
                        ha="left" if side > 0 else "right", va="center", layer="COTAS",
                        bold=value is None)
            else:
                start = p[1] + side * 0.8
                sh.line((p[0], start), (p[0], knee), "cota", layer="COTAS")
                sh.line((p[0], knee), (t, at), "cota", layer="COTAS")
                sh.text((t, at + side * 0.8), zero if value is None else fmt(value), size, rot=90,
                        ha="left" if side > 0 else "right", va="center", layer="COTAS", bold=value is None)

    def dim_aligned(self, a, b, off, text=None, size=6.0):
        """Cota paralela a la recta a-b, corrida `off` mm de papel hacia la izquierda de a -> b en el papel."""
        sh = self.sh
        pa, pb = self.P(*a), self.P(*b)
        dx, dy = pb[0] - pa[0], pb[1] - pa[1]
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        s = 1 if off > 0 else -1
        qa = (pa[0] + nx * off, pa[1] + ny * off)
        qb = (pb[0] + nx * off, pb[1] + ny * off)
        for p, q in ((pa, qa), (pb, qb)):
            sh.line((p[0] + nx * s * 0.8, p[1] + ny * s * 0.8), (q[0] + nx * s * 1.5, q[1] + ny * s * 1.5),
                    "cota", layer="COTAS")
        sh.line(qa, qb, "cota", layer="COTAS")
        Lh, Hh = 2.2, 0.42
        for q, d in ((qa, 1), (qb, -1)):
            sh.fill([q, (q[0] + d * ux * Lh + nx * Hh, q[1] + d * uy * Lh + ny * Hh),
                     (q[0] + d * ux * Lh - nx * Hh, q[1] + d * uy * Lh - ny * Hh)], (0, 0, 0), layer="COTAS")
        value = math.hypot(a[0] - b[0], a[1] - b[1])
        rot = math.degrees(math.atan2(uy, ux))
        if rot > 90 or rot <= -90:
            rot += 180
        rr = math.radians(rot)
        m = ((qa[0] + qb[0]) / 2 - math.sin(rr) * 0.7, (qa[1] + qb[1]) / 2 + math.cos(rr) * 0.7)
        sh.text(m, text if text is not None else fmt(value), size, ha="center", va="bottom", rot=rot,
                layer="COTAS")

    def angle(self, c, r, a0, a1, text, size=6.0, dr=1.5):
        """Cota de ángulo entre las direcciones a0 y a1 del modelo (grados, antihorario), con arco de radio r (papel)."""
        sh = self.sh
        cc = self.P(*c)
        b0, b1 = self.ang(a0), self.ang(a1)
        if self.mx * self.my < 0:
            b0, b1 = b1, b0
        while b1 < b0:
            b1 += 360
        sh.arc(cc, r, b0, b1, "cota", layer="COTAS")
        for b, s in ((b0, 1), (b1, -1)):
            rb = math.radians(b)
            p = (cc[0] + r * math.cos(rb), cc[1] + r * math.sin(rb))
            tx, ty = -math.sin(rb) * s, math.cos(rb) * s
            nx, ny = math.cos(rb), math.sin(rb)
            sh.fill([p, (p[0] + tx * 2.0 + nx * 0.4, p[1] + ty * 2.0 + ny * 0.4),
                     (p[0] + tx * 2.0 - nx * 0.4, p[1] + ty * 2.0 - ny * 0.4)], (0, 0, 0), layer="COTAS")
        bm = math.radians((b0 + b1) / 2)
        sh.text((cc[0] + (r + dr) * math.cos(bm), cc[1] + (r + dr) * math.sin(bm)), text, size,
                ha="left" if math.cos(bm) > 0.3 else ("right" if math.cos(bm) < -0.3 else "center"),
                va="bottom" if math.sin(bm) > 0.3 else ("top" if math.sin(bm) < -0.3 else "center"), layer="COTAS")

    def breakline(self, a, b, n=1):
        """Línea de rotura (fina, con un zigzag en el medio) entre dos puntos del modelo."""
        pa, pb = self.P(*a), self.P(*b)
        dx, dy = pb[0] - pa[0], pb[1] - pa[1]
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        m = (pa[0] + dx / 2, pa[1] + dy / 2)
        pts = [pa, (m[0] - ux * 2, m[1] - uy * 2), (m[0] - ux * 0.7 + nx * 2.2, m[1] - uy * 0.7 + ny * 2.2),
               (m[0] + ux * 0.7 - nx * 2.2, m[1] + uy * 0.7 - ny * 2.2), (m[0] + ux * 2, m[1] + uy * 2), pb]
        self.sh.poly(pts, closed=False, lw="fina", layer="CONTORNO")


def balloon_paper(sh, at, q, number, r=3.0, via=None):
    """Globo con centro `at` y línea hasta el punto `q`, los dos en mm de papel; con `via`, la línea quiebra ahí."""
    t = via or q
    d = math.hypot(at[0] - t[0], at[1] - t[1]) or 1.0
    s = (at[0] + (t[0] - at[0]) * r / d, at[1] + (t[1] - at[1]) * r / d)
    sh.circle(at, r, "fina", layer="TEXTO")
    if via:
        sh.line(s, via, "cota", layer="TEXTO")
        s = via
    sh.line(s, q, "cota", layer="TEXTO")
    sh.circle(q, 0.45, "contorno", layer="TEXTO")
    sh.text((at[0], at[1] - 0.2), str(number), 7, ha="center", va="center", bold=True)


def spread(values, gap):
    """Posiciones lo más cerca posible de `values` (ya ordenados), separadas al menos `gap` y en el mismo orden."""
    groups = [[v, 1] for v in values]
    changed = True
    while changed:
        changed = False
        for i in range(len(groups) - 1):
            (c0, n0), (c1, n1) = groups[i], groups[i + 1]
            if (c1 - (n1 - 1) * gap / 2) - (c0 + (n0 - 1) * gap / 2) < gap:
                groups[i] = [(c0 * n0 + c1 * n1) / (n0 + n1), n0 + n1]
                del groups[i + 1]
                changed = True
                break
    out = []
    for c, n in groups:
        out += [c + (j - (n - 1) / 2) * gap for j in range(n)]
    return out


def spread_avoiding(values, gap, avoid=(), clear=4.0):
    """Como spread, y además fuera de las franjas de `clear` alrededor de `avoid` (textos de cotas, que no se
    mueven). Los textos cercanos forman una sola franja: el globo va a su borde más cercano."""
    bands = []
    for lo, hi in sorted((a - clear, a + clear) for a in avoid):
        if bands and lo <= bands[-1][1]:
            bands[-1][1] = max(bands[-1][1], hi)
        else:
            bands.append([lo, hi])

    def free(y):
        for lo, hi in bands:
            if lo < y < hi:
                return lo if y - lo <= hi - y else hi
        return y

    pos = spread(values, gap)
    for _ in range(50):
        new = [free(y) for y in pos]
        for i in range(1, len(new)):  # el orden y la separación entre globos
            if new[i] - new[i - 1] < gap:
                new[i] = new[i - 1] + gap
        if all(abs(a - b) < 1e-9 for a, b in zip(new, pos)):
            break
        pos = new
    return pos


def balloon_columns(sh, items, gap=8.0, avoid=None, knees=None):
    """Globos alineados en columnas: items = [(número, punto en el papel, x de la columna)].

    Cada globo va a la altura de su punto, con la línea horizontal; los que se pisan se separan sin
    cambiar el orden, así las líneas no se cruzan. avoid = {x de la columna: [y de textos que no hay que pisar]};
    knees = {x de la columna: x donde la línea deja de ser horizontal}, para pasar entre esos textos.
    """
    for x in sorted({it[2] for it in items}):
        col = sorted((it for it in items if it[2] == x), key=lambda it: it[1][1])
        ys = spread_avoiding([it[1][1] for it in col], gap, (avoid or {}).get(x, ()))
        kx = (knees or {}).get(x)
        for (num, q, _), y in zip(col, ys):
            via = (kx, y) if kx is not None and abs(y - q[1]) > 0.05 else None
            balloon_paper(sh, (x, y), q, num, via=via)


def balloon_rows(sh, items, gap=8.0):
    """Globos alineados en filas: items = [(número, punto en el papel, y de la fila)].

    Cada globo va sobre la vertical de su punto; los que se pisan se separan sin cambiar el orden.
    """
    for y in sorted({it[2] for it in items}):
        row = sorted((it for it in items if it[2] == y), key=lambda it: it[1][0])
        for (num, q, _), x in zip(row, spread([it[1][0] for it in row], gap)):
            balloon_paper(sh, (x, y), q, num)


def clip(sh, i0, x0, y0, x1, y1):
    """Recorta al rectángulo del papel los elementos agregados a la hoja desde el índice i0.

    Líneas: Liang-Barsky. Círculos, arcos y textos: quedan si su centro o punto de inserción cae adentro.
    """
    keep = sh.items[:i0]
    inside = lambda p: x0 - 1e-6 <= p[0] <= x1 + 1e-6 and y0 - 1e-6 <= p[1] <= y1 + 1e-6  # noqa: E731
    for it in sh.items[i0:]:
        if it[0] == "line":
            (px, py), (qx, qy) = it[1], it[2]
            dx, dy = qx - px, qy - py
            t0, t1 = 0.0, 1.0
            ok = True
            for p_, q_ in ((-dx, px - x0), (dx, x1 - px), (-dy, py - y0), (dy, y1 - py)):
                if abs(p_) < 1e-12:
                    if q_ < 0:
                        ok = False
                        break
                    continue
                r = q_ / p_
                if p_ < 0:
                    t0 = max(t0, r)
                else:
                    t1 = min(t1, r)
            if ok and t1 - t0 > 1e-9:
                keep.append(("line", (px + t0 * dx, py + t0 * dy), (px + t1 * dx, py + t1 * dy)) + it[3:])
        elif it[0] == "fill":
            if all(inside(p) for p in it[1]):
                keep.append(it)
        elif inside(it[1]):
            keep.append(it)
    sh.items = keep


def table(sh, x, y, cols, rows, header, rh=4.4, size=6.0, hh=None):
    """Tabla con grilla: cols = [(ancho, alineación)], header = textos; y es el borde de arriba."""
    hh = hh or rh
    widths = [c[0] for c in cols]
    total = sum(widths)
    ys = [y, y - hh] + [y - hh - rh * (i + 1) for i in range(len(rows))]
    for yy in ys:
        sh.line((x, yy), (x + total, yy), "fina" if yy not in (ys[0], ys[1], ys[-1]) else "contorno", layer="TEXTO")
    xx = x
    for w in widths + [0]:
        sh.line((xx, ys[0]), (xx, ys[-1]), "fina", layer="TEXTO")
        xx += w
    for row, top, h, bold in [(header, ys[0], hh, True)] + [(r, ys[i + 1], rh, False) for i, r in enumerate(rows)]:
        xx = x
        for (w, align), cell in zip(cols, row):
            tx = {"l": xx + 1.2, "c": xx + w / 2, "r": xx + w - 1.2}[align]
            sh.text((tx, top - h / 2), str(cell), size, ha={"l": "left", "c": "center", "r": "right"}[align],
                    va="center", bold=bold)
            xx += w
    return ys[-1]


def kfl08_outline(sh, c, k, ls="--"):
    """Brida de dos orejas del KFL08 en mm de papel (simétrica: no depende del sentido de la vista)."""
    R, d = G.KFL08_PLATE_HEIGHT / 2 * k, G.KFL08_HOLE_CENTER_SPACING / 2 * k
    r = (G.KFL08_PLATE_LENGTH - G.KFL08_HOLE_CENTER_SPACING) / 2 * k
    b = math.degrees(math.asin((R - r) / d))
    cb, sb = math.cos(math.radians(b)), math.sin(math.radians(b))
    for s in (1, -1):
        e = (c[0], c[1] + s * d)
        sh.arc(e, r, b if s > 0 else 180 + b, 180 - b if s > 0 else 360 - b, ls=ls, layer="REFERENCIA")
        for sx in (1, -1):
            sh.line((c[0] + sx * R * cb, c[1] + s * R * sb), (e[0] + sx * r * cb, e[1] + s * r * sb), ls=ls,
                    layer="REFERENCIA")
    sh.arc(c, R, -b, b, ls=ls, layer="REFERENCIA")
    sh.arc(c, R, 180 - b, 180 + b, ls=ls, layer="REFERENCIA")


# 01-01 y 01-02 Laterales --------------------------------------------------------
def deflector_profile():
    """Perfil del deflector en el lateral (Y, Z): cara interior de cada paño y extremos con el espesor.

    Mismas cuentas que make_deflector y PL.deflector_tabs. Devuelve (paños [(a, b, n)], punto más bajo,
    punto más cercano al fondo).
    """
    unit = lambda a: (math.cos(math.radians(a)), math.sin(math.radians(a)))  # noqa: E731
    add = lambda p, q, k=1.0: (p[0] + k * q[0], p[1] + k * q[1])  # noqa: E731
    seg = G.DEFLECTOR_SEGMENTS
    main = unit(-G.DEFLECTOR_INCLINATION)
    rise1 = unit(180.0 - G.DEFLECTOR_INCLINATION - G.DEFLECTOR_BENDS[0])
    rise2 = unit(180.0 - G.DEFLECTOR_INCLINATION - sum(G.DEFLECTOR_BENDS))
    knee = add((0, 0), rise1, seg[1])
    segments = [((0, 0), add((0, 0), main, seg[0]), (-main[1], main[0])),
                ((0, 0), knee, (rise1[1], -rise1[0])),
                (knee, add(knee, rise2, seg[2]), (rise2[1], -rise2[0]))]
    pts = []
    for a, b, n in segments:
        pts += [a, b, add(a, n, -G.DEFLECTOR_THICKNESS), add(b, n, -G.DEFLECTOR_THICKNESS),
                add(a, n, G.DEFLECTOR_TAB), add(b, n, G.DEFLECTOR_TAB)]
    off = (G.DEFLECTOR_UPRIGHT_GAP - min(p[0] for p in pts), G.DEFLECTOR_LOWEST_Z - min(p[1] for p in pts))
    pts = [add(p, off) for p in pts]
    segments = [(add(a, off), add(b, off), n) for a, b, n in segments]
    return segments, min(pts, key=lambda p: p[1]), min(pts, key=lambda p: p[0])


def lateral_rows(husillo):
    """Agujeros de un lateral: (marca, desde el canto trasero, desde el canto inferior o None si es en el canto,
    agujero, para). Mismas marcas que las plantillas."""
    rows = []
    for idx, z in enumerate(G.AXIS_ZS, start=1):
        for dz, tag in ((G.KFL08_HOLE_CENTER_SPACING / 2, "a"), (-G.KFL08_HOLE_CENTER_SPACING / 2, "b")):
            rows.append(("K%d%s" % (idx, tag), G.PIVOT_Y, z + dz, "Ø%s × %s" % (fmt(PILOT_D), fmt(PILOT_FACE)),
                         "KFL08 de la bandeja %d: tornillo para madera %s, cabeza tanque" % (idx, KFL08_SCREW)))
    for i, s in enumerate(PL.fan_sheet()[4], start=1):
        rows.append(("V%d" % i, s[0], s[1], "Ø%s × %s" % (fmt(PILOT_D), fmt(PILOT_FACE)),
                     "pestaña de la chapa del ventilador: autoperforante 4,2 × 13"))
    for i, s in enumerate(PL.nursery_screws(), start=1):
        rows.append(("N%d" % i, s[0], s[1], "Ø%s × %s" % (fmt(PILOT_D), fmt(PILOT_FACE)),
                     "soporte de la nacedora (L 20 × 20 × 3,2): autoperforante 4,2 × 13"))
    for i, (quad, mid) in enumerate(PL.deflector_tabs(), start=1):
        rows.append(("D%d" % i, mid[0], mid[1], "Ø%s × %s" % (fmt(PILOT_D), fmt(PILOT_FACE)),
                     "pestaña del deflector: autoperforante 4,2 × 13"))
    if husillo:
        for z, tag, name in ((G.KP08_UPPER_Z, "S", "superior"), (G.KP08_LOWER_Z, "I", "inferior")):
            for kk, dy in enumerate((-G.KP08_MOUNT_HOLE_SPACING / 2, G.KP08_MOUNT_HOLE_SPACING / 2), start=1):
                rows.append(("P%s%d" % (tag, kk), G.SCREW_Y + dy, z, "Ø%s × %s" % (fmt(PILOT_D), fmt(PILOT_FACE)),
                             "KP08 %s: tornillo para madera %s, cabeza tanque" % (name, KP08_SCREW)))
        for (ry, rz), tag in ((G.LIMIT_UPPER_ROLLER, "A"), (G.LIMIT_LOWER_ROLLER, "B")):
            rows.append(("F%s" % tag, ry, rz, "centro", "final de carrera %s: rodillo; agujeros con la pieza" % tag))
        for name, func, ang, c in G.reed_positions():
            rows.append(("R%s" % name, c[0], c[1], "centro", "reed %s sobre su taco de %s; agujeros con la pieza"
                         % (name, fmt(G.REED_SPACER))))
    for i, y in enumerate(DOWEL_Y, start=1):
        rows.append(("T%d" % i, y, ROOF_MID, "Ø8 × %s" % fmt(DOWEL_FACE), "tarugo del techo"))
    rows.append(("T4", DOWEL_FRONT[0], DOWEL_FRONT[1], "Ø8 × %s" % fmt(DOWEL_FACE), "tarugo del frente del cajón"))
    for i, y in enumerate(DOWEL_Y, start=1):
        rows.append(("C%d" % i, y, None, "Ø8 × %s" % fmt(DOWEL_EDGE), "tarugo de la tapa inferior, en el canto inferior"))
    for i, z in enumerate(BACK_SCREW_Z, start=1):
        rows.append(("S%d" % i, None, z, "Ø%s × %s" % (fmt(PILOT_D), fmt(PILOT_EDGE)),
                     "tornillo del fondo %s, en el canto trasero" % BACK_SCREW))
    return rows


def lateral_parts(v, husillo, tag_in, labels=True):
    """Piezas que apoyan en el lateral (punteado), agujeros y marcas, en la vista `v` (u = Y, v = Z)."""
    sh = v.sh
    mx = v.mx
    for idx, z in enumerate(G.AXIS_ZS, start=1):
        kfl08_outline(sh, v.P(G.PIVOT_Y, z), v.k)
        v.cross((G.PIVOT_Y, z), 4.0 if v.k < 0.3 else 15.0)
        for dz, tag in ((G.KFL08_HOLE_CENTER_SPACING / 2, "a"), (-G.KFL08_HOLE_CENTER_SPACING / 2, "b")):
            v.hole((G.PIVOT_Y, z + dz), G.KFL08_MOUNT_HOLE_DIAMETER, "K%d%s" % (idx, tag) if labels else None,
                   side=tag_in)
    low, high, tab_low, tab_high, screws = PL.fan_sheet()
    v.line(low, high, layer="REFERENCIA")
    v.poly([low, tab_low, tab_high], closed=False, ls="--", layer="REFERENCIA")
    for i, s in enumerate(screws, start=1):
        v.hole(s, PL.SCREW_D, "V%d" % i if labels else None, side=tag_in)
    y0, y1 = FC.NURSERY_Y
    top = FC.NURSERY_TOP_Z
    v.rect(y0, top - FC.NURSERY_LEG, y1, top, ls="--", layer="REFERENCIA")
    v.line((y0, top - FC.NURSERY_T), (y1, top - FC.NURSERY_T), ls="--", layer="REFERENCIA")
    for i, s in enumerate(PL.nursery_screws(), start=1):
        v.hole(s, PL.SCREW_D, "N%d" % i if labels else None, side="u", dy=0.5)
    for i, (quad, mid) in enumerate(PL.deflector_tabs(), start=1):
        v.poly(quad, ls="--", layer="REFERENCIA")
        v.line(quad[0], quad[1], layer="REFERENCIA")
        v.hole(mid, PL.SCREW_D, "D%d" % i if labels else None, side=tag_in)
    if husillo:
        for z, tag in ((G.KP08_UPPER_Z, "S"), (G.KP08_LOWER_Z, "I")):
            v.rect(G.SCREW_Y - G.KP08_BASE_LENGTH / 2, z - 6.5, G.SCREW_Y + G.KP08_BASE_LENGTH / 2, z + 6.5,
                   ls="--", layer="REFERENCIA")
            for kk, dy in enumerate((-G.KP08_MOUNT_HOLE_SPACING / 2, G.KP08_MOUNT_HOLE_SPACING / 2), start=1):
                v.hole((G.SCREW_Y + dy, z), G.KP08_MOUNT_HOLE_DIAMETER, "P%s%d" % (tag, kk) if labels else None,
                       side="u", dy=1.0)
        v.line((G.SCREW_Y, G.SCREW_BOTTOM_Z), (G.SCREW_Y, G.SCREW_TOP_Z), "eje", "-.", layer="EJES")
        tx, ty, tz = G.LIMIT_BODY
        kp08_top = G.KP08_LOWER_Z + 6.5
        for (ry, rz), lower, tag in ((G.LIMIT_UPPER_ROLLER, False, "A"), (G.LIMIT_LOWER_ROLLER, True, "B")):
            z0 = max(rz - tz / 2, kp08_top + G.LIMIT_KP08_GAP) if lower else rz - tz / 2
            v.rect(G.LIMIT_BACK_GAP, z0, G.LIMIT_BACK_GAP + ty, z0 + tz, ls="--", layer="REFERENCIA")
            v.circle((ry, rz), G.LIMIT_ROLLER, ls="--", layer="REFERENCIA")
            v.cross((ry, rz), 2.2 if v.k < 0.3 else 4.0)
            if labels:
                v.text((ry, rz), "F%s" % tag, 5, dx=mx * 7, ha="center", va="center")
        L, B = G.REED_BODY[0], G.REED_BODY[1]
        for name, func, ang, c in G.reed_positions():
            a = math.radians(ang)
            d, nn = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
            v.poly([(c[0] + i * L / 2 * d[0] + j * B / 2 * nn[0], c[1] + i * L / 2 * d[1] + j * B / 2 * nn[1])
                    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], ls="--", layer="REFERENCIA")
            v.cross(c, 3.0 if v.k < 0.3 else 8.0)
            if labels:
                v.text(c, "R%s" % name, 5, dx=mx * 9, ha="center", va="center")


def lateral(husillo):
    code = "LI150-V3-01-01" if husillo else "LI150-V3-01-02"
    title = "Lateral del husillo" if husillo else "Lateral opuesto"
    sh = Sheet(code, "01-mueble", title, "MDF 18 mm", "1 u", 5, "A3")
    # Vista desde adentro de la cámara: u = Y (desde el canto trasero), v = Z (desde el canto inferior).
    # Lateral del husillo: canto trasero a la derecha; lateral opuesto: a la izquierda.
    mx = -1 if husillo else 1
    x_rear = 162.0 if husillo else 58.0
    v = View(sh, x_rear, 40.0, mx=mx)
    front_off = -8 if husillo else 8  # cotas del lado de la puerta
    tag_in = "l" if husillo else "r"  # marcas hacia la puerta
    v.rect(0, 0, CD, LAT_H, lw="contorno")
    # Piezas que apoyan en el lateral (referencia)
    v.rect(0, CH, CD, CH + T, ls="--", layer="REFERENCIA")
    v.text((350.0, CH + T / 2), "techo", 5, ha="center", va="center")
    v.rect(CD - T, G.ROOF_TOP_Z, CD, LAT_H, ls="--", layer="REFERENCIA")
    v.text((CD - T, LAT_H - 25), "frente del cajón", 5, dx=-mx * 1.5, ha="left" if husillo else "right",
           va="center")
    lateral_parts(v, husillo, tag_in)
    for i, y in enumerate(DOWEL_Y, start=1):
        v.hole((y, ROOF_MID), DOWEL_D, "T%d" % i, side="u", dy=1.0)
    v.hole(DOWEL_FRONT, DOWEL_D, "T4", side=tag_in)
    for i, y in enumerate(DOWEL_Y, start=1):  # en el canto inferior, en el centro del espesor
        v.rect(y - DOWEL_D / 2, 0, y + DOWEL_D / 2, DOWEL_EDGE, ls="--", layer="OCULTAS")
        v.text((y, DOWEL_EDGE / 2), "C%d" % i, 5, dx=2.0 * -mx, ha="left" if not husillo else "right", va="center")
    for i, z in enumerate(BACK_SCREW_Z, start=1):  # en el canto trasero, en el centro del espesor
        v.rect(0, z - PILOT_D / 2, PILOT_EDGE, z + PILOT_D / 2, ls="--", layer="OCULTAS")
        v.text((PILOT_EDGE, z), "S%d" % i, 5, dx=mx * 1.0, ha="right" if husillo else "left", va="center")

    # Cotas de la placa, del lado de la puerta
    v.dim((CD, 0), (CD, CH), "v", front_off)
    v.dim((CD, G.ROOF_TOP_Z), (CD, LAT_H), "v", front_off)
    v.dim((CD, 0), (CD, G.ROOF_TOP_Z), "v", front_off * 2)
    v.dim((CD, 0), (CD, LAT_H), "v", front_off * 3)
    # Cotas de referencia de cada grupo, por coordenadas: desde el techo y el piso (del lado del fondo),
    # desde el fondo y la puerta (arriba) y el deflector desde el fondo (abajo)
    col = x_rear - mx * 9.0
    side = -mx
    roof = [(G.PIVOT_Y, z) for z in G.AXIS_ZS] + [PL.fan_sheet()[0]]
    if husillo:
        roof += [(G.SCREW_Y, G.KP08_UPPER_Z), (G.SCREW_Y, G.KP08_LOWER_Z), G.LIMIT_UPPER_ROLLER,
                 G.LIMIT_LOWER_ROLLER] + [c for _, _, _, c in G.reed_positions()]
    v.ordinate("v", CH, roof, col, side, zero="0 techo")
    segments, lowest, backmost = deflector_profile()
    v.ordinate("v", 0.0, [(FC.NURSERY_Y[0], FC.NURSERY_TOP_Z), lowest], col, side, zero="0 piso")
    low, high = PL.fan_sheet()[:2]
    top_rows = [(G.PIVOT_Y, G.AXIS_ZS[-1] + G.KFL08_HOLE_CENTER_SPACING / 2), low, high]
    if husillo:
        top_rows += [(G.SCREW_Y, G.SCREW_TOP_Z)] + [G.reed_positions()[0][3]]
    yt = v.P(0, LAT_H)[1]
    v.ordinate("h", 0.0, top_rows, yt + 5.0, 1, zero="0 fondo")
    v.dim((high[0], LAT_H), (CD, LAT_H), "h", 16)  # chapa del ventilador desde el canto delantero
    v.ordinate("h", 0.0, [backmost], v.P(0, 0)[1] - 5.0, -1, zero="0 fondo")
    v.dim((0, 0), (CD, 0), "h", -15)
    xm = (v.P(0, 0)[0] + v.P(CD, 0)[0]) / 2
    sh.text((xm, 15), "Vista desde adentro de la cámara", 8, ha="center", va="center", bold=True)
    sh.text((v.P(0, 0)[0], 15), "canto trasero", 5.5, ha="center", va="center")
    sh.text((v.P(CD, 0)[0], 15), "canto delantero", 5.5, ha="center", va="center")

    # Tabla de agujeros
    rows = lateral_rows(husillo)
    ytop = table(sh, 205, 280, [(12, "c"), (24, "r"), (24, "r"), (22, "c"), (120, "l")],
                 [(r[0], "canto" if r[1] is None else fmt(r[1]), "canto" if r[2] is None else fmt(r[2]), r[3], r[4])
                  for r in rows],
                 ("Marca", "Del canto trasero", "Del canto inferior", "Agujero", "Para"), rh=4.2, size=5.8)
    notes = [
        "Agujeros en la cara que mira a la cámara, salvo C (canto inferior) y S (canto trasero), en el centro del espesor.",
        "Perforar con las plantillas %s (parte superior) y %s (parte inferior), apoyadas en el mueble armado."
        % (("LI150-V3-P-01", "LI150-V3-P-02") if husillo else ("LI150-V3-P-03", "LI150-V3-P-04")),
        "«centro»: la pieza se apoya en el contorno punteado y se marcan sus agujeros.",
        "Punteado: piezas que apoyan en el lateral, para ubicar. Cotas de referencia desde el techo, el piso y el fondo.",
    ]
    if husillo:
        notes.append("Zona del husillo: LI150-V3-01-01 H2.")
    for i, s in enumerate(notes):
        sh.text((205, ytop - 5 - 4.4 * i), s, 5.5)
    return sh


def lateral_detalle():
    """01-01 H2: zona del husillo del lateral del husillo a 1:2."""
    sh = Sheet("LI150-V3-01-01", "01-mueble", "Lateral del husillo: zona del husillo", "MDF 18 mm", "1 u", 2,
               "A3", sheet="H2")
    u_max, z_min = 300.0, 585.0
    x_rear = 205.0
    v = View(sh, x_rear, 40.0 - z_min / 2, mx=-1)
    # Recorte del lateral: canto trasero y techo; rotura del lado de la puerta y abajo
    v.line((0, z_min), (0, CH + T), lw="contorno")
    v.line((0, CH + T), (u_max, CH + T), lw="fina")
    v.breakline((u_max, z_min), (u_max, CH + T))
    v.breakline((0, z_min), (u_max, z_min))
    v.rect(0, CH, u_max, CH + T, ls="--", layer="REFERENCIA")
    v.text((150.0, CH + T / 2), "techo", 6, ha="center", va="center")
    i0 = len(sh.items)
    lateral_parts(v, True, "l", labels=False)
    (cx0, cy0), (cx1, cy1) = v.P(u_max, z_min), v.P(0, CH + T)
    clip(sh, i0, cx0, cy0, cx1, cy1)
    v.hole((DOWEL_Y[0], ROOF_MID), DOWEL_D, "T1", side="u", dy=1.0, size=6.0)
    v.hole((DOWEL_Y[1], ROOF_MID), DOWEL_D, "T2", side="u", dy=1.0, size=6.0)
    for idx in (3,):
        z = G.AXIS_ZS[idx - 1]
        for dz, tag in ((G.KFL08_HOLE_CENTER_SPACING / 2, "a"), (-G.KFL08_HOLE_CENTER_SPACING / 2, "b")):
            v.text((G.PIVOT_Y, z + dz), "K3%s" % tag, 6, dx=-10, ha="left", va="center")
    for z, tag in ((G.KP08_UPPER_Z, "S"), (G.KP08_LOWER_Z, "I")):
        for kk, dy in enumerate((-G.KP08_MOUNT_HOLE_SPACING / 2, G.KP08_MOUNT_HOLE_SPACING / 2), start=1):
            v.text((G.SCREW_Y + dy, z), "P%s%d" % (tag, kk), 6, dy=4.2, ha="center", va="bottom")
    for (ry, rz), tag in ((G.LIMIT_UPPER_ROLLER, "A"), (G.LIMIT_LOWER_ROLLER, "B")):
        v.text((ry, rz), "F%s" % tag, 6, dx=-3.5, dy=3.0, ha="left", va="bottom")
    for name, func, ang, c in G.reed_positions():
        v.text(c, "R%s" % name, 6, dx=-13, ha="center", va="center")
    # Cotas desde el techo (del lado del fondo, a la derecha)
    feats = [("eje 3", (G.PIVOT_Y, G.AXIS_ZS[2])), ("KP08 S", (G.SCREW_Y, G.KP08_UPPER_Z)),
             ("KP08 I", (G.SCREW_Y, G.KP08_LOWER_Z)), ("FA", G.LIMIT_UPPER_ROLLER), ("FB", G.LIMIT_LOWER_ROLLER)]
    feats += [("R" + n, c) for n, _, _, c in G.reed_positions()]
    feats.sort(key=lambda f: -f[1][1])
    col = x_rear + 9.0
    v.ordinate("v", CH, [p for _, p in feats], col, 1, size=6.5, zero="0 techo")
    # Cotas desde el fondo (arriba)
    yt = v.P(0, CH + T)[1]
    v.ordinate("h", 0.0, [(G.SCREW_Y - G.KP08_MOUNT_HOLE_SPACING / 2, G.KP08_UPPER_Z + 6.5),
                          (G.SCREW_Y, G.SCREW_TOP_Z), (G.SCREW_Y + G.KP08_MOUNT_HOLE_SPACING / 2, G.KP08_UPPER_Z + 6.5),
                          (G.REED_CENTERS[0][2], CH - G.REED_CENTERS[0][3]),
                          (G.PIVOT_Y, G.AXIS_ZS[2] + G.KFL08_HOLE_CENTER_SPACING / 2)],
               yt + 6.0, 1, size=6.5, zero="0 fondo", dpt=(0, CH + T))
    # Cotas de las piezas
    tx, ty, tz = G.LIMIT_BODY
    z0 = G.LIMIT_UPPER_ROLLER[1] - tz / 2
    v.dim((G.LIMIT_BACK_GAP, z0), (G.LIMIT_BACK_GAP + ty, z0), "h", -4, size=6)
    v.dim((G.LIMIT_BACK_GAP + ty, z0), (G.LIMIT_BACK_GAP + ty, z0 + tz), "v", -4, size=6)
    kz = G.KP08_UPPER_Z
    v.dim((G.SCREW_Y - G.KP08_BASE_LENGTH / 2, kz - 6.5), (G.SCREW_Y + G.KP08_BASE_LENGTH / 2, kz - 6.5), "h", -10,
          size=6)
    v.dim((G.SCREW_Y - G.KP08_MOUNT_HOLE_SPACING / 2, kz - 6.5), (G.SCREW_Y + G.KP08_MOUNT_HOLE_SPACING / 2, kz - 6.5),
          "h", -4.5, size=6)
    zk = G.AXIS_ZS[2]
    v.dim((G.PIVOT_Y, zk - G.KFL08_HOLE_CENTER_SPACING / 2), (G.PIVOT_Y, zk + G.KFL08_HOLE_CENTER_SPACING / 2), "v",
          -22, size=6)
    reed = G.reed_positions()[0]
    v.angle(reed[3], 9.0, 180.0 + reed[2], 180.0, "%s°" % fmt(abs(reed[2])), size=6)
    v.line((reed[3][0] - 20, reed[3][1]), (reed[3][0] + 20, reed[3][1]), "eje", "-.", layer="EJES")
    sh.text(((v.P(0, 0)[0] + v.P(u_max, 0)[0]) / 2, yt + 26), "Zona del husillo, vista desde adentro de la cámara",
            8, ha="center", bold=True)
    sh.text((v.P(0, z_min)[0], v.P(0, z_min)[1] - 6), "canto trasero", 6, ha="center", va="top")
    # Tabla
    names = {"K3a", "K3b", "PS1", "PS2", "PI1", "PI2", "FA", "FB", "RA", "RB", "T1", "T2"}
    rows = [r for r in lateral_rows(True) if r[0] in names]
    y = table(sh, 245, 280, [(12, "c"), (24, "r"), (24, "r"), (20, "c"), (82, "l")],
              [(r[0], "canto" if r[1] is None else fmt(r[1]), fmt(r[2]), r[3], r[4]) for r in rows],
              ("Marca", "Del canto trasero", "Del canto inferior", "Agujero", "Para"), rh=4.4, size=5.4)
    for i, s in enumerate((
        "Mismas marcas que la hoja 1 y la plantilla LI150-V3-P-01.",
        "KP08: base de %s × 13 contra el lateral, agujeros a %s." % (fmt(G.KP08_BASE_LENGTH),
                                                                     fmt(G.KP08_MOUNT_HOLE_SPACING)),
        "Finales de carrera: cuerpo de %s × %s a %s del fondo; rodillo Ø%s." % (
            fmt(G.LIMIT_BODY[1]), fmt(G.LIMIT_BODY[2]), fmt(G.LIMIT_BACK_GAP), fmt(G.LIMIT_ROLLER)),
        "Reed de %s × %s sobre un taco de %s; RA inclinado %s°, RB en línea con el eje 3." % (
            fmt(G.REED_BODY[0]), fmt(G.REED_BODY[1]), fmt(G.REED_SPACER), fmt(abs(G.REED_CENTERS[0][4]))),
        "Finales y reed: apoyar la pieza en el contorno punteado y marcar sus agujeros.",
        "Cotas de referencia desde la cara de abajo del techo y desde el canto trasero.",
    )):
        sh.text((245, y - 6 - 4.6 * i), s, 6)
    return sh


# 01-03 Tapa superior -------------------------------------------------------------
def tapa_superior():
    sh = Sheet("LI150-V3-01-03", "01-mueble", "Tapa superior", "MDF 18 mm", "1 u", 5, "A4")
    # Vista desde arriba, frente abajo: u = 482 - X (lado del husillo a la izquierda), v = 500 - Y.
    v = View(sh, 40, 40)
    D = CD + T  # 518
    v.rect(0, 0, OUT_W, D, lw="contorno")
    # Apoyos bajo la tapa: laterales, fondo y frente del cajón
    for u0, u1 in ((0, T), (OUT_W - T, OUT_W)):
        v.rect(u0, 0, u1, CD, ls="--", layer="OCULTAS")
    v.rect(0, CD, OUT_W, D, ls="--", layer="OCULTAS")
    v.rect(T, 0, OUT_W - T, T, ls="--", layer="OCULTAS")
    v.text((OUT_W / 2, CD + T / 2), "apoya en el fondo", 5, ha="center", va="center")
    v.text((OUT_W / 2, T / 2), "apoya en el frente del cajón", 5, ha="center", va="center")
    v.text((T / 2, CD / 2), "apoya en el lateral del husillo", 5, ha="center", va="center", rot=90)
    v.text((OUT_W - T / 2, CD / 2), "apoya en el lateral opuesto", 5, ha="center", va="center", rot=90)
    for x in LID_HINGE_X:
        u = (OUT_W - T) - x
        v.rect(u - HINGE_L / 2, D, u + HINGE_L / 2, D + 6, lw="contorno", layer="REFERENCIA")
        v.line((u, D - 20), (u, D + 14), "eje", "-.", layer="EJES")
    u1, u2 = (OUT_W - T) - LID_HINGE_X[0], (OUT_W - T) - LID_HINGE_X[1]
    v.dim((0, D), (u1, D), "h", 10)
    v.dim((u2, D), (OUT_W, D), "h", 10)
    v.dim((u1 - HINGE_L / 2, D), (u1 + HINGE_L / 2, D), "h", 4)
    v.dim((0, 0), (OUT_W, 0), "h", -8)
    v.dim((OUT_W, 0), (OUT_W, D), "v", 8)
    v.text((OUT_W / 2, D), "canto trasero: dos bisagras ficha 63 × 50", 5.5, dy=17, ha="center", va="bottom")
    sh.text((160, 150), "Vista desde arriba, con el frente del cajón abajo.", 6)
    for i, s in enumerate((
        "Bisagras en el canto trasero: una hoja en el canto de la tapa y la otra en la",
        "cara trasera del fondo, con el eje en la junta. La tapa se levanta hacia atrás.",
        "Agujeros de las bisagras: marcar con la pieza.",
        "Sin tarugos ni cola: apoya en los laterales, el fondo y el frente del cajón",
        "(punteado), al ras del frente y de la cara trasera del fondo.",
    )):
        sh.text((160, 140 - 5 * i), s, 6)
    return sh


# 01-04 Tapa inferior -------------------------------------------------------------
def tapa_inferior():
    sh = Sheet("LI150-V3-01-04", "01-mueble", "Tapa inferior", "MDF 18 mm", "1 u", 5, "A4")
    v = View(sh, 40, 50)  # desde arriba: u = 482 - X, v = 500 - Y
    v.rect(0, 0, OUT_W, CD, lw="contorno")
    rows = []
    for u0, u1 in ((0, T), (OUT_W - T, OUT_W)):
        v.rect(u0, 0, u1, CD, ls="--", layer="REFERENCIA")
    n = 1
    for u, side in ((T / 2, "husillo"), (OUT_W - T / 2, "opuesto")):
        for y in DOWEL_Y:
            v.hole((u, CD - y), DOWEL_D, "T%d" % n, side="l" if u < OUT_W / 2 else "r")
            rows.append(("T%d" % n, u, y, "Ø8 × %s" % fmt(DOWEL_FACE), "tarugo del lateral %s" % side))
            n += 1
    n = 1
    for u in (FOOT_INSET, OUT_W - FOOT_INSET):
        for y in (FOOT_INSET, CD - FOOT_INSET):
            v.circle((u, CD - y), FOOT_D, ls="--", layer="OCULTAS")
            v.hole((u, CD - y), PILOT_D, hidden=True)
            v.text((u, CD - y), "A%d" % n, 5, dy=-5.5, ha="center", va="top")
            rows.append(("A%d" % n, u, y, "Ø%s × %s" % (fmt(PILOT_D), fmt(PILOT_FACE)),
                         "pata Ø%s × %s, cara de abajo: tornillo para madera %s"
                         % (fmt(FOOT_D), fmt(FOOT_H), FOOT_SCREW)))
            n += 1
    for i, x in enumerate(BACK_SCREW_X, start=1):
        u = (OUT_W - T) - x
        rows.append(("S%d" % i, u, None, "Ø%s × %s" % (fmt(PILOT_D), fmt(PILOT_EDGE)),
                     "tornillo del fondo %s, canto trasero" % BACK_SCREW))
        v.rect(u - PILOT_D / 2, CD - PILOT_EDGE, u + PILOT_D / 2, CD, ls="--", layer="OCULTAS")
        v.text((u, CD), "S%d" % i, 5, dy=1.5, ha="center", va="bottom")
    v.dim((0, 0), (OUT_W, 0), "h", -8)
    v.dim((OUT_W, 0), (OUT_W, CD), "v", 8)
    v.text((T / 2, 150.0), "lateral del husillo", 4.5, ha="center", va="center", rot=90, dx=-5.5)
    v.text((OUT_W - T / 2, 150.0), "lateral opuesto", 4.5, ha="center", va="center", rot=90, dx=5.5)
    v.text((OUT_W / 2, CD), "canto trasero (fondo)", 5, dy=9, ha="center", va="bottom")
    v.text((OUT_W / 2, 0), "canto delantero (puerta)", 5, dy=-14, ha="center", va="top")
    sh.text((158, 190), "Vista desde arriba, con el canto delantero abajo.", 6)
    y = table(sh, 158, 184, [(10, "c"), (20, "r"), (20, "r"), (16, "c"), (60, "l")],
              [(r[0], fmt(r[1]), "canto" if r[2] is None else fmt(r[2]), r[3], r[4]) for r in rows],
              ("Marca", "Del canto izq.", "Del c. trasero", "Agujero", "Para"), rh=4.1, size=5.0)
    for i, t_ in enumerate((
        "T: en la cara de arriba. A: en la cara de abajo.",
        "S: en el canto trasero, en el centro del espesor.",
        "Canto izquierdo: lado del lateral del husillo.",
        "Uniones y pata: LI150-V3-01-00 H2.",
    )):
        sh.text((158, y - 5 - 4.2 * i), t_, 5.5)
    return sh


# 01-05 Techo ---------------------------------------------------------------------
def techo():
    sh = Sheet("LI150-V3-01-05", "01-mueble", "Techo (divisor)", "MDF 18 mm", "1 u", 5, "A4")
    v = View(sh, 40, 50)  # desde arriba: u = 464 - X (canto del husillo a la izquierda), v = 500 - Y
    v.rect(0, 0, CW, CD, lw="contorno")
    rows = []
    u_m = CW - G.SCREW_X
    v.hole((u_m, CD - G.SCREW_Y), G.ROOF_HOLE_DIAMETER, "M", side="r")
    v.circle((u_m, CD - G.SCREW_Y), G.COUPLING_DIAMETER, ls="--", layer="REFERENCIA")
    rows.append(("M", u_m, G.SCREW_Y, "Ø%s pasante" % fmt(G.ROOF_HOLE_DIAMETER),
                 "eje del motor y acople (brida: agujeros con la pieza)"))
    for tag, (name, ((x, y), d)) in zip(("PC", "PM"), G.ROOF_PASSES.items()):
        v.hole((CW - x, CD - y), d, tag, side="r")
        rows.append((tag, CW - x, y, "Ø%s pasante" % fmt(d), "pase de %s" % name))
    for i, x in enumerate(DOWEL_FRONT_X, start=1):
        u = CW - x
        v.hole((u, T / 2), DOWEL_D, "T%d" % i, side="u")
        rows.append(("T%d" % i, u, CD - T / 2, "Ø8 × %s" % fmt(DOWEL_FACE), "tarugo del frente del cajón"))
    n = 1
    for u0, u1, side in ((0, DOWEL_EDGE, "husillo"), (CW - DOWEL_EDGE, CW, "opuesto")):
        for y in DOWEL_Y:
            v.rect(u0, CD - y - DOWEL_D / 2, u1, CD - y + DOWEL_D / 2, ls="--", layer="OCULTAS")
            v.text(((u0 + u1) / 2, CD - y), "C%d" % n, 5, dy=2.5, ha="center", va="bottom")
            rows.append(("C%d" % n, 0.0 if side == "husillo" else CW, y, "Ø8 × %s" % fmt(DOWEL_EDGE),
                         "tarugo del lateral %s, en el canto" % side))
            n += 1
    for i, x in enumerate(BACK_SCREW_X, start=1):
        u = CW - x
        v.rect(u - PILOT_D / 2, CD - PILOT_EDGE, u + PILOT_D / 2, CD, ls="--", layer="OCULTAS")
        v.text((u, CD), "S%d" % i, 5, dy=1.5, ha="center", va="bottom")
        rows.append(("S%d" % i, u, None, "Ø%s × %s" % (fmt(PILOT_D), fmt(PILOT_EDGE)),
                     "tornillo del fondo %s, en el canto trasero" % BACK_SCREW))
    v.dim((0, 0), (CW, 0), "h", -8)
    v.dim((CW, 0), (CW, CD), "v", 8)
    v.dim((0, CD), (u_m, CD), "h", 8)
    v.dim((u_m, CD), (u_m, CD - G.SCREW_Y), "v", -12)
    v.text((0, CD / 2), "canto del lateral del husillo", 5, dx=-3, ha="center", va="bottom", rot=90)
    v.text((CW, CD / 2), "canto del lateral opuesto", 5, dx=3, ha="center", va="top", rot=90)
    v.text((CW / 2, CD), "canto trasero (fondo)", 5, dy=13, ha="center", va="bottom")
    v.text((CW / 2, 0), "canto delantero", 5, dy=-14, ha="center", va="top")
    sh.text((155, 175), "Vista desde arriba (cara del cajón), con el canto delantero abajo.", 6)
    y = table(sh, 155, 168, [(10, "c"), (22, "r"), (22, "r"), (20, "c"), (56, "l")],
              [(r[0], "canto" if r[0].startswith("C") else fmt(r[1]),
                "canto" if r[2] is None else fmt(r[2]), r[3], r[4]) for r in rows],
              ("Marca", "Del c. del husillo", "Del c. trasero", "Agujero", "Para"), rh=4.2, size=5.2)
    for i, t_ in enumerate((
        "M: perforar con la plantilla del techo LI150-V3-P-05, apoyada en los cantos",
        "del husillo y trasero, antes de armar. Agujeros de la brida: con el motor.",
        "C: en los cantos laterales; S: en el canto trasero; en el centro del espesor.",
        "T: en la cara de arriba.",
    )):
        sh.text((155, y - 5 - 4.4 * i), t_, 5.5)
    return sh


# 01-06 Frente del cajón ----------------------------------------------------------
def frente_cajon():
    sh = Sheet("LI150-V3-01-06", "01-mueble", "Frente del cajón", "MDF 18 mm", "1 u", 2, "A4")
    H = G.DRAWER_HEIGHT
    v = View(sh, 30, 110)  # visto desde adelante: u = 464 - X (lado del husillo a la izquierda), v = Z - 992
    v.rect(0, 0, CW, H, lw="contorno")
    rows = []
    n = 1
    for u0, u1, side in ((0, DOWEL_EDGE, "husillo"), (CW - DOWEL_EDGE, CW, "opuesto")):
        v.rect(u0, H / 2 - DOWEL_D / 2, u1, H / 2 + DOWEL_D / 2, ls="--", layer="OCULTAS")
        v.text(((u0 + u1) / 2, H / 2), "C%d" % n, 6, dy=3, ha="center", va="bottom")
        rows.append(("C%d" % n, "canto %s" % ("izquierdo" if side == "husillo" else "derecho"), fmt(H / 2),
                     "Ø8 × %s" % fmt(DOWEL_EDGE), "tarugo del lateral %s" % side))
        n += 1
    for x in DOWEL_FRONT_X:
        u = CW - x
        v.rect(u - DOWEL_D / 2, 0, u + DOWEL_D / 2, DOWEL_EDGE, ls="--", layer="OCULTAS")
        v.text((u, DOWEL_EDGE), "C%d" % n, 6, dy=1.5, ha="center", va="bottom")
        rows.append(("C%d" % n, fmt(u), "canto inferior", "Ø8 × %s" % fmt(DOWEL_EDGE), "tarugo del techo"))
        n += 1
    v.dim((0, 0), (CW, 0), "h", -10)
    v.dim((CW, 0), (CW, H), "v", 10)
    for x in DOWEL_FRONT_X:
        v.dim((0, H), (CW - x, H), "h", 6 if x > CW / 2 else 12)
    v.dim((0, 0), (0, H / 2), "v", -8)
    v.text((CW / 2, H), "Visto desde adelante; lado del husillo a la izquierda", 7, dy=20, ha="center", bold=True)
    table(sh, 30, 82, [(10, "c"), (30, "c"), (28, "c"), (22, "c"), (50, "l")],
          rows, ("Marca", "Desde el canto izq.", "Desde abajo", "Agujero", "Para"), rh=4.6, size=6.0)
    sh.text((30, 48), "Agujeros en los cantos, en el centro del espesor. Fijo entre los laterales, sobre el techo"
            " y al ras del frente.", 6)
    sh.text((30, 43), "Sin agujeros en las caras: el cable de alimentación y la entrada de agua salen por el fondo "
            "(LI150-V3-01-07).", 6)
    return sh


# 01-07 Fondo ---------------------------------------------------------------------
def fondo():
    sh = Sheet("LI150-V3-01-07", "01-mueble", "Fondo", "MDF 18 mm", "1 u", 5, "A3")
    FH = LAT_H + T  # 1122
    v = View(sh, 60, 36)  # visto desde atrás: u = X + 18 (lateral opuesto a la izquierda), v = Z + 18
    v.rect(0, 0, OUT_W, FH, lw="contorno")
    rows = []
    v.rect(0, T, T, FH, ls="--", layer="REFERENCIA")
    v.rect(OUT_W - T, T, OUT_W, FH, ls="--", layer="REFERENCIA")
    v.rect(0, 0, OUT_W, T, ls="--", layer="REFERENCIA")
    v.rect(T, CH + T, OUT_W - T, CH + 2 * T, ls="--", layer="REFERENCIA")
    v.text((T / 2, FH / 2), "lateral opuesto", 4.5, dx=-4.5, ha="center", va="center", rot=90)
    v.text((OUT_W - T / 2, FH / 2), "lateral del husillo", 4.5, dx=4.5, ha="center", va="center", rot=90)
    v.text((175.0, T / 2), "tapa inferior", 4.5, ha="center", va="center")
    v.text((175.0, CH + 1.5 * T), "techo", 4.5, ha="center", va="center")
    n = 1
    hole = "Ø%s, av. Ø%s × %s°" % (fmt(BACK_SCREW_HOLE), fmt(BACK_CSK_D), fmt(BACK_CSK_ANGLE))
    for u, side in ((T / 2, "opuesto"), (OUT_W - T / 2, "del husillo")):
        for z in BACK_SCREW_Z:
            v.hole((u, z + T), BACK_SCREW_HOLE, "S%d" % n, side="r" if u < OUT_W / 2 else "l", size=4.5)
            rows.append(("S%d" % n, u, z + T, hole, "tornillo al canto del lateral %s" % side))
            n += 1
    for x in BACK_SCREW_X:
        u = x + T
        v.hole((u, T / 2), BACK_SCREW_HOLE, "S%d" % n, side="u", size=4.5, dy=1.0)
        rows.append(("S%d" % n, u, T / 2, hole, "tornillo al canto de la tapa inferior"))
        n += 1
    for x in BACK_SCREW_X:
        u = x + T
        v.hole((u, ROOF_MID + T), BACK_SCREW_HOLE, "S%d" % n, side="d", size=4.5, dy=-1.0)
        rows.append(("S%d" % n, u, ROOF_MID + T, hole, "tornillo al canto del techo"))
        n += 1
    for name, ((x, z), d) in G.BACK_PASSES.items():
        tag = BACK_PASS_TAGS[name]
        v.hole((x + T, z + T), d, tag, side="l" if tag == "PA" else "r", size=4.5)
        rows.append((tag, x + T, z + T, "Ø%s pasante" % fmt(d), "pase: %s" % name))
    v.dim((0, 0), (OUT_W, 0), "h", -9)
    v.dim((OUT_W, 0), (OUT_W, FH), "v", 10)
    v.dim((OUT_W, 0), (OUT_W, CH + T), "v", 17)
    v.dim((OUT_W, CH + 2 * T), (OUT_W, FH), "v", 17)
    sh.text((v.P(OUT_W / 2, FH)[0], v.P(0, FH)[1] + 7), "Visto desde atrás", 8, ha="center", bold=True)
    ytop = table(sh, 190, 280, [(12, "c"), (26, "r"), (26, "r"), (36, "c"), (80, "l")],
                 [(r[0], fmt(r[1]), fmt(r[2]), r[3], r[4]) for r in rows],
                 ("Marca", "Del canto izq.", "Del canto inf.", "Agujero", "Para"), rh=4.3, size=6.0)
    for i, t_ in enumerate((
        "Coordenadas vistas desde atrás: canto izquierdo = lado del lateral opuesto.",
        "S: tornillo para madera %s, cabeza fresada; avellanado del lado de atrás." % BACK_SCREW,
        "Pre-agujero Ø%s × %s en el canto de la otra placa (LI150-V3-01-01, 01-02, 01-04 y 01-05)."
        % (fmt(PILOT_D), fmt(PILOT_EDGE)),
        "Se atornilla por detrás de los laterales, la tapa inferior y el techo, al ras de los laterales arriba.",
        "Pases PA y PE: cable de alimentación y manguera de entrada de agua; DG: desagote. Detalle de unión: "
        "LI150-V3-01-00 H2.",
    )):
        sh.text((190, ytop - 5 - 4.5 * i), t_, 5.5)
    return sh


# 01-00 Conjunto mueble ----------------------------------------------------------
# Lista de partes del conjunto mueble: la misma en LI150-V3-01-00 y en su hoja H3
MUEBLE_PARTS_COLS = [(10, "c"), (50, "l"), (30, "l"), (11, "c"), (54, "l")]
MUEBLE_PARTS_HEAD = ("Pos.", "Pieza", "Plano", "Cant.", "Medida")


def mueble_parts():
    return [
        (1, "Lateral del husillo", "LI150-V3-01-01", 1, "MDF 18, 1104 × 500"),
        (2, "Lateral opuesto", "LI150-V3-01-02", 1, "MDF 18, 1104 × 500"),
        (3, "Tapa superior", "LI150-V3-01-03", 1, "MDF 18, 500 × 518"),
        (4, "Tapa inferior", "LI150-V3-01-04", 1, "MDF 18, 500 × 500"),
        (5, "Techo (divisor)", "LI150-V3-01-05", 1, "MDF 18, 464 × 500"),
        (6, "Frente del cajón", "LI150-V3-01-06", 1, "MDF 18, 464 × 112"),
        (7, "Fondo", "LI150-V3-01-07", 1, "MDF 18, 500 × 1122"),
        (8, "Conjunto puerta", "LI150-V3-02-00", 1, "MDF 18, 500 × 1010"),
        (9, "Tarugo", "comercial", 16, "Ø8 × 40"),
        (10, "Tornillo para madera", "comercial", 18, "%s, cabeza fresada" % BACK_SCREW),
        (11, "Bisagra ficha (tapa superior)", "comercial", 2, "63 × 50"),
        (12, "Pata de goma", "comercial", 4, "Ø40 × 20, tornillo para madera %s" % FOOT_SCREW),
        (13, "Perfil U de los cantos", "LI150-V3-01-08", 3, "chapa galv. 0,5; 1104 (2) y 500 (1)"),
    ]


def conjunto_mueble():
    sh = Sheet("LI150-V3-01-00", "01-mueble", "Conjunto mueble", "MDF 18 mm", "1 u", 10, "A3")
    # Frente sin puerta: u = 482 - X (lateral del husillo a la izquierda), v = Z + 18
    oy = 75.0
    f = View(sh, 40, oy)
    TOT = LAT_H + 2 * T  # 1140
    boards = [(0, T, T, LAT_H + T), (OUT_W - T, OUT_W, T, LAT_H + T), (0, OUT_W, 0, T),
              (T, OUT_W - T, CH + T, CH + 2 * T), (T, OUT_W - T, CH + 2 * T, LAT_H + T), (0, OUT_W, LAT_H + T, TOT)]
    for b in boards:
        f.rect(b[0], b[2], b[1], b[3], lw="contorno")
    for u in (FOOT_INSET, OUT_W - FOOT_INSET):  # patas
        f.rect(u - FOOT_D / 2, -FOOT_H, u + FOOT_D / 2, 0, lw="contorno")
    # Tarugos (ocultos): laterales con la tapa inferior, el techo y el frente del cajón; frente del cajón con el techo
    for u in (T / 2, OUT_W - T / 2):
        f.rect(u - DOWEL_D / 2, T - DOWEL_FACE, u + DOWEL_D / 2, T + DOWEL_EDGE, ls="--", layer="OCULTAS")
    for u0, s in ((T, 1), (OUT_W - T, -1)):
        for vv in (ROOF_MID + T, DOWEL_FRONT[1] + T):
            a, b = u0 - s * DOWEL_FACE, u0 + s * DOWEL_EDGE
            f.rect(min(a, b), vv - DOWEL_D / 2, max(a, b), vv + DOWEL_D / 2, ls="--", layer="OCULTAS")
    for x in DOWEL_FRONT_X:
        u = OUT_W - T - x
        f.rect(u - DOWEL_D / 2, G.ROOF_TOP_Z + T - DOWEL_FACE, u + DOWEL_D / 2, G.ROOF_TOP_Z + T + DOWEL_EDGE,
               ls="--", layer="OCULTAS")
    f.line((OUT_W / 2, -150), (OUT_W / 2, TOT + 60), "eje", "-.", layer="EJES")
    for v_ in (-150, TOT + 60):
        f.text((OUT_W / 2, v_), "A", 7, dx=2.0, ha="left", va="center", bold=True)
    f.dim((0, 0), (OUT_W, 0), "h", -8)
    f.dim((T, CH / 2), (OUT_W - T, CH / 2), "h", 0.01)
    f.dim((0, 0), (0, TOT), "v", -8)
    f.dim((0, -FOOT_H), (0, 0), "v", -8)
    f.dim((OUT_W, T), (OUT_W, CH + T), "v", 8)
    f.dim((OUT_W, CH + 2 * T), (OUT_W, LAT_H + T), "v", 8)
    sh.text((f.P(OUT_W / 2, 0)[0], f.P(0, TOT)[1] + 9), "Frente, sin puerta", 8, ha="center", bold=True)
    fl, fr = f.P(0, 0)[0] - 18, f.P(OUT_W, 0)[0] + 20  # columnas de globos del frente (y de la planta)
    balloons = [(1, f.P(T / 2, 700), fl), (9, f.P(T / 2, T + DOWEL_EDGE / 2), fl),
                (2, f.P(OUT_W - T / 2, 700), fr), (3, f.P(OUT_W * 0.75, TOT - T / 2), fr),
                (4, f.P(OUT_W * 0.8, T / 2), fr), (5, f.P(OUT_W * 0.8, CH + 1.5 * T), fr),
                (6, f.P(OUT_W * 0.65, LAT_H - 40), fr), (12, f.P(OUT_W - FOOT_INSET, -FOOT_H / 2), fr)]
    # Planta (tapa superior y bisagras): u = 482 - X, v = 500 - Y (frente abajo)
    D = CD + T
    p = View(sh, 40, oy + TOT / 10 + 17)
    p.rect(0, 0, OUT_W, D, lw="contorno")
    for x in LID_HINGE_X:
        u = (OUT_W - T) - x
        p.rect(u - HINGE_L / 2, D, u + HINGE_L / 2, D + 6, lw="contorno", layer="REFERENCIA")
        p.line((u, D - 30), (u, D + 25), "eje", "-.", layer="EJES")
    u1, u2 = (OUT_W - T) - LID_HINGE_X[0], (OUT_W - T) - LID_HINGE_X[1]
    p.dim((0, D), (u1, D), "h", 7)
    p.dim((u2, D), (OUT_W, D), "h", 7)
    p.dim((OUT_W, 0), (OUT_W, D), "v", 8)
    p.text((OUT_W / 2, D / 2), "tapa superior", 6, ha="center", va="center")
    sh.text((p.P(0, 0)[0] - 3, p.P(0, D / 2)[1]), "Planta", 8, ha="right", va="center", bold=True)
    balloons.append((11, p.P(u2, D + 3), fr))
    # Corte A-A: u = 518 - Y (puerta a la izquierda, fondo a la derecha), v = Z + 18
    c = View(sh, 150, oy)
    cut = [(T, CD + T, 0, T),  # tapa inferior
           (T, CD + T, CH + T, CH + 2 * T),  # techo
           (T, 2 * T, CH + 2 * T, LAT_H + T),  # frente del cajón
           (T, CD + 2 * T, LAT_H + T, TOT),  # tapa superior
           (CD + T, CD + 2 * T, 0, LAT_H + T),  # fondo
           (0, T, 0, DOOR_H)]  # puerta
    for b in cut:
        c.fill_rect(b[0], b[2], b[1], b[3])
        c.rect(b[0], b[2], b[1], b[3], lw="contorno")
    c.rect(T, T, CD + T, LAT_H + T, layer="CONTORNO")  # lateral, detrás del corte
    for y in (FOOT_INSET, CD - FOOT_INSET):
        u = CD + T - y
        c.rect(u - FOOT_D / 2, -FOOT_H, u + FOOT_D / 2, 0, lw="contorno")
    for vv in (T / 2, ROOF_MID + T):  # tornillos del fondo en el plano del corte (X = 232)
        c.line((CD + 2 * T, vv), (CD + 2 * T - BACK_SCREW_L, vv), "contorno")
    c.dim((0, 0), (CD + 2 * T, 0), "h", -8)
    c.dim((T, CH / 2), (CD + T, CH / 2), "h", 0.01)
    c.dim((2 * T, LAT_H - 30), (CD + T, LAT_H - 30), "h", 0.01)
    c.dim((0, 0), (0, DOOR_H), "v", -8)
    c.dim((CD + 2 * T, 0), (CD + 2 * T, LAT_H + T), "v", 8)
    c.dim((CD + 2 * T, 0), (CD + 2 * T, TOT), "v", 15)
    c.dim((T, TOT), (CD + 2 * T, TOT), "h", 6)
    sh.text((c.P(CD / 2, 0)[0], c.P(0, TOT)[1] + 12), "Corte A-A", 8, ha="center", bold=True)
    cl, cr = c.P(0, 0)[0] - 18, c.P(CD + 2 * T, 0)[0] + 26  # columnas de globos del corte
    balloons += [(8, c.P(T / 2, 400), cl), (6, c.P(1.5 * T, LAT_H - 20), cl), (13, c.P(T + 0.3, T / 2), cl),
                 (7, c.P(CD + 1.5 * T, 600), cr), (3, c.P(CD, TOT - T / 2), cr), (5, c.P(CD * 0.7, CH + 1.5 * T), cr),
                 (4, c.P(CD * 0.7, T / 2), cr), (10, c.P(CD + 2 * T - 25, T / 2), cr)]
    balloon_columns(sh, balloons)
    parts = mueble_parts()
    y = table(sh, 245, 282, MUEBLE_PARTS_COLS, parts, MUEBLE_PARTS_HEAD, rh=4.4, size=6.0)
    joints = [
        ("Laterales y tapa inferior", "tarugos a 50, 250 y 450 del fondo", 6),
        ("Laterales y techo", "tarugos a 50, 250 y 450 del fondo", 6),
        ("Laterales y frente del cajón", "un tarugo por lado, a media altura", 2),
        ("Frente del cajón y techo", "tarugos a 116 de cada lateral", 2),
        ("Fondo", "tornillos desde atrás a laterales, tapa inferior y techo", 18),
        ("Tapa superior y fondo", "bisagras atrás, a 80 de cada costado", 2),
        ("Patas", "bajo la tapa inferior, a 40 de los cantos", 4),
    ]
    sh.text((245, y - 6), "Uniones (detalles en LI150-V3-01-00 H2)", 7, bold=True)
    y = table(sh, 245, y - 8, [(48, "l"), (95, "l"), (12, "c")], joints, ("Unión", "Fijación", "Cant."),
              rh=4.4, size=6.0)
    sh.text((245, y - 6), "Orden de armado (despiece en LI150-V3-01-00 H3)", 7, bold=True)
    for i, s in enumerate((
        "1. Perforar cada placa según su plano; el agujero del motor, con la plantilla del techo.",
        "2. Laterales sobre la tapa inferior, con tarugos, al ras de sus cantos.",
        "3. Techo entre los laterales: su cara de arriba a 112 del borde superior; la cámara queda de 974.",
        "4. Frente del cajón entre los laterales, sobre el techo y al ras del frente.",
        "5. Fondo atornillado por detrás, al ras de los laterales arriba.",
        "6. Tapa superior al ras del frente y del fondo, con sus dos bisagras al fondo.",
        "7. Patas, perfiles U de los cantos (LI150-V3-01-08), conjunto puerta (LI150-V3-02-00) y burlete.",
    )):
        sh.text((245, y - 11 - 4.6 * i), s, 6)
    sh.text((245, y - 11 - 4.6 * 7 - 2), "Cajón: 464 × 482 × 112 sobre el techo; aloja el tablero, el motor y la caja"
            " de bomba (LI150-V3-07-00).", 6)
    return sh


def conjunto_mueble_detalles():
    """01-00 H2: uniones a 1:1 (tarugo cara-canto, tornillo del fondo y pata)."""
    sh = Sheet("LI150-V3-01-00", "01-mueble", "Conjunto mueble: uniones", "—", "—", 1, "A3", sheet="H2")
    # A. Tarugo cara-canto: lateral (vertical) sobre la tapa inferior (horizontal), corte por el tarugo
    a = View(sh, 40, 150)  # u: hacia adentro de la cámara desde la cara exterior del lateral; v: Z (0 = cara de arriba de la tapa)
    W = 90.0
    a.fill_rect(0, -T, W, 0)
    a.rect(0, -T, W, 0, lw="contorno")
    a.fill_rect(0, 0, T, 85)
    a.rect(0, 0, T, 85, lw="contorno")
    a.breakline((W, -T), (W, 0))
    a.breakline((0, 85), (T, 85))
    c = T / 2
    a.rect(c - DOWEL_D / 2, -DOWEL_FACE, c + DOWEL_D / 2, DOWEL_EDGE, lw="fina", layer="OCULTAS")  # agujeros
    gap = (DOWEL_FACE + DOWEL_EDGE - DOWEL_L) / 2
    a.rect(c - DOWEL_D / 2 + 0.3, -DOWEL_FACE + gap, c + DOWEL_D / 2 - 0.3, DOWEL_EDGE - gap, lw="contorno")
    a.line((c, -DOWEL_FACE - 5), (c, DOWEL_EDGE + 5), "eje", "-.", layer="EJES")
    a.dim((c, 0), (c, DOWEL_EDGE), "v", 18, size=7)
    a.dim((c, -DOWEL_FACE), (c, 0), "v", 18, size=7)
    a.dim((0, DOWEL_EDGE + 8), (c, DOWEL_EDGE + 8), "h", 6, size=7)
    a.dim((0, 50), (T, 50), "h", 0.01, size=7)
    a.dim((W, -T), (W, 0), "v", 8, size=7)
    a.text((c + DOWEL_D / 2, DOWEL_EDGE - 6), "Ø%s" % fmt(DOWEL_D), 7, dx=13, ha="left", va="center")
    a.text((T, 65), "lateral (canto)", 7, dx=3, ha="left")
    a.text((60, -T / 2), "tapa inferior (cara)", 7, ha="center", va="center")
    sh.text((40, 255), "A. Tarugo cara-canto", 8, bold=True)
    for i, s in enumerate((
        "Tarugo Ø%s × %s con cola: Ø%s × %s en la cara y Ø%s × %s en el canto," % (
            fmt(DOWEL_D), fmt(DOWEL_L), fmt(DOWEL_D), fmt(DOWEL_FACE), fmt(DOWEL_D), fmt(DOWEL_EDGE)),
        "en el centro del espesor. Igual en laterales con techo y frente del cajón,",
        "y frente del cajón con techo.",
    )):
        sh.text((40, 248 - 4.6 * i), s, 6.5)
    # B. Tornillo del fondo: corte horizontal por el tornillo, fondo y canto trasero del lateral
    b = View(sh, 190, 150)  # u: Y desde la cara de atrás del fondo hacia adelante; v: X desde la cara exterior del lateral
    b.fill_rect(0, -40, T, 60)
    b.rect(0, -40, T, 60, lw="contorno")
    b.fill_rect(T, 0, 95, T)
    b.rect(T, 0, 95, T, lw="contorno")
    b.breakline((0, -40), (T, -40))
    b.breakline((0, 60), (T, 60))
    b.breakline((95, 0), (95, T))
    sc = T / 2
    k = math.tan(math.radians(BACK_CSK_ANGLE / 2))
    csk = (BACK_CSK_D - BACK_SCREW_HOLE) / 2 / k  # profundidad del avellanado
    hole = [(0, sc - BACK_CSK_D / 2), (csk, sc - BACK_SCREW_HOLE / 2), (T, sc - BACK_SCREW_HOLE / 2),
            (T, sc + BACK_SCREW_HOLE / 2), (csk, sc + BACK_SCREW_HOLE / 2), (0, sc + BACK_CSK_D / 2)]
    b.poly(hole, closed=False, lw="fina", layer="AGUJEROS")
    b.rect(T, sc - PILOT_D / 2, T + PILOT_EDGE, sc + PILOT_D / 2, ls="--", layer="OCULTAS")
    head = 8.0 / 2
    screw = [(0, sc - head), (head - 2.0, sc - 2.0), (BACK_SCREW_L - 3, sc - 2.0), (BACK_SCREW_L, sc),
             (BACK_SCREW_L - 3, sc + 2.0), (head - 2.0, sc + 2.0), (0, sc + head)]
    b.poly(screw, lw="contorno")
    b.line((-5, sc), (BACK_SCREW_L + 8, sc), "eje", "-.", layer="EJES")
    b.dim((0, sc + head), (BACK_SCREW_L, sc + head), "h", 14, text="%s" % fmt(BACK_SCREW_L), size=7)
    b.dim((T, sc - PILOT_D / 2), (T + PILOT_EDGE, sc - PILOT_D / 2), "h", -12, size=7)
    b.dim((0, -40), (T, -40), "h", -6, size=7)
    b.dim((95, 0), (95, T), "v", 6, size=7)
    b.text((0, sc + BACK_CSK_D / 2), "avellanado Ø%s × %s°" % (fmt(BACK_CSK_D), fmt(BACK_CSK_ANGLE)), 7,
           dx=-2, dy=8, ha="right")
    b.text((0, sc - BACK_CSK_D / 2), "Ø%s pasante" % fmt(BACK_SCREW_HOLE), 7, dx=-2, dy=-8, ha="right", va="top")
    b.text((T + PILOT_EDGE / 2, -14), "pre-agujero Ø%s × %s" % (fmt(PILOT_D), fmt(PILOT_EDGE)), 7, ha="center",
           va="top")
    b.text((T / 2, 40), "fondo", 7, ha="center", va="center", rot=90)
    b.text((70, T / 2), "lateral (canto trasero)", 7, ha="center", va="center")
    sh.text((150, 255), "B. Tornillo del fondo", 8, bold=True)
    for i, s in enumerate((
        "Tornillo para madera %s, cabeza fresada, desde atrás." % BACK_SCREW,
        "Fondo: Ø%s pasante, avellanado Ø%s × %s°." % (fmt(BACK_SCREW_HOLE), fmt(BACK_CSK_D), fmt(BACK_CSK_ANGLE)),
        "Canto del lateral, de la tapa inferior o del techo: pre-agujero Ø%s × %s." % (fmt(PILOT_D),
                                                                                      fmt(PILOT_EDGE)),
    )):
        sh.text((150, 248 - 4.6 * i), s, 6.5)
    # C. Pata de goma bajo la tapa inferior
    p = View(sh, 300, 150)  # u: desde el canto de la tapa; v: Z (0 = cara de abajo de la tapa)
    p.fill_rect(0, 0, 90, T)
    p.rect(0, 0, 90, T, lw="contorno")
    p.breakline((90, 0), (90, T))
    cu = FOOT_INSET
    p.rect(cu - FOOT_D / 2, -FOOT_H, cu + FOOT_D / 2, 0, lw="contorno")
    p.rect(cu - PILOT_D / 2, 0, cu + PILOT_D / 2, PILOT_FACE, ls="--", layer="OCULTAS")
    p.line((cu, -FOOT_H - 5), (cu, T + 5), "eje", "-.", layer="EJES")
    p.dim((0, T), (cu, T), "h", 8, size=7)
    p.dim((cu - FOOT_D / 2, -FOOT_H), (cu + FOOT_D / 2, -FOOT_H), "h", -6, text="Ø%s" % fmt(FOOT_D), size=7)
    p.dim((cu + FOOT_D / 2, -FOOT_H), (cu + FOOT_D / 2, 0), "v", 8, size=7)
    p.dim((90, 0), (90, T), "v", 8, size=7)
    p.text((65, T / 2), "tapa inferior", 7, ha="center", va="center")
    p.text((cu, -FOOT_H / 2), "pata", 7, ha="center", va="center")
    sh.text((285, 255), "C. Pata", 8, bold=True)
    for i, s in enumerate((
        "Pata de goma Ø%s × %s, centro a %s de los cantos." % (fmt(FOOT_D), fmt(FOOT_H), fmt(FOOT_INSET)),
        "Tornillo para madera %s por la arandela de la pata;" % FOOT_SCREW,
        "pre-agujero Ø%s × %s en la cara de abajo." % (fmt(PILOT_D), fmt(PILOT_FACE)),
    )):
        sh.text((285, 248 - 4.6 * i), s, 6.5)
    return sh


# Dibujo isométrico con líneas ocultas eliminadas (cajas alineadas a los ejes) -------------
ISO_R = (-1 / math.sqrt(2), -1 / math.sqrt(2), 0.0)  # derecha del papel
ISO_U = (1 / math.sqrt(6), -1 / math.sqrt(6), 2 / math.sqrt(6))  # arriba del papel
ISO_D = (-1 / math.sqrt(3), 1 / math.sqrt(3), 1 / math.sqrt(3))  # hacia el observador: frente, lateral opuesto y arriba
ISO_K = math.sqrt(3 / 2)  # dibujo isométrico: largos reales sobre los ejes


def iso_xy(p):
    return (ISO_K * sum(a * b for a, b in zip(p, ISO_R)), ISO_K * sum(a * b for a, b in zip(p, ISO_U)))


def iso_visible(boxes, eps=1e-6):
    """Aristas visibles de cajas (x0, x1, y0, y1, z0, z1) en el isométrico: lista de segmentos 2D."""
    dot = lambda a, b: sum(x * y for x, y in zip(a, b))  # noqa: E731
    faces = []  # (índice de caja, normal, c, polígono 2D)
    for bi, (x0, x1, y0, y1, z0, z1) in enumerate(boxes):
        for axis in range(3):
            for s, val in ((-1, (x0, y0, z0)[axis]), (1, (x1, y1, z1)[axis])):
                n = [0.0, 0.0, 0.0]
                n[axis] = float(s)
                if dot(n, ISO_D) <= 0:
                    continue
                lo, hi = [x0, y0, z0], [x1, y1, z1]
                a1, a2 = [i for i in range(3) if i != axis]
                quad = []
                for u_, w_ in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    q = [0.0, 0.0, 0.0]
                    q[axis] = val
                    q[a1] = (lo, hi)[u_][a1]
                    q[a2] = (lo, hi)[w_][a2]
                    quad.append(q)
                faces.append((bi, n, s * val, [iso_xy(q) for q in quad]))
    segs = []
    for bi, (x0, x1, y0, y1, z0, z1) in enumerate(boxes):
        corners = {(i, j, k): (x0 if i else x1, y0 if j else y1, z0 if k else z1)
                   for i in (0, 1) for j in (0, 1) for k in (0, 1)}
        for key, p0 in corners.items():
            for axis in range(3):
                if key[axis] == 1:
                    continue
                k2 = list(key)
                k2[axis] = 1
                p1 = corners[tuple(k2)]
                # caras de la propia caja que comparten la arista
                own = 0
                for a in range(3):
                    if a == axis:
                        continue
                    n = [0.0, 0.0, 0.0]
                    n[a] = -1.0 if key[a] else 1.0  # key 1 -> lado mínimo
                    if dot(n, ISO_D) > 0:
                        own += 1
                if own == 0:
                    continue
                s0, s1 = iso_xy(p0), iso_xy(p1)
                d0, d1 = dot(p0, ISO_D), dot(p1, ISO_D)
                hidden = []
                for fb, n, cval, poly in faces:
                    if fb == bi:
                        continue
                    # recorte del segmento 2D con el polígono convexo (Cyrus-Beck)
                    t0, t1 = 0.0, 1.0
                    dx, dy = s1[0] - s0[0], s1[1] - s0[1]
                    area = sum(poly[i][0] * poly[(i + 1) % 4][1] - poly[(i + 1) % 4][0] * poly[i][1] for i in range(4))
                    sgn = 1 if area > 0 else -1
                    ok = True
                    for i in range(4):
                        a_, b_ = poly[i], poly[(i + 1) % 4]
                        ex, ey = b_[0] - a_[0], b_[1] - a_[1]
                        nx, ny = sgn * ey, -sgn * ex  # normal hacia afuera
                        num = nx * (s0[0] - a_[0]) + ny * (s0[1] - a_[1])
                        den = nx * dx + ny * dy
                        if abs(den) < 1e-12:
                            if num > -eps:
                                ok = False
                                break
                            continue
                        t = -num / den
                        if den < 0:
                            t0 = max(t0, t)
                        else:
                            t1 = min(t1, t)
                    if not ok or t1 - t0 < 1e-9:
                        continue
                    # profundidad de la cara en cada punto del tramo (afín en t)
                    nd = dot(n, ISO_D)

                    def face_depth(t):
                        sx = (s0[0] + t * dx) / ISO_K
                        sy = (s0[1] + t * dy) / ISO_K
                        return (cval - sx * dot(n, ISO_R) - sy * dot(n, ISO_U)) / nd

                    g0 = face_depth(t0) - (d0 + t0 * (d1 - d0))
                    g1 = face_depth(t1) - (d0 + t1 * (d1 - d0))
                    if g0 > eps and g1 > eps:
                        hidden.append((t0, t1))
                    elif g0 > eps or g1 > eps:
                        tm = t0 + (t1 - t0) * g0 / (g0 - g1)
                        hidden.append((t0, tm) if g0 > eps else (tm, t1))
                hidden.sort()
                t = 0.0
                for h0, h1 in hidden:
                    if h0 > t + 1e-6:
                        segs.append(((s0[0] + t * (s1[0] - s0[0]), s0[1] + t * (s1[1] - s0[1])),
                                     (s0[0] + h0 * (s1[0] - s0[0]), s0[1] + h0 * (s1[1] - s0[1]))))
                    t = max(t, h1)
                if t < 1 - 1e-6:
                    segs.append(((s0[0] + t * (s1[0] - s0[0]), s0[1] + t * (s1[1] - s0[1])), s1))
    return segs


def furniture_boxes():
    """Placas del mueble del CAD (make_furniture), como cajas (x0, x1, y0, y1, z0, z1)."""
    w, d, h, t = CW, CD, CH, T
    return {
        "Lateral opuesto": (-t, 0, 0, d, 0, G.LID_Z),
        "Lateral del husillo": (w, w + t, 0, d, 0, G.LID_Z),
        "Tapa inferior": (-t, w + t, 0, d, -t, 0),
        "Techo (divisor)": (0, w, 0, d, h, h + t),
        "Frente del cajón": (0, w, d - t, d, G.ROOF_TOP_Z, G.LID_Z),
        "Tapa superior": (-t, w + t, -t, d, G.LID_Z, G.LID_Z + t),
        "Fondo": (-t, w + t, -t, 0, -t, G.LID_Z),
        "Puerta": (-t, w + t, d, d + t, -t, G.ROOF_TOP_Z),
    }


def conjunto_mueble_iso():
    """01-00 H3: despiece isométrico del mueble, con los números de posición del conjunto."""
    sh = Sheet("LI150-V3-01-00", "01-mueble", "Conjunto mueble: despiece", "MDF 18 mm", "1 u", 10, "A3",
               sheet="H3")
    shift = {"Lateral opuesto": (-160, 0, 0), "Lateral del husillo": (160, 0, 0), "Tapa inferior": (0, 0, -150),
             "Techo (divisor)": (0, 0, 0), "Frente del cajón": (0, 150, 60), "Tapa superior": (0, 0, 220),
             "Fondo": (0, -200, 0), "Puerta": (0, 260, 0)}
    pos = {"Lateral del husillo": 1, "Lateral opuesto": 2, "Tapa superior": 3, "Tapa inferior": 4,
           "Techo (divisor)": 5, "Frente del cajón": 6, "Fondo": 7, "Puerta": 8}
    boxes, names = [], []
    for name, b in furniture_boxes().items():
        dx, dy_, dz = shift[name]
        boxes.append((b[0] + dx, b[1] + dx, b[2] + dy_, b[3] + dy_, b[4] + dz, b[5] + dz))
        names.append(name)
    segs = iso_visible(boxes)
    xs = [p[0] for s in segs for p in s]
    ys = [p[1] for s in segs for p in s]
    k = 1 / sh.scale
    ox = 30 - min(xs) * k + (250 - (max(xs) - min(xs)) * k) / 2
    oy = 25 - min(ys) * k
    P = lambda p: (ox + p[0] * k, oy + p[1] * k)  # noqa: E731
    for a, b in segs:
        sh.line(P(a), P(b), "contorno")
    # Globos: punto en el centro de la cara visible más grande de cada placa; globos en una columna a cada
    # lado del dibujo
    x0, x1 = ox + min(xs) * k, ox + max(xs) * k
    items = []
    for name, b in zip(names, boxes):
        best = None
        for axis in range(3):
            for s in (-1, 1):
                if s * ISO_D[axis] <= 0:
                    continue
                dims = [b[1] - b[0], b[3] - b[2], b[5] - b[4]]
                area = dims[(axis + 1) % 3] * dims[(axis + 2) % 3] * abs(ISO_D[axis])
                c = [(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2]
                c[axis] = (b[0], b[2], b[4])[axis] if s < 0 else (b[1], b[3], b[5])[axis]
                if best is None or area > best[0]:
                    best = (area, c)
        q = P(iso_xy(best[1]))
        items.append((pos[name], q, x0 - 12 if q[0] < (x0 + x1) / 2 else x1 + 12))
    balloon_columns(sh, items, gap=10.0)
    y = table(sh, 250, 282, MUEBLE_PARTS_COLS, mueble_parts(), MUEBLE_PARTS_HEAD, rh=4.4, size=6.0)
    sh.text((250, y - 9), "Despiece isométrico del mueble", 8, bold=True)
    for i, t_ in enumerate((
        "Visto desde el frente, del lado del lateral opuesto.",
        "Lista de partes y posiciones como en LI150-V3-01-00.",
        "Largos reales sobre los ejes a 1:10.",
    )):
        sh.text((250, y - 16 - 4.6 * i), t_, 6.5)
    return sh


# 02-00 y 02-01 Puerta ---------------------------------------------------------
def door_marks(v, u0=0.0):
    """Bisagras a la izquierda (lado del husillo) y cierre a la derecha, en una vista de frente."""
    for vv in (DOOR_HINGE_FROM_END, DOOR_H - DOOR_HINGE_FROM_END):
        v.rect(u0 - 4, vv - HINGE_L / 2, u0, vv + HINGE_L / 2, lw="contorno", layer="REFERENCIA")
        v.line((u0 - 12, vv), (u0 + 40, vv), "eje", "-.", layer="EJES")
    v.rect(u0 + OUT_W, LATCH_FROM_BOTTOM - 20, u0 + OUT_W + 10, LATCH_FROM_BOTTOM + 20, lw="contorno",
           layer="REFERENCIA")
    v.line((u0 + OUT_W - 40, LATCH_FROM_BOTTOM), (u0 + OUT_W + 18, LATCH_FROM_BOTTOM), "eje", "-.", layer="EJES")


def conjunto_puerta():
    sh = Sheet("LI150-V3-02-00", "02-puerta", "Conjunto puerta", "MDF 18 mm", "1 u", 10, "A4")
    TOT = LAT_H + 2 * T
    f = View(sh, 40, 40)  # de frente, puerta cerrada: u = 482 - X, v = Z + 18
    f.rect(0, 0, OUT_W, DOOR_H, lw="contorno")
    f.rect(0, DOOR_H, T, LAT_H + T, lw="contorno")
    f.rect(OUT_W - T, DOOR_H, OUT_W, LAT_H + T, lw="contorno")
    f.rect(T, DOOR_H, OUT_W - T, LAT_H + T, lw="contorno")
    f.rect(0, LAT_H + T, OUT_W, TOT, lw="contorno")
    door_marks(f)
    f.dim((0, 0), (OUT_W, 0), "h", -8)
    f.dim((OUT_W, 0), (OUT_W, DOOR_H), "v", 12)
    f.dim((0, 0), (0, DOOR_HINGE_FROM_END), "v", -8)
    f.dim((0, DOOR_H - DOOR_HINGE_FROM_END), (0, DOOR_H), "v", -8)
    f.dim((OUT_W, 0), (OUT_W, LATCH_FROM_BOTTOM), "v", 19)
    sh.text((f.P(OUT_W / 2, 0)[0], f.P(0, TOT)[1] + 8), "Frente, puerta cerrada", 7.5, ha="center", bold=True)
    fl, fr = f.P(0, 0)[0] - 18, f.P(OUT_W, 0)[0] + 27  # columnas de globos del frente
    balloons = [(2, f.P(-2, DOOR_H - DOOR_HINGE_FROM_END), fl), (2, f.P(-2, DOOR_HINGE_FROM_END), fl),
                (1, f.P(OUT_W * 0.5, 600), fr), (3, f.P(OUT_W + 5, LATCH_FROM_BOTTOM + 10), fr)]
    # Marco de la cámara sin puerta, con el burlete
    m = View(sh, 125, 40)
    m.rect(0, 0, OUT_W, TOT, lw="contorno")
    m.rect(T, T, OUT_W - T, CH + T, lw="contorno")
    for b in ((0, T, T, CH + T), (OUT_W - T, OUT_W, T, CH + T), (T, OUT_W - T, 0, T), (T, OUT_W - T, CH + T, CH + 2 * T)):
        m.fill_rect(b[0], b[2], b[1], b[3], (0.55, 0.55, 0.55))
    m.rect(T, CH + 2 * T, OUT_W - T, LAT_H + T, lw="fina")
    m.dim((T, T), (OUT_W - T, T), "h", 0.01)
    m.dim((OUT_W, T), (OUT_W, CH + T), "v", 8)
    sh.text((m.P(OUT_W / 2, 0)[0], m.P(0, TOT)[1] + 8), "Marco sin puerta: burlete (gris)", 7.5, ha="center",
            bold=True)
    balloons.append((4, m.P(OUT_W - T / 2, 600), m.P(OUT_W, 0)[0] + 16))
    # Textos de las cotas de 1010 y del cierre, a la derecha de la puerta: los globos no los pisan
    texts = [f.P(0, DOOR_H / 2)[1], f.P(0, LATCH_FROM_BOTTOM / 2)[1]]
    balloon_columns(sh, balloons, avoid={fr: texts}, knees={fr: f.P(OUT_W, 0)[0] + 2})
    parts = [
        (1, "Placa puerta", "LI150-V3-02-01", 1, "MDF 18, 500 × 1010"),
        (2, "Bisagra ficha", "comercial", 2, "63 × 50, lado del husillo"),
        (3, "Tirador rápido de tracción", "comercial", 1, "en el lateral opuesto"),
        (4, "Burlete tipo D autoadhesivo", "comercial", "2,9 m", "18; 2 × 464 + 2 × 974"),
        (5, "Perfil U de la puerta", "LI150-V3-02-02", "2 + 2", "1010 y 500"),
    ]
    y = table(sh, 191, 190, [(7, "c"), (31, "l"), (22, "l"), (9, "c"), (26, "l")], parts,
              ("Pos.", "Pieza", "Plano", "Cant.", "Medida"), rh=4.4, size=5.0)
    sh.text((191, y - 6), "La puerta cubre la cámara y el canto del techo;", 5.5)
    sh.text((191, y - 10.5), "el frente del cajón queda a la vista.", 5.5)
    sh.text((191, y - 15), "Burlete en los cantos delanteros del marco de la cámara.", 5.5)
    return sh


def placa_puerta():
    sh = Sheet("LI150-V3-02-01", "02-puerta", "Placa puerta", "MDF 18 mm", "1 u", 10, "A4")
    v = View(sh, 50, 40)  # cara de afuera: u desde el canto de las bisagras, v desde abajo
    v.rect(0, 0, OUT_W, DOOR_H, lw="contorno")
    door_marks(v)
    v.dim((0, 0), (OUT_W, 0), "h", -8)
    v.dim((OUT_W, 0), (OUT_W, DOOR_H), "v", 15)
    v.dim((0, 0), (0, DOOR_HINGE_FROM_END), "v", -8)
    v.dim((0, DOOR_H - DOOR_HINGE_FROM_END), (0, DOOR_H), "v", -8)
    v.dim((OUT_W, 0), (OUT_W, LATCH_FROM_BOTTOM), "v", 22)
    v.dim((0, DOOR_HINGE_FROM_END - HINGE_L / 2), (0, DOOR_HINGE_FROM_END + HINGE_L / 2), "v", -15)
    sh.text((v.P(OUT_W / 2, 0)[0], v.P(0, DOOR_H)[1] + 8), "Cara de afuera", 7.5, ha="center", bold=True)
    rows = [("B1", "canto izquierdo", fmt(DOOR_HINGE_FROM_END), "bisagra ficha 63 × 50 (centro)"),
            ("B2", "canto izquierdo", fmt(DOOR_H - DOOR_HINGE_FROM_END), "bisagra ficha 63 × 50 (centro)"),
            ("G", "canto derecho", fmt(LATCH_FROM_BOTTOM), "gancho del tirador de tracción (centro)")]
    v.text((0, DOOR_HINGE_FROM_END), "B1", 5.5, dx=-6, dy=4, ha="right")
    v.text((0, DOOR_H - DOOR_HINGE_FROM_END), "B2", 5.5, dx=-6, dy=4, ha="right")
    v.text((OUT_W, LATCH_FROM_BOTTOM), "G", 5.5, dx=2.5, dy=3, ha="left")
    y = table(sh, 140, 170, [(10, "c"), (28, "l"), (24, "c"), (60, "l")], rows,
              ("Marca", "Dónde", "Desde abajo", "Para"), rh=4.6, size=6.0)
    for i, s in enumerate((
        "Canto izquierdo: lado del lateral del husillo, mirando la puerta desde afuera.",
        "Agujeros de las bisagras y del gancho: marcar con la pieza.",
        "Placa ciega; perfiles U en los cuatro cantos (LI150-V3-02-02).",
    )):
        sh.text((140, y - 7 - 4.8 * i), s, 6)
    return sh


# 07-00 Cajón y tablero --------------------------------------------------------
def note(sh, at, to, text, size=6.0):
    """Texto en `at` (papel) con una línea fina hasta `to` (papel)."""
    w = len(text.split("\n")[0]) * size * 0.52 / PT
    left = to[0] < at[0]
    sh.text(at, text, size, ha="left", va="center")
    start = (at[0] - 0.8, at[1]) if left else (at[0] + w + 0.8, at[1])
    sh.line(start, to, "cota", layer="TEXTO")
    sh.circle(to, 0.35, "contorno", layer="TEXTO")


def cajon_tablero():
    sh = Sheet("LI150-V3-07-00", "07-tablero", "Cajón y tablero eléctrico y de control", "—", "1 u", 5, "A3",
               name="cajon-y-tablero")
    X = lambda x: (OUT_W - T) - x  # noqa: E731  u desde la cara de afuera del lateral del husillo
    Y = lambda y: CD - y  # noqa: E731  v desde el frente (Y = 500)
    # Planta del cajón sin la tapa superior: lateral del husillo a la izquierda, fondo arriba
    p = View(sh, 60, 120)
    Dd = CD + T  # hasta la cara de atrás del fondo
    for b in ((0, T, 0, CD), (OUT_W - T, OUT_W, 0, CD), (0, OUT_W, CD, Dd), (T, OUT_W - T, 0, T)):
        p.fill_rect(b[0], b[2], b[1], b[3])
        p.rect(b[0], b[2], b[1], b[3], lw="contorno")
    bx, by = G.panel_box_origin()
    lx, ly, lz = G.PANEL_BOX
    p.rect(X(bx + lx), Y(by + ly), X(bx), Y(by), lw="contorno")
    p.text((X(bx + lx / 2), Y(by + ly / 2)), "Caja del tablero IP65\n%s × %s × %s" % tuple(fmt(a) for a in G.PANEL_BOX),
           7.5, ha="center", va="center", bold=True)
    (px, py), (plx, ply, plz), wall = G.PUMP_BOX_ORIGIN, G.PUMP_BOX, G.PUMP_BOX_WALL
    p.rect(X(px + plx), Y(py + ply), X(px), Y(py), lw="contorno")
    p.rect(X(px + plx - wall), Y(py + ply - wall), X(px + wall), Y(py + wall), lw="fina")
    for (ax, ay), (alx, aly, _), label in ((G.PUMP_AT, G.PUMP, "bomba"), (G.VALVE_AT, G.VALVE, "válv.")):
        p.rect(X(px + ax + alx), Y(py + ay + aly), X(px + ax), Y(py + ay), ls="--", layer="OCULTAS")
        p.text((X(px + ax + alx / 2), Y(py + ay + aly / 2)), label, 5.5, ha="center", va="center")
    fl, fw = G.MOTOR_FLANGE
    cx, cy = X(G.MOTOR_X), Y(G.SCREW_Y)
    for sgn in (1, -1):
        sh.arc(p.P(cx, cy + sgn * (fl - fw) / 2), fw / 2 * p.k, 0 if sgn > 0 else 180, 180 if sgn > 0 else 360,
               "contorno", layer="CONTORNO")
        p.line((cx + sgn * fw / 2, cy - (fl - fw) / 2), (cx + sgn * fw / 2, cy + (fl - fw) / 2), lw="contorno")
    p.circle((cx, cy), G.MOTOR_DIAMETER, lw="contorno")
    p.circle((X(G.SCREW_X), cy), G.ROOF_HOLE_DIAMETER, ls="--", layer="OCULTAS")
    p.cross((X(G.SCREW_X), cy), 4)
    for (name, ((x, y), d)), tag in zip(G.ROOF_PASSES.items(), ("PC", "PM")):
        hidden = px <= x <= px + plx and py <= y <= py + ply
        p.hole((X(x), Y(y)), d, tag, side="r" if not hidden else "d", hidden=hidden, size=5.5)
    for name, ((x, z), d) in G.BACK_PASSES.items():
        u = X(x)
        p.rect(u - d / 2, CD, u + d / 2, Dd, ls="--", layer="OCULTAS")
        p.text((u, Dd), BACK_PASS_TAGS[name], 5.5, dy=1.2, ha="center", va="bottom")
    # Recorridos (línea fina): cables al tablero y mangueras de la caja de bomba
    gy = Y(by)  # cara trasera de la caja del tablero: prensacables
    g0, g1 = X(bx + lx) + 6, X(px + plx) - 6  # entre el extremo del tablero (lado del husillo) y la caja de bomba
    p.rect(g0, gy, g1, gy + 14, ls="--", layer="REFERENCIA")
    pa, pe = G.BACK_PASSES["cable de alimentación"][0][0], G.BACK_PASSES["entrada de agua"][0][0]
    pcx, pcy = G.ROOF_PASSES["cables"][0]
    routes = [([(X(pa), CD), (X(pa), gy + 14)], "alimentación"),
              ([(X(pcx), Y(pcy)), (X(pcx) + 8, gy + 14)], "cámara"),
              ([(cx + G.MOTOR_DIAMETER / 2 * 0.7, cy - G.MOTOR_DIAMETER / 2 * 0.7), (g0 + 8, gy + 14)], "motor"),
              ([(X(px + plx), Y(py + ply * 0.7)), (g1 - 8, Y(py + ply * 0.7)), (g1 - 8, gy + 14)], "bomba y válvula"),
              ([(X(pe), CD), (X(pe), Y(py))], None)]
    for pts, label in routes:
        p.poly(pts, closed=False, lw="cota", layer="REFERENCIA")
    p.text((g0, gy + 7), "prensacables", 5, dx=1, ha="left", va="center")

    note(sh, (20, p.P(0, cy)[1] + 14), p.P(cx - 6, cy + 4), "motorreductor\nSP 8-18 y brida")
    note(sh, (178, p.P(0, Y(py + ply / 2))[1] + 18), p.P(X(px + 40), Y(py + 40)),
         "caja de bomba y electroválvula IP65\n%s × %s × %s (LI150-V3-06-06)" % (fmt(plx), fmt(ply), fmt(plz)))
    # Cotas de la planta
    p.dim((T, 0), (X(bx + lx), 0), "h", -7)
    p.dim((X(bx), 0), (OUT_W - T, 0), "h", -7)
    p.dim((X(bx + lx), Y(by + ly)), (X(bx), Y(by + ly)), "h", -18)
    p.dim((OUT_W, T), (OUT_W, Y(by + ly)), "v", 16)
    p.dim((OUT_W, Y(by + ly)), (OUT_W, Y(by)), "v", 8)
    p.dim((OUT_W, Y(py + ply)), (OUT_W, Y(py)), "v", 8)
    p.dim((OUT_W, Y(py)), (OUT_W, CD), "v", 16)
    p.dim((X(px + plx), CD), (X(px), CD), "h", 12)
    p.dim((X(px), CD), (OUT_W - T, CD), "h", 19)
    p.dim((T, CD), (X(G.SCREW_X), CD), "h", 12)
    p.dim((0, cy), (0, CD), "v", -8)
    p.dim((0, T), (0, CD), "v", -15)
    sh.text((p.P(OUT_W / 2, 0)[0], p.P(0, Dd)[1] + 24), "Planta del cajón, sin la tapa superior", 8, ha="center",
            bold=True)
    p.text((OUT_W / 2, T / 2), "frente del cajón", 5, ha="center", va="center")
    p.text((OUT_W / 2, CD + T / 2), "fondo", 5, ha="center", va="center")
    p.text((T / 2, CD / 2), "lateral del husillo", 5, ha="center", va="center", rot=90)
    p.text((OUT_W - T / 2, CD / 2), "lateral opuesto", 5, ha="center", va="center", rot=90)
    p.line((-6, cy), (OUT_W + 6, cy), "eje", "-.", layer="EJES")
    p.text((OUT_W, cy), "A", 7, dx=3, ha="left", va="center", bold=True)
    p.text((0, cy), "A", 7, dx=-3, ha="right", va="center", bold=True)

    # Corte A-A por el eje del motor (Y = 40), visto desde adelante: lateral del husillo a la izquierda
    z0 = 925.0
    s = View(sh, 60, 38)
    Z = lambda z: z - z0  # noqa: E731
    for b in ((0, T, Z(z0), Z(LAT_H)), (OUT_W - T, OUT_W, Z(z0), Z(LAT_H)), (0, OUT_W, Z(LAT_H), Z(LAT_H + T))):
        s.fill_rect(b[0], b[2], b[1], b[3])
        s.rect(b[0], b[2], b[1], b[3], lw="contorno")
    ua = X(G.SCREW_X)
    hole0, hole1 = ua - G.ROOF_HOLE_DIAMETER / 2, ua + G.ROOF_HOLE_DIAMETER / 2
    for u0, u1 in ((T, hole0), (hole1, OUT_W - T)):
        s.fill_rect(u0, Z(CH), u1, Z(G.ROOF_TOP_Z))
        s.rect(u0, Z(CH), u1, Z(G.ROOF_TOP_Z), lw="contorno")
    kz = G.KP08_UPPER_Z
    s.rect(T, Z(kz - 6.5), ua - G.KP08_BOSS_DIAMETER / 2, Z(kz + 6.5), lw="fina")
    s.rect(ua - G.KP08_BOSS_DIAMETER / 2, Z(kz - G.KP08_BOSS_HALF), ua + G.KP08_BOSS_DIAMETER / 2,
           Z(kz + G.KP08_BOSS_HALF), lw="fina")
    s.rect(ua - G.SCREW_DIAMETER / 2, Z(z0), ua + G.SCREW_DIAMETER / 2, Z(G.SCREW_TOP_Z), lw="fina")
    s.rect(ua - G.COUPLING_DIAMETER / 2, Z(G.COUPLING_BOTTOM_Z), ua + G.COUPLING_DIAMETER / 2, Z(G.COUPLING_TOP_Z),
           lw="fina")
    s.rect(ua - G.MOTOR_SHAFT_DIAMETER / 2, Z(G.MOTOR_SHAFT_END_Z), ua + G.MOTOR_SHAFT_DIAMETER / 2,
           Z(G.ROOF_TOP_Z + G.MOTOR_FLANGE_T), lw="fina")
    mu = X(G.MOTOR_X)
    mtop = G.ROOF_TOP_Z + G.MOTOR_FLANGE_T + G.MOTOR_LENGTH
    s.rect(mu - fw / 2, Z(G.ROOF_TOP_Z), mu + fw / 2, Z(G.ROOF_TOP_Z + G.MOTOR_FLANGE_T), lw="contorno")
    s.rect(mu - G.MOTOR_DIAMETER / 2, Z(G.ROOF_TOP_Z + G.MOTOR_FLANGE_T), mu + G.MOTOR_DIAMETER / 2, Z(mtop),
           lw="contorno")
    s.line((ua, Z(z0) - 3), (ua, Z(mtop) + 3), "eje", "-.", layer="EJES")
    s.rect(X(px + plx), Z(G.ROOF_TOP_Z), X(px), Z(G.ROOF_TOP_Z + plz), lw="contorno")
    s.rect(X(px + plx - wall), Z(G.ROOF_TOP_Z + wall), X(px + wall), Z(G.ROOF_TOP_Z + plz - wall), lw="fina")
    s.rect(X(px + G.PUMP_AT[0] + G.PUMP[0]), Z(G.ROOF_TOP_Z + wall), X(px + G.PUMP_AT[0]),
           Z(G.ROOF_TOP_Z + wall + G.PUMP[2]), ls="--", layer="OCULTAS")
    s.dim((OUT_W, Z(G.ROOF_TOP_Z)), (OUT_W, Z(LAT_H)), "v", 8)
    s.dim((OUT_W, Z(CH)), (OUT_W, Z(G.ROOF_TOP_Z)), "v", 16)
    s.dim((mu + G.MOTOR_DIAMETER / 2, Z(G.ROOF_TOP_Z)), (mu + G.MOTOR_DIAMETER / 2, Z(mtop)), "v", 6)
    s.dim((mu + G.MOTOR_DIAMETER / 2, Z(mtop)), (mu + G.MOTOR_DIAMETER / 2, Z(LAT_H)), "v", 14)
    s.dim((X(px), Z(G.ROOF_TOP_Z)), (X(px), Z(G.ROOF_TOP_Z + plz)), "v", 6)
    s.dim((T, Z(z0)), (ua, Z(z0)), "h", -5)
    note(sh, (20, s.P(0, Z(mtop - 30))[1]), s.P(mu - 4, Z(mtop - 30)), "motorreductor")
    note(sh, (20, s.P(0, Z(G.COUPLING_TOP_Z))[1] - 1), s.P(ua - 6, Z(G.COUPLING_BOTTOM_Z + 20)), "acople 8:8")
    note(sh, (20, s.P(0, Z(kz))[1] - 5), s.P(ua - 10, Z(kz)), "KP08 superior")
    note(sh, (100, s.P(0, Z(G.ROOF_TOP_Z + T / 2))[1] - 14), s.P(OUT_W * 0.45, Z(CH + T / 2)), "techo")
    sh.text((s.P(OUT_W / 2, 0)[0], s.P(0, Z(LAT_H + T))[1] + 6), "Corte A-A por el eje del motor, visto desde adelante",
            8, ha="center", bold=True)
    passes = [("PC", G.ROOF_PASSES["cables"], "techo: cables de la cámara al tablero"),
              ("PM", G.ROOF_PASSES["manguera del aspersor"], "techo: manguera de 10 al aspersor, bajo la caja de bomba")]
    rows = [("M", fmt(CW - G.SCREW_X), fmt(G.SCREW_Y), "Ø%s" % fmt(G.ROOF_HOLE_DIAMETER),
             "techo: eje del motor y acople; lo tapa la brida")]
    rows += [(tag, fmt(CW - x), fmt(y), "Ø%s" % fmt(d), what) for tag, ((x, y), d), what in passes]
    what = {"DG": "fondo: desagote de la caja de bomba, afuera", "PA": "fondo: cable de alimentación al tablero",
            "PE": "fondo: manguera de entrada de agua a la bomba"}
    for name, ((x, z), d) in G.BACK_PASSES.items():
        tag = BACK_PASS_TAGS[name]
        rows.append((tag, fmt(CW - x), "%s sobre el techo" % fmt(z - G.ROOF_TOP_Z), "Ø%s" % fmt(d), what[tag]))
    y = table(sh, 215, 282, [(12, "c"), (26, "r"), (30, "r"), (12, "c"), (100, "l")], rows,
              ("Marca", "Del lat. husillo", "Del fondo", "Ø", "Pase"), rh=4.4, size=6.0)
    for i, line in enumerate((
        "Cajón de %s × %s × %s libres, sobre el techo; se abre levantando la tapa superior." % (
            fmt(CW), fmt(G.DRAWER_DEPTH), fmt(G.DRAWER_HEIGHT)),
        "Caja del tablero contra el frente del cajón, centrada a lo ancho.",
        "Motor vertical sobre su brida, con el eje en línea con el husillo; montaje en LI150-V3-04-02.",
        "Caja de bomba y electroválvula en la esquina del lateral opuesto y el fondo.",
        "Prensacables %s en la cara trasera de la caja del tablero, entre la caja de bomba y el motor" % GLAND,
        "(rectángulo punteado), uno por cable: alimentación (PA), cámara (PC), motor, bomba y electroválvula.",
        "Mangueras: entrada de agua por PE a la pared trasera de la caja de bomba; salida al aspersor por PM,",
        "en el piso de la caja; desagote por DG, desde el punto más bajo de la caja.",
        "Cajas atornilladas al techo por los agujeros de su fondo: tornillo para madera 4 × 16.",
        "Sin ventilación: las dos cajas son IP65. Frente del cajón sin agujeros.",
        "Cotas de la planta desde las caras de adentro del cajón.",
    )):
        sh.text((215, y - 7 - 4.8 * i), line, 6)
    return sh


SHEETS = [conjunto_mueble, conjunto_mueble_detalles, conjunto_mueble_iso, lambda: lateral(True), lateral_detalle,
          lambda: lateral(False), tapa_superior, tapa_inferior, techo, frente_cajon, fondo, conjunto_puerta,
          placa_puerta, cajon_tablero]


def main():
    G.check_datums()
    out = []
    for make in SHEETS:
        sh = make()
        base = sh.save()
        out.append((sh.code, sh.title, os.path.relpath(base, PLANOS)))
        print("%s  %s" % (sh.code, os.path.relpath(base, PLANOS)))
    return out


if __name__ == "__main__":
    main()
