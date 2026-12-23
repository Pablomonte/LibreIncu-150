#!/usr/bin/env python3
"""Olivia v0.2.1 — actualiza el PCB a los componentes de producción (edición de texto).

- Genera en lib/Olivia.pretty los footprints de las borneras KEFA KF128-2.54 y
  Phoenix MKDS 5/2-7,62 con los pads EXACTOS de los footprints originales
  (Molex SL 171971 y GMSTBA 2,5).
- En el .kicad_pcb reemplaza, para esas borneras, el identificador de librería,
  la descripción y los gráficos (serigrafía, Fab, courtyard, modelo 3D). Los
  bloques (pad ...) no se tocan: el cobre queda idéntico por construcción.
- Carga en todos los footprints Manufacturer/MPN y valores, y marca los DNP,
  desde olivia_bom.json.

Uso:  python3 actualizar_pcb.py <dir_proyecto>
"""
import json
import math
import os
import sys
import uuid

PROJ = os.path.abspath(sys.argv[1])
HERE = os.path.dirname(os.path.abspath(__file__))
BRD = os.path.join(PROJ, 'olivia_v0.2.1.kicad_pcb')
LIB = os.path.join(PROJ, 'lib', 'Olivia.pretty')
SPEC = json.load(open(os.path.join(HERE, 'olivia_bom.json'), encoding='utf-8'))
OUT_MAP = os.path.join(HERE, 'footprints_asignados.json')

# Cuerpo (mm): margen lateral desde el pin extremo, distancia del eje de pines
# a la cara de entrada de cable (frente) y a la cara trasera.
BODY = {
    'KF128': dict(side=1.27 + 0.2, front=3.0, back=3.3,
                  name='TerminalBlock_KEFA_KF128-2.54_1x{n:02d}_P2.54mm',
                  descr='KEFA KF128-2.54 screw terminal block, {n} pos, pitch 2.54 mm (body {w:.2f} x 6.3 mm). Pads identical to Molex SL 171971 (Olivia v0.2 copper).',
                  tags='terminal block screw KEFA KF128 2.54'),
    'MKDS5': dict(side=3.81, front=7.9, back=4.6,
                  name='TerminalBlock_Phoenix_MKDS-5-{n}-7.62_1x{n:02d}_P7.62mm',
                  descr='Phoenix Contact MKDS 5/{n}-7,62 screw terminal block (2 pos: 1868076), pitch 7.62 mm, body 15.24 x 12.5 mm. Pads identical to GMSTBA 2,5 (Olivia v0.2 copper).',
                  tags='terminal block screw Phoenix MKDS 5 7.62'),
}
VARIANT = {'top': (0.0, -1.0), 'bottom': (0.0, 1.0)}   # dirección de la entrada en coords de librería


# ---------------------------------------------------------------- S-expr ----
def block_end(t, i):
    """Índice del ')' que cierra el '(' en t[i], respetando strings."""
    d, in_str, e = 0, False, i
    while e < len(t):
        c = t[e]
        if in_str:
            if c == '\\':
                e += 1
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c == '(':
            d += 1
        elif c == ')':
            d -= 1
            if d == 0:
                return e
        e += 1
    raise ValueError('paréntesis sin cerrar')


def children(block):
    """Hijos de primer nivel de un bloque '(tag ...)'."""
    i = block.index('(', 1)
    out = []
    while True:
        j = block.find('(', i)
        if j < 0:
            break
        e = block_end(block, j)
        out.append(block[j:e + 1])
        i = e + 1
    return out


def footprint_span(t, ref):
    k = t.find(f'(property "Reference" "{ref}"')
    assert k > 0, ref
    st = t.rfind('(footprint "', 0, k)
    return st, block_end(t, st)


def f4(v):
    v = round(v, 4) + 0.0
    return f'{v:g}'


def u():
    return str(uuid.uuid4())


# ------------------------------------------------------------- geometría ----
def body_geometry(fam, pad_xs, variant):
    b = BODY[fam]
    x0, x1 = min(pad_xs) - b['side'], max(pad_xs) + b['side']
    s = VARIANT[variant][1]                  # signo de y del frente
    yf, yb = s * b['front'], -s * b['back']
    return x0, x1, yf, yb, s


