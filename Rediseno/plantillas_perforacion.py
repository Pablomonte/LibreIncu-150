"""Plantillas de perforación de LibreIncu v3: laterales, techo, cunas y chapa del ventilador.

Laterales: KFL08, KP08, finales de carrera, reed, chapa del ventilador (parte
superior, contra techo y fondo) y soportes de la nacedora y deflector (parte
inferior, contra piso y fondo). Cunas: muñones, tornillos de la varilla e imán de los reed.
Chapa del ventilador: el desarrollo entero, para cortar, perforar y plegar.

Toma las cotas de LibreIncu_Rediseno_Despiece.py (sin FreeCAD) y escribe en
plantillas/ un PDF a escala 1:1, el mismo dibujo en mosaico A4 y un DXF por
plantilla. Uso: python3 -I plantillas_perforacion.py

Las plantillas de los laterales se apoyan en el mueble armado, en una esquina
interior (techo o piso, con el fondo). La del techo se apoya sobre su cara de
arriba, en la esquina del canto del lateral del husillo y el canto trasero:
sirve con el divisor suelto o armado. Las de las cunas se apoyan en el borde
superior del brazo y en la cara exterior del travesaño del fondo. La de la chapa del
ventilador se pega sobre la chapa y se corta con ella.
"""

from __future__ import annotations

import datetime
import math
import os
import sys
from unittest import mock

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.patches import Arc, Circle  # noqa: E402

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "plantillas")
sys.path.insert(0, BASE_DIR)
for _name in ("FreeCAD", "Part"):  # solo se leen constantes del generador
    sys.modules.setdefault(_name, mock.MagicMock())
import LibreIncu_Rediseno_Despiece as G  # noqa: E402
import fuente_calor  # noqa: E402

VERSION = "v3"
FECHA = datetime.date.today().strftime("%d/%m/%Y")
MM = 1 / 25.4

# Cunas: los muñones del eje son barra Ø8 cortada y soldada, que pasa por el ala
# vertical del brazo, casi en el borde inferior. La varilla va en un tornillo M4
# ajustado al ala con tuerca; su agujero queda más alto para que la cabeza apoye
# sobre el ala horizontal. El perno del carro va soldado en una planchuela.
CUNA_HOLE_FROM_TOP = G.CUNA_LEG - G.CUNA_HOLE_FROM_BOTTOM  # centro del agujero bajo el borde superior
CUNA_HOLE_D = G.STUB_DIAMETER
LINK_HOLE_FROM_TOP = G.CUNA_LEG - G.LINK_HOLE_FROM_BOTTOM
CUNA_BACK = G.PIVOT_Y - G.CUNA_DEPTH / 2  # cara exterior del travesaño del fondo
CUNA_HOLES = (  # (distancia desde el extremo del fondo, rótulo, solo en, Ø, centro bajo el borde superior)
    (G.LINKAGE_Y - CUNA_BACK, "Tornillo de la varilla", "las 3 cunas", G.LINK_HOLE_DIAMETER, LINK_HOLE_FROM_TOP),
    (G.PIVOT_Y - CUNA_BACK, "Muñón del eje", "las 3 cunas", CUNA_HOLE_D, CUNA_HOLE_FROM_TOP),
)
CARRO_PLATE_AT = G.PIVOT_Y - G.CARRIAGE_PIN_RADIUS - CUNA_BACK  # centro de la planchuela del perno del carro

# Techo: agujero pasante del eje del motor y el acople (cotas del generador).
TECHO_HOLE_D = G.ROOF_HOLE_DIAMETER
ACOPLE_D = G.COUPLING_DIAMETER

# Reed e imán: cotas en LibreIncu_Rediseno_Despiece.py (REED_*, MAGNET_*).
REED_BODY, REED_SPACER = G.REED_BODY, G.REED_SPACER
MAGNET_FROM_AXIS, MAGNET_FROM_TOP = G.MAGNET_FROM_AXIS, G.MAGNET_FROM_TOP
reed_positions = G.reed_positions

# Fijaciones propuestas (autoperforantes 4,2 mm), no dibujadas en el CAD.
SCREW_D = 4.2
NURSERY_SCREWS_FROM_END = 30.0  # 3 por soporte: a 30 mm de cada punta y al centro
FAN_TAB = G.FAN_TAB  # pestaña plegada hacia arriba en cada costado: no se ve desde la puerta
FAN_SCREW_FRACTIONS = (1 / 6, 1 / 2, 5 / 6)
SHEET_HOLE = 4.5  # agujero de paso de los autoperforantes 4,2 en pestañas y perfiles


def fan_tab_cut():
    """Punto del largo de la chapa desde el que la pestaña se corta contra el techo, y el ángulo."""
    a = math.radians(G.FAN_SUPPORT_ANGLE)
    s = (G.FAN_LOWER_FROM_ROOF - G.FAN_TAB * math.cos(a)) / math.sin(a)
    return s, a


def fmt(x):
    return ("%.1f" % x).rstrip("0").rstrip(".").replace(".", ",")


def dxf_num(x):
    """Número para el DXF: punto decimal, sin ceros de más."""
    return ("%.3f" % x).rstrip("0").rstrip(".")


def line_style(dash):
    """True: trazos; "-.": trazo y punto (pliegues y ejes)."""
    if dash == "-.":
        return (0, (8, 2, 1.5, 2))
    return (0, (4, 2)) if dash else "-"


