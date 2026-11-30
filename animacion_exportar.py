"""Exporta el despiece a un visor HTML con la animación del volteo de bandejas.

Corre dentro de FreeCAD, con o sin interfaz, sobre el documento que genera
LibreIncu_Rediseno_Despiece.py. Los colores salen de PALETTE, por material:

    import animacion_exportar
    animacion_exportar.exportar(App.getDocument("LibreIncu_Rediseno_Despiece"))

La geometría se tesela una sola vez y se guarda dentro del HTML; el movimiento
se calcula en el navegador:

* las tres bandejas giran el mismo ángulo sobre su eje (dirección X);
* la varilla y sus rulemanes se trasladan con los tornillos de las cunas, sin girar;
* el carro y las tuercas suben y bajan lo mismo que el perno de la bandeja 3,
  que corre por la ranura.
"""

from __future__ import annotations

import base64
import json
import math
import os
import struct

import FreeCAD as App
import Part

import LibreIncu_Rediseno_Despiece as gen

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "animacion")
HTML_PATH = os.path.join(OUT_DIR, "rotacion_bandejas.html")
TEMPLATE_PATH = os.path.join(BASE_DIR, "animacion_plantilla.html")
THREE_JS_PATH = os.path.join(BASE_DIR, "vendor", "three.r128.min.js")

MAX_ANGLE = 45.0  # tope de búsqueda; el giro lo cortan los finales de carrera
CLEARANCE = 0.5  # mm entre tuerca y soporte KP08 al fijar el límite
TESSELLATION = 0.4  # mm
CARRIAGE = "carro_plegado_corredera_perno"
LINK = "varilla_de_vinculo"
WALLS = gen.FURNITURE
SCREW = "husillo_8mm_400mm"


def features(component):
    return [o for o in component.Group if o.TypeId == "Part::Feature" and not o.Shape.isNull()]


def global_shape(obj, component):
    shape = obj.Shape.copy()
    shape.Placement = component.Placement.multiply(shape.Placement)
    return shape


def display_shape(obj, component):
    """Forma a teselar. Los filetes del husillo (un toro cada uno) se cambian
    por un anillo cilíndrico: teselados dan 24.000 triángulos por filete."""
    shape = global_shape(obj, component)
    if component.Name == SCREW and len(shape.Faces) == 1:
        box = shape.BoundBox
        return Part.makeCylinder(box.XLength / 2, box.ZLength,
                                 App.Vector(box.Center.x, box.Center.y, box.ZMin))
    return shape


# Acabados: (metalicidad, rugosidad) del material de three.js.
FINISHES = {"metal": (0.35, 0.45), "mate": (0.0, 0.85), "plastico": (0.0, 0.45), "agua": (0.1, 0.15)}

# (color sRGB, opacidad, acabado) por material.
MATERIALS = {
    "pared": ("#cfd6dd", 0.14, "mate"),
    "acero": ("#9aa3ad", 1.0, "metal"),
    "acero_oscuro": ("#5f6872", 1.0, "metal"),
    "zamac": ("#bfc5cb", 1.0, "metal"),
    "aluminio": ("#d3d9df", 1.0, "metal"),
    "chapa_negra": ("#2f343a", 1.0, "mate"),
    "bronce": ("#c99a3c", 1.0, "metal"),
    "acople": ("#c8473d", 1.0, "metal"),
    "plastico_rojo": ("#d9442c", 1.0, "plastico"),
    "plastico_negro": ("#2a2e33", 1.0, "plastico"),
    "plastico_blanco": ("#eef0f2", 1.0, "plastico"),
    "madera": ("#c9a46a", 1.0, "mate"),
    "bandeja_1": ("#d99a3a", 1.0, "mate"),
    "bandeja_2": ("#e2ad50", 1.0, "mate"),
    "bandeja_3": ("#eac067", 1.0, "mate"),
    "budinera": ("#d6dce2", 0.55, "metal"),
    "chapa_impacto": ("#bcc6cf", 0.75, "metal"),
    "agua": ("#3b8fe0", 0.6, "agua"),
    "resistencia": ("#e2632a", 1.0, "mate"),
}