def graphics(fam, pad_xs, variant):
    """Gráficos en coordenadas de librería: lista de (tipo, datos)."""
    x0, x1, yf, yb, s = body_geometry(fam, pad_xs, variant)
    top, bot = min(yf, yb), max(yf, yb)
    o, c = 0.11, 0.5
    g = []

    def rect(a, b_, cc, d, w, layer):
        pts = [(a, b_), (cc, b_), (cc, d), (a, d), (a, b_)]
        for k in range(4):
            g.append(('line', pts[k], pts[k + 1], w, layer))
    rect(x0, top, x1, bot, 0.1, 'F.Fab')
    g.append(('line', (x0, yf), (x1, yf), 0.3, 'F.Fab'))            # entrada de cable
    g.append(('text', ((x0 + x1) / 2, (top + bot) / 2), 'F.Fab'))
    # Serigrafía abierta del lado trasero (ahí están las etiquetas de la placa):
    # frente con doble línea y los dos lados; el contorno completo queda en Fab.
    yfo, ybo = yf + s * o, yb - s * o
    g.append(('line', (x0 - o, yfo), (x1 + o, yfo), 0.12, 'F.SilkS'))
    g.append(('line', (x0 - o, yf - s * 0.5), (x1 + o, yf - s * 0.5), 0.12, 'F.SilkS'))
    g.append(('line', (x0 - o, yfo), (x0 - o, ybo), 0.12, 'F.SilkS'))
    g.append(('line', (x1 + o, yfo), (x1 + o, ybo), 0.12, 'F.SilkS'))
    rect(x0 - c, top - c, x1 + c, bot + c, 0.05, 'F.CrtYd')
    return g, (x0, x1, top, bot)


def effects(size, mirror, ind):
    j = f'\n{ind}\t\t(justify mirror)' if mirror else ''
    return (f'(effects\n{ind}\t\t(font\n{ind}\t\t\t(size {size} {size})\n{ind}\t\t\t(thickness 0.15)\n'
            f'{ind}\t\t){j}\n{ind}\t)')


def render(g, flipped, rot, ind):
    """S-expr de los gráficos. Volteado: (x, -y) y capas B.*; textos con ángulo absoluto."""
    def tr(p):
        return (p[0], -p[1]) if flipped else p

    def ly(layer):
        return layer.replace('F.', 'B.', 1) if flipped else layer
    out = []
    for item in g:
        if item[0] == 'line':
            _, a, b, w, layer = item
            a, b = tr(a), tr(b)
            out.append(f'(fp_line\n{ind}\t(start {f4(a[0])} {f4(a[1])})\n{ind}\t(end {f4(b[0])} {f4(b[1])})\n'
                       f'{ind}\t(stroke\n{ind}\t\t(width {f4(w)})\n{ind}\t\t(type solid)\n{ind}\t)\n'
                       f'{ind}\t(layer "{ly(layer)}")\n{ind}\t(uuid "{u()}")\n{ind})')
        else:
            _, p, layer = item
            p = tr(p)
            ang = (rot + 180) % 360 if flipped else rot     # convención de KiCad para texto en cara inferior
            out.append(f'(fp_text user "${{REFERENCE}}"\n{ind}\t(at {f4(p[0])} {f4(p[1])} {f4(ang)})\n'
                       f'{ind}\t(layer "{ly(layer)}")\n{ind}\t(uuid "{u()}")\n{ind}\t{effects(1, flipped, ind)}\n{ind})')
    return out


def transform(vec, flipped, rot_deg):
    """Vector de coords de librería a coords de placa (y hacia abajo)."""
    x, y = vec
    if flipped:
        y = -y
    a = math.radians(rot_deg)
    return (x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a))