class Sheet:
    """Dibujo en mm (x a la derecha, y hacia arriba) que se escribe a PDF y DXF."""

    def __init__(self, name, title, width, height):
        self.name, self.title, self.w, self.h = name, title, width, height
        self.items = []

    def line(self, p, q, lw=0.3, dash=False, layer="REFERENCIA"):
        self.items.append(("line", p, q, lw, dash, layer))

    def rect(self, x0, y0, x1, y1, **kw):
        for p, q in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
            self.line(p, q, **kw)

    def circle(self, c, d, lw=0.3, dash=False, layer="AGUJEROS"):
        self.items.append(("circle", c, d / 2, lw, dash, layer))

    def arc(self, c, r, a0, a1, lw=0.3, dash=False, layer="REFERENCIA"):
        self.items.append(("arc", c, r, a0, a1, lw, dash, layer))

    def text(self, p, s, size=7, ha="left", va="baseline", rot=0, bold=False):
        self.items.append(("text", p, s, size, ha, va, rot, bold))

    def hole(self, c, d, label=None, side="right"):
        """Agujero: círculo del diámetro, cruz para el punzón y rótulo."""
        self.circle(c, d, lw=0.4)
        k = max(d / 2 + 3, 5)
        self.line((c[0] - k, c[1]), (c[0] + k, c[1]), lw=0.15, layer="AGUJEROS")
        self.line((c[0], c[1] - k), (c[0], c[1] + k), lw=0.15, layer="AGUJEROS")
        if label:
            dx = k + 1.5 if side == "right" else -k - 1.5
            self.text((c[0] + dx, c[1]), label, 6, ha="left" if side == "right" else "right", va="center")

    def scale_check(self, x, y, square=(110, 0)):
        """Barra de 100 mm y cuadrado de 50 mm (corrido `square` desde la barra) para verificar la impresión."""
        self.line((x, y), (x + 100, y), lw=0.5)
        for i in range(11):
            t = 3 if i % 5 == 0 else 1.5
            self.line((x + 10 * i, y), (x + 10 * i, y + t), lw=0.3)
        self.text((x + 50, y + 4), "Verificar: 100 mm", 6, ha="center")
        sx, sy = x + square[0], y + square[1]
        self.rect(sx, sy, sx + 50, sy + 50, lw=0.3)
        self.text((sx + 25, sy + 25), "50 × 50 mm", 6, ha="center", va="center")

    def title_block(self, x, y, lines, kind="perforación"):
        self.text((x, y), "LibreIncu v3 · Plantilla de %s" % kind, 8, bold=True)
        self.text((x, y - 6), self.title, 10, bold=True)
        for i, s in enumerate(lines):
            self.text((x, y - 13 - 4.5 * i), s, 6)
        self.text((x, y - 13 - 4.5 * len(lines)),
                  "Escala 1:1 — imprimir a tamaño real · %s %s · cotas de LibreIncu_Rediseno_Despiece.py"
                  % (VERSION, FECHA), 6)

    # Salidas ---------------------------------------------------------------
    def _draw(self, ax):
        for it in self.items:
            kind = it[0]
            if kind == "line":
                _, p, q, lw, dash, _ = it
                ax.plot([p[0], q[0]], [p[1], q[1]], color="k", lw=lw * 72 * MM,
                        ls=line_style(dash), solid_capstyle="butt")
            elif kind == "circle":
                _, c, r, lw, dash, _ = it
                ax.add_patch(Circle(c, r, fill=False, lw=lw * 72 * MM, ls=(0, (4, 2)) if dash else "-"))
            elif kind == "arc":
                _, c, r, a0, a1, lw, dash, _ = it
                ax.add_patch(Arc(c, 2 * r, 2 * r, theta1=a0, theta2=a1, lw=lw * 72 * MM,
                                 ls=(0, (4, 2)) if dash else "-"))
            else:
                _, p, s, size, ha, va, rot, bold = it
                ax.text(p[0], p[1], s, fontsize=size, ha=ha, va=va, rotation=rot,
                        fontweight="bold" if bold else "normal", family="DejaVu Sans")

    def _page(self, pw, ph, x0, y0, header=None):
        fig = plt.figure(figsize=(pw * MM, ph * MM))
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(x0, x0 + pw)
        ax.set_ylim(y0, y0 + ph)
        ax.set_aspect("equal")
        ax.axis("off")
        self._draw(ax)
        if header:
            ax.text(x0 + 6, y0 + ph - 6, header, fontsize=8, fontweight="bold", va="top",
                    bbox=dict(fc="white", ec="k", lw=0.5))
        return fig

    def write_pdf_full(self, path, margin=10):
        fig = self._page(self.w + 2 * margin, self.h + 2 * margin, -margin, -margin)
        fig.savefig(path, metadata={"CreationDate": None})
        plt.close(fig)

    def write_pdf_tiles(self, path, page=(210.0, 297.0), margin=10.0, overlap=10.0):
        """Mosaico A4: cada hoja repite 10 mm de la vecina para pegarlas encimadas."""
        pw, ph = page
        if self.w > self.h and self.w + 2 * margin <= ph:
            pw, ph = ph, pw
        cw, ch = pw - 2 * margin, ph - 2 * margin
        cols = 1 if self.w <= cw else math.ceil((self.w - overlap) / (cw - overlap))
        rows = 1 if self.h <= ch else math.ceil((self.h - overlap) / (ch - overlap))
        with PdfPages(path, metadata={"CreationDate": None}) as pdf:
            for r in range(rows):
                for c in range(cols):
                    x0 = c * (cw - overlap) if cols > 1 else (self.w - cw) / 2
                    y0 = self.h - ch - r * (ch - overlap) if rows > 1 else (self.h - ch) / 2
                    head = None
                    if rows * cols > 1:
                        head = "Hoja %s%d de %d×%d — %s" % ("ABCDEFG"[c], r + 1, cols, rows, self.title)
                    fig = self._page(pw, ph, x0 - margin, y0 - margin, head)
                    ax = fig.axes[0]
                    if rows * cols > 1:  # borde del área útil: recortar por aquí la hoja de encima
                        ax.add_patch(plt.Rectangle((x0, y0), cw, ch, fill=False, lw=0.2, ls=":"))
                    pdf.savefig(fig)
                    plt.close(fig)
        return rows * cols

    def write_dxf(self, path):
        layers = ["CORTE", "AGUJEROS", "REFERENCIA", "TEXTO"]
        if any(it[0] == "line" and it[-1] == "PLEGADO" for it in self.items):
            layers.append("PLEGADO")
        out = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009", "9", "$INSUNITS", "70", "4",
               "9", "$EXTMIN", "10", "0", "20", "0", "9", "$EXTMAX", "10", dxf_num(self.w), "20", dxf_num(self.h),
               "0", "ENDSEC", "0", "SECTION", "2", "TABLES", "0", "TABLE", "2", "LAYER", "70", str(len(layers))]
        for i, name in enumerate(layers):
            out += ["0", "LAYER", "2", name, "70", "0", "62", str(i + 1), "6", "CONTINUOUS"]
        out += ["0", "ENDTAB", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
        n = lambda v: "%.3f" % v  # noqa: E731
        for it in self.items:
            kind = it[0]
            if kind == "line":
                _, p, q, _, _, layer = it
                out += ["0", "LINE", "8", layer, "10", n(p[0]), "20", n(p[1]), "11", n(q[0]), "21", n(q[1])]
            elif kind == "circle":
                _, c, r, _, _, layer = it
                out += ["0", "CIRCLE", "8", layer, "10", n(c[0]), "20", n(c[1]), "40", n(r)]
            elif kind == "arc":
                _, c, r, a0, a1, _, _, layer = it
                out += ["0", "ARC", "8", layer, "10", n(c[0]), "20", n(c[1]), "40", n(r), "50", n(a0), "51", n(a1)]
            else:
                _, p, s, size, ha, va, rot, _ = it
                h = size * 25.4 / 72 * 0.7
                halign = {"left": 0, "center": 1, "right": 2}[ha]
                valign = {"baseline": 0, "bottom": 1, "center": 2, "top": 3}.get(va, 0)
                lines = s.split("\n")  # TEXT es de una línea: una entidad por renglón
                step = size * 25.4 / 72 * 1.2
                shift = {"top": 0, "center": (len(lines) - 1) / 2, "bottom": len(lines) - 1,
                         "baseline": len(lines) - 1}[va]
                ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
                for i, line in enumerate(lines):
                    k = (shift - i) * step
                    q = (p[0] - k * sa, p[1] + k * ca)
                    out += ["0", "TEXT", "8", "TEXTO", "10", n(q[0]), "20", n(q[1]), "40", n(h), "1",
                            line.replace("—", "-"), "50", n(rot)]
                    if halign or valign:
                        out += ["72", str(halign), "73", str(valign), "11", n(q[0]), "21", n(q[1])]
        out += ["0", "ENDSEC", "0", "EOF"]
        with open(path, "w", encoding="latin-1", errors="replace") as fh:
            fh.write("\n".join(out) + "\n")


# Geometría de piezas que se fijan al lateral ---------------------------------
def kfl08_outline(sh, c):
    """Brida de dos orejas del KFL08 (catálogo): cuerpo Ø L y orejas en las puntas, agujeros vertical."""
    R = G.KFL08_PLATE_HEIGHT / 2  # cuerpo redondo, L = 27
    d = G.KFL08_HOLE_CENTER_SPACING / 2  # J / 2
    r = (G.KFL08_PLATE_LENGTH - G.KFL08_HOLE_CENTER_SPACING) / 2  # oreja: H = J + 2 r
    b = math.degrees(math.asin((R - r) / d))  # tangente exterior entre cuerpo y oreja
    cb, sb = math.cos(math.radians(b)), math.sin(math.radians(b))
    for k in (1, -1):  # oreja de arriba y de abajo
        e = (c[0], c[1] + k * d)
        sh.arc(e, r, b if k > 0 else 180 + b, 180 - b if k > 0 else 360 - b, dash=True)
        for sx in (1, -1):
            sh.line((c[0] + sx * R * cb, c[1] + k * R * sb), (e[0] + sx * r * cb, e[1] + k * r * sb), dash=True)
    sh.arc(c, R, -b, b, dash=True)
    sh.arc(c, R, 180 - b, 180 + b, dash=True)


def deflector_tabs():
    """Pestañas del deflector sobre el lateral: (cuadrilátero (Y, Z), centro del tornillo)."""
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
    for a, b, n in segments:  # mismos puntos que acotan los sólidos de make_deflector
        pts += [a, b, add(a, n, -G.DEFLECTOR_THICKNESS), add(b, n, -G.DEFLECTOR_THICKNESS),
                add(a, n, G.DEFLECTOR_TAB), add(b, n, G.DEFLECTOR_TAB)]
    off = (G.DEFLECTOR_UPRIGHT_GAP - min(p[0] for p in pts), G.DEFLECTOR_LOWEST_Z - min(p[1] for p in pts))
    tabs = []
    for a, b, n in segments:
        a, b = add(a, off), add(b, off)
        quad = [a, b, add(b, n, G.DEFLECTOR_TAB), add(a, n, G.DEFLECTOR_TAB)]
        mid = add(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), n, G.DEFLECTOR_TAB / 2)
        tabs.append((quad, mid))
    return tabs