# Material por componente; los que tienen piezas de distinto material van en PALETTE_PIECES.
PALETTE = {
    gen.FURNITURE: "pared",
    "eje_bandeja_": "acero",
    "bandeja_": None,  # bandeja_1, _2, _3 por nivel
    "cuna_brazo_bandeja_": "acero_oscuro",
    "soporte_KL08_": "zamac",
    "husillo_8mm_400mm": "acero",
    "soporte_KP08_": "zamac",
    "acople_8x8_motor": "acople",
    "carro_plegado_corredera_perno": "chapa_negra",
    "dos_finales_de_carrera": "plastico_rojo",
    "dos_reed": "plastico_blanco",
    "varilla_de_vinculo": "acero_oscuro",
    "plenum_superior_ventilador": "aluminio",
    "deflector_inferior_bandejas_0p5mm": "aluminio",
    "fuente_calor": "acero",
    "motorreductor_SP8_18": "plastico_negro",
    "caja_tablero": "plastico_blanco",
    "caja_bomba_electrovalvula": "plastico_blanco",
}
PALETTE_PIECES = {
    "carro_plegado_corredera_perno_pieza_002": "bronce",
    "carro_plegado_corredera_perno_pieza_003": "bronce",
    "carro_plegado_corredera_perno_pieza_004": "acero",
    "plenum_superior_ventilador_pieza_002": "plastico_negro",
    "cuna_brazo_bandeja_%d_pieza_002" % gen.REED_TRAY: "plastico_blanco",  # imán de los reed
    "varilla_de_vinculo_pieza_002": "zamac",  # rulemanes
    "varilla_de_vinculo_pieza_003": "zamac",
    "varilla_de_vinculo_pieza_004": "zamac",
    "dos_reed_pieza_001": "madera",  # tacos
    "dos_reed_pieza_003": "madera",
    "fc_bandeja_agua": "budinera",
    "fc_agua_referencia": "agua",
    "fc_chapa_impacto": "chapa_impacto",
    "fc_resistencia": "resistencia",
    "fc_contraplaca": "acero_oscuro",
    "fc_fusible_termico": "plastico_negro",
    "fc_remache_fusible_1": "aluminio",
    "fc_remache_fusible_2": "aluminio",
    "motorreductor_SP8_18_pieza_001": "acero",  # brida
    "caja_bomba_electrovalvula_pieza_002": "plastico_negro",  # bomba
    "caja_bomba_electrovalvula_pieza_003": "plastico_negro",  # electroválvula
}
for _tray in range(1, len(gen.AXIS_ZS) + 1):  # tornillo, tuerca y autofrenante de la varilla
    _first = 3 if _tray == gen.REED_TRAY else 2
    for _piece in range(_first, _first + 3):
        PALETTE_PIECES["cuna_brazo_bandeja_%d_pieza_%03d" % (_tray, _piece)] = "acero"


def material_of(obj, component):
    """Nombre del material de MATERIALS para una pieza."""
    if obj.Name in PALETTE_PIECES:
        return PALETTE_PIECES[obj.Name]
    name = component.Name
    if name.startswith("bandeja_"):
        return name
    for prefix, material in PALETTE.items():
        if material and name.startswith(prefix):
            return material
    raise KeyError("Sin material para %s / %s" % (name, obj.Name))