# ---------------------------------------------------------------- librería --
def lib_footprint(fam, n, variant, pad_blocks_lib, pad_xs):
    b = BODY[fam]
    name = b['name'].format(n=n) + ('_WireEntryTop' if variant == 'top' else '_WireEntryBottom')
    g, (x0, x1, top, bot) = graphics(fam, pad_xs, variant)
    descr = b['descr'].format(n=n, w=n * 2.54 + 0.4) + (' Wire entry toward -Y.' if variant == 'top' else ' Wire entry toward +Y.')
    parts = [
        '(version 20241229)', '(generator "pcbnew")', '(generator_version "9.0")', '(layer "F.Cu")',
        f'(descr "{descr}")', f'(tags "{b["tags"]}")',
        f'(property "Reference" "REF**"\n\t\t(at {f4((x0 + x1) / 2)} {f4(top - 1.6)} 0)\n\t\t(layer "F.SilkS")\n\t\t(uuid "{u()}")\n\t\t{effects(1, False, chr(9))}\n\t)',
        f'(property "Value" "{name}"\n\t\t(at {f4((x0 + x1) / 2)} {f4(bot + 1.6)} 0)\n\t\t(layer "F.Fab")\n\t\t(uuid "{u()}")\n\t\t{effects(1, False, chr(9))}\n\t)',
        '(attr through_hole)',
    ] + render(g, False, 0, '\t') + pad_blocks_lib + ['(embedded_fonts no)']
    txt = f'(footprint "{name}"\n' + ''.join('\t' + p + '\n' for p in parts) + ')\n'
    os.makedirs(LIB, exist_ok=True)
    open(os.path.join(LIB, name + '.kicad_mod'), 'w', encoding='utf-8').write(txt)
    return name


def pad_to_lib(pad_block, flipped):
    """Bloque (pad ...) de la placa → librería: (x, -y) si está volteado, sin ángulo
    absoluto, sin red ni datos del esquemático."""
    head = pad_block[:pad_block.index('\n')]
    kids = []
    for ch in children(pad_block):
        if ch.startswith(('(net ', '(pinfunction', '(pintype', '(uuid')):
            continue
        if ch.startswith('(at '):
            v = ch[4:-1].split()
            x, y = float(v[0]), float(v[1])
            ch = f'(at {f4(x)} {f4(-y if flipped else y)})'
        kids.append(ch.replace('\n\t\t\t', '\n\t\t'))
    return head + ''.join('\n\t\t' + k for k in kids) + '\n\t)'


def circle_square(pad_block):
    """Pad circular: KiCad usa solo el diámetro x, y al cargar una librería iguala y a x.
    Se iguala también en la placa (el Molex traía 2.1 x 1.74); el cobre no cambia."""
    if ' circle\n' not in pad_block.split('\n', 1)[0] + '\n':
        return pad_block
    import re
    return re.sub(r'\(size ([\d.]+) [\d.]+\)', lambda m: f'(size {m.group(1)} {m.group(1)})', pad_block, count=1)


# ------------------------------------------------------------ propiedades --
def prop(name, value, flipped, rot, ind):
    layer = 'B.Fab' if flipped else 'F.Fab'
    return (f'(property "{name}" "{value}"\n{ind}\t(at 0 0 {f4(rot)})\n{ind}\t(unlocked yes)\n{ind}\t(layer "{layer}")\n'
            f'{ind}\t(hide yes)\n{ind}\t(uuid "{u()}")\n{ind}\t{effects(1, flipped, ind)}\n{ind})')


def set_attr(kids, dnp):
    for k, ch in enumerate(kids):
        if ch.startswith('(attr'):
            toks = ch[1:-1].split()[1:]
            if dnp:
                for t in ('exclude_from_pos_files', 'dnp'):
                    if t not in toks:
                        toks.append(t)
            order = ['smd', 'through_hole', 'board_only', 'exclude_from_pos_files', 'exclude_from_bom',
                     'allow_missing_courtyard', 'dnp', 'allow_soldermask_bridges']
            toks.sort(key=lambda t: order.index(t) if t in order else 99)
            kids[k] = '(attr ' + ' '.join(toks) + ')'
            return
    raise ValueError('sin (attr)')