def fan_sheet():
    """Chapa del ventilador sobre el lateral: cara de arriba, borde de la pestaña y sus tornillos.

    La pestaña se pliega hacia arriba desde la cara de arriba y se corta contra el techo.
    """
    low = (G.CHAMBER_DEPTH - G.FAN_LOWER_FROM_DOOR, G.CHAMBER_HEIGHT - G.FAN_LOWER_FROM_ROOF)
    a = math.radians(G.FAN_SUPPORT_ANGLE)
    d, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))  # a lo largo; hacia arriba
    high = (low[0] + G.FAN_SUPPORT_LENGTH * d[0], low[1] + G.FAN_SUPPORT_LENGTH * d[1])
    screws = [(low[0] + f * G.FAN_SUPPORT_LENGTH * d[0] + FAN_TAB / 2 * n[0],
               low[1] + f * G.FAN_SUPPORT_LENGTH * d[1] + FAN_TAB / 2 * n[1]) for f in FAN_SCREW_FRACTIONS]
    tab_low = (low[0] + FAN_TAB * n[0], low[1] + FAN_TAB * n[1])
    t = (G.CHAMBER_HEIGHT - tab_low[1]) / d[1]  # el borde de la pestaña llega al techo
    tab_high = (tab_low[0] + t * d[0], G.CHAMBER_HEIGHT)
    return low, high, tab_low, tab_high, screws


def nursery_screws():
    y0, y1 = fuente_calor.NURSERY_Y
    z_free = fuente_calor.NURSERY_TOP_Z - fuente_calor.NURSERY_T  # cara de abajo del ala horizontal
    z = (fuente_calor.NURSERY_TOP_Z - fuente_calor.NURSERY_LEG + z_free) / 2
    e = NURSERY_SCREWS_FROM_END
    return [(y0 + e, z), ((y0 + y1) / 2, z), (y1 - e, z)]