def hex_rgb(value):
    return [int(value[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]


def is_pin(obj):
    """El perno del carro es el único cilindro macizo del conjunto."""
    return len(obj.Shape.Faces) == 3


def classify(doc):
    """Devuelve {grupo: [(objeto, componente)]}."""
    groups = {"fijo": [], "paredes": [], "varilla": [], "carro": [],
              "bandeja1": [], "bandeja2": [], "bandeja3": []}
    root = doc.getObject("despiece_libreincu")
    for component in root.Group:
        if component.TypeId != "App::Part":
            continue
        name = component.Name
        for obj in features(component):
            if name == WALLS:
                key = "paredes"
            elif name == LINK:
                key = "varilla"
            elif name == CARRIAGE:
                key = "bandeja%d" % gen.CARRIAGE_TRAY if is_pin(obj) else "carro"
            elif name.startswith(("eje_bandeja_", "bandeja_", "cuna_brazo_bandeja_")):
                key = "bandeja" + name[-1]
            else:
                key = "fijo"
            groups[key].append((obj, component))
    return groups


def pack(fmt, values):
    return base64.b64encode(struct.pack("<%d%s" % (len(values), fmt), *values)).decode("ascii")


def meshes_for(items):
    """Une las piezas de un grupo por material."""
    merged = {}
    for obj, component in items:
        points, triangles = display_shape(obj, component).tessellate(TESSELLATION)
        entry = merged.setdefault(material_of(obj, component), {"positions": [], "indices": []})
        offset = len(entry["positions"]) // 3
        for p in points:
            entry["positions"].extend((p.x, p.y, p.z))
        for a, b, c in triangles:
            entry["indices"].extend((a + offset, b + offset, c + offset))
    meshes = []
    for material, data in merged.items():
        color, opacity, finish = MATERIALS[material]
        metalness, roughness = FINISHES[finish]
        meshes.append({"material": material, "color": hex_rgb(color), "opacity": opacity,
                       "metalness": metalness, "roughness": roughness,
                       "positions": pack("f", data["positions"]), "indices": pack("I", data["indices"]),
                       "triangles": len(data["indices"]) // 3})
    return meshes


def center_yz(obj, component):
    c = global_shape(obj, component).BoundBox.Center
    return (c.y, c.z)


def kinematics(doc, groups):
    pivots = {}
    for n in (1, 2, 3):
        component = doc.getObject("eje_bandeja_%d" % n)
        pivots[n] = center_yz(features(component)[0], component)

    link_arm = (gen.LINKAGE_Y - gen.PIVOT_Y, gen.LINK_Z_OFFSET)  # tornillo de la varilla desde el eje de su bandeja

    carriage = doc.getObject(CARRIAGE)
    pin = next(o for o in features(carriage) if is_pin(o))
    pin_yz = center_yz(pin, carriage)
    pivot = pivots[gen.CARRIAGE_TRAY]
    pin_arm = (pin_yz[0] - pivot[0], pin_yz[1] - pivot[1])

    carriage_box = None
    for obj, component in groups["carro"]:
        box = global_shape(obj, component).BoundBox
        if carriage_box is None:
            carriage_box = box
        else:
            carriage_box.add(box)

    def support_box(name):
        component = doc.getObject(name)
        return global_shape(features(component)[0], component).BoundBox

    lower, upper = support_box("soporte_KP08_inferior"), support_box("soporte_KP08_superior")
    slot = gen.CARRIAGE_SLOT

    def pose(theta):
        rad = math.radians(theta)
        y = pin_arm[0] * math.cos(rad) - pin_arm[1] * math.sin(rad)
        z = pin_arm[0] * math.sin(rad) + pin_arm[1] * math.cos(rad)
        return pivot[0] + y, z - pin_arm[1]

    trip_low, trip_high = gen.limit_switch_trips()

    def limit(sign):
        theta, reason = 0.0, "tope de búsqueda de %g°" % MAX_ANGLE
        while theta < MAX_ANGLE:
            nxt = round(theta + 0.1, 1)
            pin_y, lift = pose(sign * nxt)
            if not trip_low < lift < trip_high:
                reason = "conmuta el final de carrera"
                break
            if carriage_box.ZMin + lift < lower.ZMax + CLEARANCE:
                reason = "la tuerca inferior llega al soporte KP08 de abajo"
                break
            if carriage_box.ZMax + lift > upper.ZMin - CLEARANCE:
                reason = "la tuerca superior llega al soporte KP08 de arriba"
                break
            if not slot[0] <= pin_y <= slot[1]:
                reason = "el perno llega al final de la ranura"
                break
            theta = nxt
        return theta, reason

    positive, negative = limit(1), limit(-1)
    return {
        "pivots": {str(n): list(pivots[n]) for n in pivots},
        "linkArm": list(link_arm),
        "pinArm": list(pin_arm),
        "carriageTray": gen.CARRIAGE_TRAY,
        "thetaMax": positive[0], "reasonMax": positive[1],
        "thetaMin": -negative[0], "reasonMin": negative[1],
        "liftAtMax": pose(positive[0])[1], "liftAtMin": pose(-negative[0])[1],
        "chamber": [gen.CHAMBER_WIDTH, gen.CHAMBER_DEPTH, gen.CHAMBER_HEIGHT],
        "carriageFocus": [gen.SCREW_X, gen.SCREW_Y + 40.0, gen.AXIS_ZS[gen.CARRIAGE_TRAY - 1]],
    }


def three_script(three_js_path=THREE_JS_PATH):
    """three.js embebido, para que el HTML se abra sin conexión y al compartirlo."""
    with open(three_js_path, encoding="utf-8") as fh:
        return "<script>%s</script>" % fh.read().replace("</script", "<\\/script")


def exportar(doc, three_js_path=THREE_JS_PATH):
    groups = classify(doc)
    data = {"groups": {key: meshes_for(items) for key, items in groups.items()},
            "kin": kinematics(doc, groups)}
    with open(TEMPLATE_PATH, encoding="utf-8") as fh:
        html = fh.read()
    html = html.replace("/*__THREE__*/", three_script(three_js_path))
    html = html.replace("/*__DATA__*/null", json.dumps(data, separators=(",", ":")))
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(HTML_PATH, "w", encoding="utf-8") as fh:
        fh.write(html)
    triangles = {key: sum(m["triangles"] for m in meshes) for key, meshes in data["groups"].items()}
    return {"html": HTML_PATH, "bytes": len(html), "triangulos": triangles, "kin": data["kin"]}