# -------------------------------------------------------------------- main --
def main():
    t = open(BRD, encoding='utf-8').read()
    spec = {}
    for g in SPEC['groups']:
        for r in g['refs']:
            spec[r] = g
    entries = {k: v for k, v in SPEC['terminal_entry'].items() if not k.startswith('_')}
    assigned, made = {}, {}
    for ref in sorted(spec, key=lambda r: (r.rstrip('0123456789'), int(''.join(c for c in r if c.isdigit()) or 0))):
        g = spec[ref]
        st, en = footprint_span(t, ref)
        blk = t[st:en + 1]
        head = blk[:blk.index('\n')]
        kids = children(blk)
        layer = next(k for k in kids if k.startswith('(layer '))
        flipped = '"B.Cu"' in layer
        at = next(k for k in kids if k.startswith('(at ')).strip('()').split()
        rot = float(at[3]) if len(at) > 3 else 0.0
        fam = g.get('terminal')
        if fam:
            pads = [k for k in kids if k.startswith('(pad ')]
            pad_xs = []
            for p in pads:
                a = next(c for c in children(p) if c.startswith('(at ')).strip('()').split()
                pad_xs.append(float(a[1]))
            ex, ey = entries[ref]
            variant = next(v for v in ('top', 'bottom')
                           if sum(a * b for a, b in zip(transform(VARIANT[v], flipped, rot), (ex, ey))) > 0.5)
            key = (fam, len(pads), variant)
            if key not in made:
                made[key] = lib_footprint(fam, len(pads), variant, [pad_to_lib(circle_square(p), flipped) for p in pads], pad_xs)
            name = made[key]
            gfx = render(graphics(fam, pad_xs, variant)[0], flipped, rot, '\t\t')
            b = BODY[fam]
            descr = (b['descr'].format(n=len(pads), w=len(pads) * 2.54 + 0.4)
                     + (' Wire entry toward -Y.' if variant == 'top' else ' Wire entry toward +Y.'))
            new_kids = []
            for k in kids:
                if k.startswith(('(fp_line', '(fp_rect', '(fp_circle', '(fp_arc', '(fp_poly', '(fp_text', '(model')):
                    continue
                if k.startswith('(descr '):
                    k = f'(descr "{descr}")'
                elif k.startswith('(tags '):
                    k = f'(tags "{b["tags"]}")'
                elif k.startswith('(pad ') and gfx:
                    new_kids.extend(gfx)
                    gfx = []
                if k.startswith('(pad '):
                    k = circle_square(k)
                new_kids.append(k)
            kids = new_kids
            head = f'(footprint "Olivia:{name}"'
            assigned[ref] = f'Olivia:{name}'
        # valor
        if 'value' in g:
            for k, ch in enumerate(kids):
                if ch.startswith('(property "Value" '):
                    first, rest = ch.split('\n', 1)
                    kids[k] = f'(property "Value" "{g["value"]}"\n' + rest
        # corrimiento de textos de serigrafía (delta de placa → coords locales: R(-θ))
        for fname, (dx, dy) in SPEC.get('silk_nudge', {}).get(ref, {}).items():
            a = math.radians(rot)
            lx, ly = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)
            for k, ch in enumerate(kids):
                if ch.startswith(f'(property "{fname}" '):
                    sub = children(ch)
                    at_old = next(c for c in sub if c.startswith('(at '))
                    v = at_old[1:-1].split()[1:]
                    v[0], v[1] = f4(float(v[0]) + lx), f4(float(v[1]) + ly)
                    kids[k] = ch.replace(at_old, '(at ' + ' '.join(v) + ')', 1)
        # DNP
        set_attr(kids, g.get('dnp', False))
        # Manufacturer / MPN (no se cargan en los DNP)
        kids = [k for k in kids if not k.startswith(('(property "Manufacturer" ', '(property "MPN" '))]
        if not g.get('dnp'):
            last = max(i for i, k in enumerate(kids) if k.startswith('(property '))
            kids[last + 1:last + 1] = [prop('Manufacturer', g['manufacturer'], flipped, rot, '\t\t'),
                                       prop('MPN', g['mpn'], flipped, rot, '\t\t')]
        new_blk = head + ''.join('\n\t\t' + k for k in kids) + '\n\t)'
        t = t[:st] + new_blk + t[en + 1:]
    open(BRD, 'w', encoding='utf-8').write(t)
    json.dump(assigned, open(OUT_MAP, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    for ref, fp in assigned.items():
        print(f'{ref:4} {fp}')
    print('librería:', sorted(os.listdir(LIB)))


if __name__ == '__main__':
    main()