# Laterales -----------------------------------------------------------------
LAT_W = 460.0  # desde el fondo
LAT_SUP_H = 540.0  # desde el techo
LAT_INF_H = 470.0  # desde el piso
LAT_INF_W = 480.0


def lateral_base(sh, husillo, ref):
    """Bordes de apoyo, rótulos y conversión (desde el fondo, Z de la cámara) -> hoja."""
    W, H = sh.w, sh.h
    if ref == "techo":
        P = (lambda u, z: (W - u if husillo else u, H - (G.CHAMBER_HEIGHT - z)))
        ry, other = H, 0.0
    else:
        P = (lambda u, z: (W - u if husillo else u, z))
        ry, other = 0.0, H
    fx = W if husillo else 0.0  # canto del fondo en la hoja
    sh.line((0, ry), (W, ry), lw=0.8, layer="CORTE")
    sh.line((fx, 0), (fx, H), lw=0.8, layer="CORTE")
    sh.line((W - fx, 0), (W - fx, H), lw=0.2, dash=True, layer="CORTE")
    sh.line((0, other), (W, other), lw=0.2, dash=True, layer="CORTE")
    sh.text((W / 2, ry + (-4 if ref == "techo" else 4)),
            "%s — recortar sobre esta línea y apoyar contra el %s" % (ref.upper(), ref), 7, ha="center",
            va="top" if ref == "techo" else "bottom", bold=True)
    sh.text((fx + (-4 if husillo else 4), H / 2), "FONDO — recortar sobre esta línea y apoyar contra el fondo", 7,
            ha="center", va="center", rot=90 if husillo else 270, bold=True)
    sh.text((W - fx + (4 if husillo else -4), ry + (-30 if ref == "techo" else 30)),
            "← hacia la puerta" if husillo else "hacia la puerta →", 7, ha="left" if husillo else "right",
            va="center")
    return P


def cross(sh, c, k=4):
    sh.line((c[0] - k, c[1]), (c[0] + k, c[1]), lw=0.15)
    sh.line((c[0], c[1] - k), (c[0], c[1] + k), lw=0.15)


def poly(sh, pts, **kw):
    for p, q in zip(pts, pts[1:] + pts[:1]):
        sh.line(p, q, **kw)


def hole_table(sh, x, y, rows, ref):
    sh.text((x, y), "Agujero   desde el fondo   desde el %s   Ø" % ref, 6, bold=True)
    for label, u, v, d, _ in sorted(rows, key=lambda t: (t[2], t[1])):
        y -= 4.2
        sh.text((x, y), label, 6)
        sh.text((x + 30, y), fmt(u), 6, ha="right")
        sh.text((x + 58, y), fmt(v), 6, ha="right")
        sh.text((x + 72, y), fmt(d) if d else "—", 6, ha="right")
    return y


def lateral_superior(husillo):
    """Mitad de arriba del lateral, vista desde adentro, contra techo y fondo."""
    name = "husillo" if husillo else "opuesto"
    title = "Lateral del husillo, parte superior" if husillo else "Lateral opuesto, parte superior"
    sh = Sheet("plantilla_lateral_%s_superior" % name, title, LAT_W, LAT_SUP_H)
    P = lateral_base(sh, husillo, "techo")
    side_in = "right" if husillo else "left"  # rótulos hacia el centro de la hoja
    sgn = 1 if side_in == "right" else -1
    roof = lambda z: G.CHAMBER_HEIGHT - z  # noqa: E731
    rows = []

    # Soportes KFL08: brida de dos orejas, agujeros uno sobre otro y el eje en el centro.
    r = G.KFL08_PLATE_HEIGHT / 2
    for idx, z in enumerate(G.AXIS_ZS, start=1):
        x, y = P(G.PIVOT_Y, z)
        kfl08_outline(sh, (x, y))
        sh.circle((x, y), G.SCREW_DIAMETER, lw=0.2, dash=True, layer="REFERENCIA")
        cross(sh, (x, y))
        sh.text((x + sgn * (r + 4), y), "KFL08 bandeja %d (%s)\neje a %s del techo"
                % (idx, ("inferior", "media", "superior")[idx - 1], fmt(roof(z))), 6,
                ha="left" if side_in == "right" else "right", va="center")
        for dz, tag in ((G.KFL08_HOLE_CENTER_SPACING / 2, "a"), (-G.KFL08_HOLE_CENTER_SPACING / 2, "b")):
            label = "K%d%s" % (idx, tag)
            sh.hole(P(G.PIVOT_Y, z + dz), G.KFL08_MOUNT_HOLE_DIAMETER, label, side=side_in)
            rows.append((label, G.PIVOT_Y, roof(z + dz), G.KFL08_MOUNT_HOLE_DIAMETER, "KFL08"))

    # Chapa del ventilador: línea de la chapa y tornillos de su pestaña.
    low, high, tab_low, tab_high, screws = fan_sheet()
    sh.line(P(*low), P(*high), lw=0.4, layer="REFERENCIA")
    sh.line(P(*tab_low), P(*tab_high), lw=0.2, dash=True)
    sh.line(P(*low), P(*tab_low), lw=0.2, dash=True)
    mid = P((low[0] + high[0]) / 2, (low[1] + high[1]) / 2)
    a = math.radians(G.FAN_SUPPORT_ANGLE)
    sh.text((mid[0] - sgn * 4 * math.sin(a), mid[1] - 4 * math.cos(a)),
            "Chapa del ventilador (línea gruesa: cara de arriba) · pestaña de %s mm plegada hacia arriba" % fmt(FAN_TAB),
            5.5, ha="center", va="top", rot=-sgn * G.FAN_SUPPORT_ANGLE)
    for i, s in enumerate(screws, start=1):
        label = "V%d" % i
        sh.hole(P(*s), SCREW_D, label, side=side_in)
        rows.append((label, s[0], roof(s[1]), SCREW_D, "ventilador"))

    if husillo:
        # Soportes KP08: base de 55 x 13 contra el lateral, dos agujeros sobre el eje del soporte.
        for z, tag in ((G.KP08_UPPER_Z, "superior"), (G.KP08_LOWER_Z, "inferior")):
            x0, y0 = P(G.SCREW_Y - G.KP08_BASE_LENGTH / 2, z - 6.5)
            x1, y1 = P(G.SCREW_Y + G.KP08_BASE_LENGTH / 2, z + 6.5)
            sh.rect(x0, y0, x1, y1, dash=True)
            sh.text(P(G.SCREW_Y, z - 6.5 - 2), "KP08 %s · eje a %s del techo" % (tag, fmt(roof(z))), 6,
                    ha="center", va="top")
            for k, dy in enumerate((-G.KP08_MOUNT_HOLE_SPACING / 2, G.KP08_MOUNT_HOLE_SPACING / 2)):
                label = "P%s%d" % (tag[0].upper(), k + 1)
                u = G.SCREW_Y + dy
                sh.hole(P(u, z), G.KP08_MOUNT_HOLE_DIAMETER)
                sh.text(P(u, z + 9), label, 6, ha="center", va="top")
                rows.append((label, u, roof(z), G.KP08_MOUNT_HOLE_DIAMETER, "KP08"))
            cross(sh, P(G.SCREW_Y, z), 3)
        sh.line(P(G.SCREW_Y, G.SCREW_TOP_Z), P(G.SCREW_Y, G.SCREW_BOTTOM_Z), lw=0.15, dash=True)
        sh.text(P(G.SCREW_Y + 3, G.CHAMBER_HEIGHT - 200), "eje del husillo (referencia)", 5, rot=90, ha="center",
                va="bottom")

        # Finales de carrera: contorno del cuerpo y centro del rodillo; los agujeros
        # se marcan con la pieza comprada apoyada en el contorno.
        tx, ty, tz = G.LIMIT_BODY
        kp08_top = G.KP08_LOWER_Z + 6.5
        for (ry, rz), lower, tag in ((G.LIMIT_UPPER_ROLLER, False, "A (superior)"),
                                     (G.LIMIT_LOWER_ROLLER, True, "B (inferior)")):
            z0 = max(rz - tz / 2, kp08_top + G.LIMIT_KP08_GAP) if lower else rz - tz / 2
            x0, y0 = P(G.LIMIT_BACK_GAP, z0)
            x1, y1 = P(G.LIMIT_BACK_GAP + ty, z0 + tz)
            sh.rect(x0, y0, x1, y1, lw=0.3)
            sh.circle(P(ry, rz), G.LIMIT_ROLLER, lw=0.2, dash=True, layer="REFERENCIA")
            cross(sh, P(ry, rz), 3)
            sh.text(P(ry + 4, rz), "Final de carrera %s\nrodillo a %s del fondo y %s del techo\n"
                    "apoyar el final en el contorno y marcar sus agujeros" % (tag, fmt(ry), fmt(roof(rz))),
                    5.5, ha="right", va="center")

        # Reed: contorno girado según su inclinación.
        L, B = REED_BODY[0], REED_BODY[1]
        for n, func, ang, c in reed_positions():
            a = math.radians(ang)
            d, nn = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
            corners = [P(c[0] + i * L / 2 * d[0] + j * B / 2 * nn[0], c[1] + i * L / 2 * d[1] + j * B / 2 * nn[1])
                       for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            poly(sh, corners, lw=0.3, layer="REFERENCIA")
            cross(sh, P(*c), 5)
            sh.text(P(c[0] - L / 2 - 6, c[1]), "Reed %s (%s)\ncentro a %s del fondo y %s del techo\n"
                    "sobre taco de %s mm; marcar sus agujeros con la pieza"
                    % (n, func, fmt(c[0]), fmt(roof(c[1])), fmt(REED_SPACER)), 5.5, ha="left", va="center")
            rows.append(("R%s" % n, c[0], roof(c[1]), 0, "reed (centro)"))

    tx0 = LAT_W - 245.0 if husillo else 75.0
    ty0 = LAT_SUP_H - 40
    notes = [
        "Mueble armado: recortar techo y fondo sobre las líneas gruesas y apoyar en la esquina interior.",
        "Punzonar en cada cruz y hacer un pre-agujero de Ø3: tornillos para madera y autoperforantes de 4.",
        "Contornos punteados: pieza apoyada (referencia, no se perfora).",
    ]
    if husillo:
        notes.append("RA, RB = centro del reed: el imán va en la cuna superior (plantilla de cunas).")
    sh.title_block(tx0, ty0, notes)
    hole_table(sh, tx0, ty0 - 50, rows, "techo")
    sh.scale_check(LAT_W - 190.0 if husillo else 30.0, 10.0)  # abajo, lejos de los agujeros
    return sh


def lateral_inferior(husillo):
    """Mitad de abajo del lateral, vista desde adentro, contra piso y fondo."""
    name = "husillo" if husillo else "opuesto"
    title = "Lateral del husillo, parte inferior" if husillo else "Lateral opuesto, parte inferior"
    sh = Sheet("plantilla_lateral_%s_inferior" % name, title, LAT_INF_W, LAT_INF_H)
    P = lateral_base(sh, husillo, "piso")
    side_in = "right" if husillo else "left"
    rows = []

    # Soporte de la nacedora: L 20 x 20 x 3,2 con el ala horizontal hacia adentro.
    y0, y1 = fuente_calor.NURSERY_Y
    top = fuente_calor.NURSERY_TOP_Z
    a, b = P(y0, top - fuente_calor.NURSERY_LEG), P(y1, top)
    sh.rect(a[0], a[1], b[0], b[1], dash=True)
    sh.line(P(y0, top - fuente_calor.NURSERY_T), P(y1, top - fuente_calor.NURSERY_T), lw=0.15, dash=True)
    sh.line(P(y0 - 10, top), P(y1 + 10, top), lw=0.4, layer="REFERENCIA")
    sh.text(P((y0 + y1) / 2, top + 3), "Soporte de la nacedora (L 20 × 20 × 3,2): cara de arriba a %s mm del piso"
            % fmt(top), 6, ha="center", va="bottom")
    for i, s in enumerate(nursery_screws(), start=1):
        label = "N%d" % i
        sh.hole(P(*s), SCREW_D)
        sh.text(P(s[0], s[1] - 6), label, 6, ha="center", va="top")
        rows.append((label, s[0], s[1], SCREW_D, "nacedora"))

    # Deflector: pestañas laterales de 15 mm, un tornillo en el centro de cada una.
    for i, (quad, c) in enumerate(deflector_tabs(), start=1):
        poly(sh, [P(*p) for p in quad], lw=0.2, dash=True)
        sh.line(P(*quad[0]), P(*quad[1]), lw=0.4, layer="REFERENCIA")
        label = "D%d" % i
        sh.hole(P(*c), SCREW_D, label, side=side_in)
        rows.append((label, c[0], c[1], SCREW_D, "deflector"))
    q = deflector_tabs()[0][0]
    sh.text(P(q[1][0], q[1][1] - 8),
            "Deflector: línea gruesa = chapa; punteado = pestañas\n(recortadas en V en los pliegues)", 5.5,
            ha="center", va="top")

    tx0 = LAT_INF_W - 465.0 if husillo else 245.0
    ty0 = LAT_INF_H - 40
    sh.title_block(tx0, ty0, [
        "Mueble armado: recortar piso y fondo sobre las líneas gruesas y apoyar en la esquina interior.",
        "Punzonar en cada cruz y hacer un pre-agujero de Ø3 para los autoperforantes de 4,2.",
        "Contornos punteados: pieza apoyada (referencia, no se perfora).",
    ])
    hole_table(sh, tx0, ty0 - 45, rows, "piso")
    sh.scale_check(tx0, 160.0)
    return sh


def techo():
    """Esquina del techo vista desde arriba: canto trasero arriba, canto del lateral del husillo a la izquierda."""
    W, H = 200.0, 130.0
    sh = Sheet("plantilla_techo", "Techo: agujero del motor", W, H)
    sh.line((0, H), (W, H), lw=0.8, layer="CORTE")
    sh.line((0, 0), (0, H), lw=0.8, layer="CORTE")
    sh.line((0, 0), (W, 0), lw=0.2, dash=True, layer="CORTE")
    sh.line((W, 0), (W, H), lw=0.2, dash=True, layer="CORTE")
    sh.text((W / 2 + 15, H - 3), "CANTO TRASERO (FONDO) — recortar y apoyar", 6.5, ha="center", va="top", bold=True)
    sh.text((3, 45), "CANTO DEL LATERAL DEL HUSILLO — recortar y apoyar", 6, ha="center", va="center", rot=90,
            bold=True)
    c = (G.SCREW_FROM_SIDE, H - G.SCREW_Y)
    sh.hole(c, TECHO_HOLE_D)
    sh.circle(c, ACOPLE_D, lw=0.15, dash=True, layer="REFERENCIA")
    sh.text((c[0] + TECHO_HOLE_D / 2 + 3, c[1] + 4), "Eje del motor y acople: Ø%s pasante" % fmt(TECHO_HOLE_D), 6.5,
            bold=True, va="center")
    sh.text((c[0] + TECHO_HOLE_D / 2 + 3, c[1] - 3),
            "%s del canto del lateral, %s del canto trasero\npunteado: acople Ø%s"
            % (fmt(G.SCREW_FROM_SIDE), fmt(G.SCREW_Y), fmt(ACOPLE_D)), 5.5, va="center")
    sh.text((20, 66), "LibreIncu v3 · Plantilla de perforación", 7, bold=True)
    sh.text((20, 60), sh.title, 8, bold=True)
    for i, line in enumerate((
        "Cara de arriba del techo (lado del cajón). Sirve con el divisor suelto o con el mueble",
        "armado, apoyada en la esquina del lateral del husillo y el fondo.",
        "1. Punzonar la cruz y perforar Ø%s pasante (mecha Forstner o sierra copa)." % fmt(TECHO_HOLE_D),
        "    El motor baja por el agujero con el acople ya apretado a su eje; la brida lo tapa.",
        "2. Agujeros de la brida: apoyar el motor con el eje centrado en el agujero y marcarlos",
        "    con la brida.",
    )):
        sh.text((20, 53 - 4.5 * i), line, 5.5)
    sh.text((20, 22), "Escala 1:1 · %s %s" % (VERSION, FECHA), 5.5)
    sh.line((90, 10), (190, 10), lw=0.5)
    for i in range(11):
        sh.line((90 + 10 * i, 10), (90 + 10 * i, 12 if i % 5 else 13.5), lw=0.3)
    sh.text((140, 15), "Verificar: 100 mm", 6, ha="center")
    return sh


def strip(sh, x0, top, length, end_right=False):
    """Tira que se apoya en el ala vertical de un brazo; la solapa se dobla sobre el extremo."""
    prof = G.CUNA_LEG
    s = -1 if end_right else 1
    xe = x0  # extremo del brazo en la hoja
    xf = x0 + s * length
    lo, hi = min(xe, xf), max(xe, xf)
    sh.line((lo, top), (hi, top), lw=0.8, layer="CORTE")
    sh.line((lo, top - prof), (hi, top - prof), lw=0.2, dash=True)
    for y in (top + 8, top - prof - 12):
        sh.line((lo, y), (hi, y), lw=0.2, layer="CORTE")
        sh.line((xe, y), (xe - s * 15, y), lw=0.2, layer="CORTE")
    sh.line((xf, top + 8), (xf, top - prof - 12), lw=0.2, layer="CORTE")
    sh.line((xe - s * 15, top + 8), (xe - s * 15, top - prof - 12), lw=0.2, layer="CORTE")
    sh.line((xe, top + 8), (xe, top - prof - 12), lw=0.6, dash=True)
    sh.text((xe - s * 7.5, top - prof / 2), "doblar", 5, ha="center", va="center", rot=90)
    return lambda d, h: (xe + s * d, top - h)


def cunas():
    """Tiras que se apoyan en el ala vertical de cada brazo, vistas desde afuera."""
    W, H = 260.0, 185.0
    sh = Sheet("plantilla_cunas", "Cunas: brazos de las tres bandejas", W, H)
    x0, L = 25.0, 225.0
    prof = G.CUNA_LEG
    magnet = G.CUNA_DEPTH / 2 + MAGNET_FROM_AXIS  # desde el extremo del fondo
    for top, title, holes, note in (
        (H - 30, "Brazo del lado del husillo (visto desde afuera)", CUNA_HOLES,
         "Extremo del FONDO: doblar la solapa sobre la cara exterior del travesaño"),
        (H - 82, "Brazo opuesto (visto desde afuera)", CUNA_HOLES[-1:],
         "Cualquier extremo: el eje va en el centro del brazo"),
    ):
        Q = strip(sh, x0, top, L)
        sh.text((x0, top + 11), title, 8, bold=True)
        sh.text((x0 + 160, top + 1.5), "borde superior del ala: apoyar aquí", 5, va="bottom")
        sh.text((x0 + 160, top - prof - 2), "borde inferior del ala (%s mm)" % fmt(prof), 5, va="top")
        sh.text((x0, top - prof - 15), note, 5.5, va="top")
        for d, name, where, dia, from_top in holes:
            c = Q(d, from_top)
            sh.hole(c, dia)
            sh.text((c[0], top + 3.5), "%s · %s mm" % (name, fmt(d)), 5.5, ha="center", va="bottom")
            sh.text((c[0], top - prof - 3), where, 5, ha="center", va="top")
        if len(holes) > 1:  # planchuela del perno del carro, solo en la cuna superior
            w = G.CARRIAGE_PLATE[0]
            a, b = Q(CARRO_PLATE_AT - w / 2, prof), Q(CARRO_PLATE_AT + w / 2, -8)
            sh.rect(min(a[0], b[0]), a[1], max(a[0], b[0]), b[1], lw=0.4, layer="AGUJEROS")
            c = Q(CARRO_PLATE_AT, prof / 2)
            sh.line((c[0], a[1]), (c[0], b[1]), lw=0.15, dash=True)
            sh.text((c[0] + w / 2 + 2, top + 3.5), "Planchuela del perno del carro · %s mm"
                    % fmt(CARRO_PLATE_AT), 5.5, ha="left", va="bottom")
            sh.text((c[0] + w / 2 + 2, top - prof - 3), "soldada, solo cuna superior", 5, ha="left", va="top")
        if len(holes) > 1:  # imán de los reed, solo en la cuna superior
            c = Q(magnet, MAGNET_FROM_TOP)
            Lm, Bm = REED_BODY[0], REED_BODY[1]
            sh.rect(c[0] - Lm / 2, c[1] - Bm / 2, c[0] + Lm / 2, c[1] + Bm / 2, lw=0.4, layer="AGUJEROS")
            cross(sh, c, 5)
            sh.text((c[0], top + 3.5), "Imán de los reed · %s mm" % fmt(magnet), 5.5, ha="center", va="bottom")
            sh.text((c[0], top - Bm - 1.5), "solo cuna superior", 5, ha="center", va="top")

    tx = x0
    sh.text((tx, 60), "LibreIncu v3 · Plantilla de perforación", 7, bold=True)
    sh.text((tx, 54), sh.title, 8, bold=True)
    for i, s in enumerate((
        "Muñón: agujero Ø%s, centro a %s mm del borde inferior del ala (%s del superior)."
        % (fmt(CUNA_HOLE_D), fmt(G.CUNA_HOLE_FROM_BOTTOM), fmt(CUNA_HOLE_FROM_TOP)),
        "Tornillo de la varilla: agujero Ø%s, centro a %s mm del borde inferior (%s del superior)."
        % (fmt(G.LINK_HOLE_DIAMETER), fmt(G.LINK_HOLE_FROM_BOTTOM), fmt(LINK_HOLE_FROM_TOP)),
        "Muñones: barra Ø8 soldada, de %s mm del lado del husillo y %s mm del lado opuesto (largo total,"
        % (fmt(G.STUB_LENGTHS["derecha"]), fmt(G.STUB_LENGTHS["izquierda"])),
        "con los %s del ala); terminan dentro del KFL08, a %s del lateral."
        % (fmt(G.STEEL_THICKNESS), fmt(G.stub_end_gap("derecha"))),
        "Varilla: tornillo M4 × %s con la cabeza adentro de la cuna, ajustado al ala con tuerca."
        % fmt(G.LINK_SCREW[1]),
        "Perno del carro: soldado a una planchuela de %s × %s que lo sube %s mm sobre los agujeros."
        % (fmt(G.CARRIAGE_PLATE[0]), fmt(G.CARRIAGE_PLATE[1]), fmt(G.CARRIAGE_PIN_RISE)),
        "Distancias desde el extremo, brazo de %s mm." % fmt(G.CUNA_DEPTH),
        "Si el brazo mide otra cosa, el eje va en el centro.",
        "Imán de los reed: centro a %s mm del eje hacia el fondo, canto contra el borde superior."
        % fmt(-MAGNET_FROM_AXIS),
        "Escala 1:1 — imprimir a tamaño real · %s %s" % (VERSION, FECHA),
    )):
        sh.text((tx, 48 - 4.5 * i), s, 5.5)
    sh.line((x0 + 140, 5), (x0 + 240, 5), lw=0.5)
    for i in range(11):
        sh.line((x0 + 140 + 10 * i, 5), (x0 + 140 + 10 * i, 7 if i % 5 else 8.5), lw=0.3)
    sh.text((x0 + 190, 10), "Verificar: 100 mm", 6, ha="center")
    return sh


def chapa_ventilador():
    """Desarrollo de la chapa soporte del ventilador (LI150-V3-05-01) visto desde arriba, borde bajo abajo.

    La pieza es simétrica a lo ancho: plegando las pestañas hacia el lado opuesto queda la misma chapa
    dada vuelta, así que la plantilla se pega en cualquier cara.
    """
    Wt, L, tab = G.FAN_SUPPORT_WIDTH, G.FAN_SUPPORT_LENGTH, FAN_TAB
    s_cut, _ = fan_tab_cut()
    sh = Sheet("plantilla_chapa_ventilador", "Chapa soporte del ventilador (LI150-V3-05-01)", Wt, L)
    poly(sh, [(0, 0), (Wt, 0), (Wt, s_cut), (Wt - tab, L), (tab, L), (0, s_cut)], lw=0.8, layer="CORTE")
    for u, sgn in ((tab, 1), (Wt - tab, -1)):
        sh.line((u, 0), (u, L), lw=0.4, dash="-.", layer="PLEGADO")
        sh.text((u + sgn * 3.5, (L / 2 + 5 * L / 6) / 2), "PLEGAR 90° — línea de trazo y punto", 6,
                ha="center", va="center", rot=90, bold=True)
        sh.text((u - sgn * tab / 2, (L / 2 + 5 * L / 6) / 2), "pestaña de %s" % fmt(tab), 5,
                ha="center", va="center", rot=90)
        sh.line((u - sgn * tab, s_cut), (u - sgn * (tab + 6), s_cut), lw=0.3, layer="REFERENCIA")

    # Abertura del ventilador, corrida hacia el borde bajo para librar el techo
    fc = (Wt / 2, L / 2 - G.FAN_SHIFT_DOWN)
    r = G.FAN_DIAMETER / 2
    sh.circle(fc, G.FAN_DIAMETER, lw=0.8, layer="CORTE")
    cross(sh, fc, 8)  # centro para el compás o el punzón
    for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):  # cuadrantes de la circunferencia
        sh.line((fc[0] + dx * (r - 4), fc[1] + dy * (r - 4)), (fc[0] + dx * (r + 6), fc[1] + dy * (r + 6)),
                lw=0.15)
    sh.text((fc[0], fc[1] + 42), "ABERTURA DEL VENTILADOR", 8, ha="center", va="center", bold=True)
    sh.text((fc[0], fc[1] + 34), "Ø%s — cortar sobre la línea gruesa" % fmt(G.FAN_DIAMETER), 7,
            ha="center", va="center")
    sh.text((fc[0], fc[1] - 30), "Centro al medio del ancho,\na %s del borde bajo.\n\nAgujeros del ventilador: "
            "apoyarlo\ncentrado en la abertura y\nmarcarlos con él." % fmt(fc[1]), 6, ha="center", va="center")

    # Tornillos de las pestañas al lateral (marcas V de las plantillas de los laterales)
    for i, f in enumerate(FAN_SCREW_FRACTIONS, start=1):
        for u, sgn in ((tab / 2, 1), (Wt - tab / 2, -1)):
            sh.hole((u, f * L), SHEET_HOLE)
            sh.text((u + sgn * (tab / 2 + 2), f * L), "V%d" % i, 6, ha="left" if sgn > 0 else "right",
                    va="center", bold=True)

    sh.text((Wt / 2, 3), "BORDE BAJO (hacia el fondo) — cortar sobre la línea gruesa", 7, ha="center",
            va="bottom", bold=True)
    sh.text((Wt / 2, L - 3), "BORDE ALTO (contra el techo, hacia la puerta)", 7, ha="center", va="top",
            bold=True)

    sh.title_block(26.0, L - 18, [
        "Chapa de 0,5 mm, 1 u. Pegar la plantilla sobre la chapa, en cualquier cara (cinta o adhesivo en aerosol).",
        "1. Cortar el contorno por la línea gruesa: las pestañas terminan en diagonal desde la marca a %s"
        % fmt(s_cut),
        "    del borde bajo hasta el pliegue, en el borde alto.",
        "2. Abertura Ø%s: agujero de arranque adentro y cortar con tijera de chapa o caladora."
        % fmt(G.FAN_DIAMETER),
        "3. V1 a V3: punzonar en cada cruz y perforar Ø%s (autoperforante 4,2 × 13 al lateral)." % fmt(SHEET_HOLE),
        "4. Sacar el papel y plegar las dos pestañas 90° hacia el mismo lado, sobre las líneas de trazo",
        "    y punto. Montada, las pestañas suben contra los laterales.",
    ], kind="corte y perforación")

    a = G.FAN_SUPPORT_ANGLE
    notes = [
        ("Medidas para verificar el corte", True),
        ("Ancho %s = cámara %s y dos pestañas de %s." % (fmt(Wt), fmt(G.CHAMBER_WIDTH), fmt(tab)), False),
        ("Alto %s en el centro; las pestañas, de %s a %s en diagonal." % (fmt(L), fmt(s_cut), fmt(L)), False),
        ("V1, V2 y V3 a %s, %s y %s del borde bajo, a %s del borde de la pestaña."
         % tuple([fmt(f * L) for f in FAN_SCREW_FRACTIONS] + [fmt(tab / 2)]), False),
        ("Abertura corrida %s hacia el borde bajo desde el centro de la chapa." % fmt(G.FAN_SHIFT_DOWN), False),
        ("", False),
        ("Montada", True),
        ("Borde alto contra el techo, a %s de la puerta; borde bajo a %s de la"
         % (fmt(G.FAN_UPPER_FROM_DOOR), fmt(G.FAN_LOWER_FROM_DOOR)), False),
        ("puerta y %s del techo (%s°). Agujeros de los laterales: plantillas" % (fmt(G.FAN_LOWER_FROM_ROOF), fmt(a)),
         False),
        ("de los laterales, parte superior, marcas V. Plano LI150-V3-05-01.", False),
    ]
    x, y = Wt - tab - 113.0, L - 26  # notas y verificación enteras en la hoja C del mosaico A4
    for s, bold in notes:
        sh.text((x, y), s, 6.5 if bold else 5.5, bold=bold)
        y -= 4.5
    sh.scale_check(x, 12.0, square=(0, 10))
    return sh


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for old in os.listdir(OUT_DIR):
        if old.startswith("plantilla_"):
            os.remove(os.path.join(OUT_DIR, old))
    sheets = [lateral_superior(True), lateral_inferior(True), lateral_superior(False), lateral_inferior(False),
              techo(), cunas(), chapa_ventilador()]
    for sh in sheets:
        base = os.path.join(OUT_DIR, sh.name)
        sh.write_pdf_full(base + "_1a1.pdf")
        n = sh.write_pdf_tiles(base + "_A4.pdf")
        sh.write_dxf(base + ".dxf")
        print("%s: %g × %g mm, %d hoja(s) A4" % (sh.name, sh.w, sh.h, n))
    for n, func, incl, c in reed_positions():
        print("Reed %s (%s): %s del fondo, %s del techo, inclinado %s°"
              % (n, func, fmt(c[0]), fmt(G.CHAMBER_HEIGHT - c[1]), fmt(incl)))
    for i, (_, c) in enumerate(deflector_tabs(), start=1):
        print("Deflector D%d: %s del fondo, %s del piso" % (i, fmt(c[0]), fmt(c[1])))


if __name__ == "__main__":
    main()
