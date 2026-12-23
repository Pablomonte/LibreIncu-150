#!/usr/bin/env python3
"""Olivia v0.2.1 — actualiza el esquemático (edición de texto) para que coincida
con el PCB: footprint de las borneras (footprints_asignados.json), valores y
campos Manufacturer/MPN (olivia_bom.json). Los DNP no se marcan en el esquemático
(no se tachan): van en el PCB, la BOM y los planos de ensamble.

Uso:  python3 actualizar_sch.py <dir_proyecto>
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from actualizar_pcb import block_end, children  # noqa: E402

PROJ = os.path.abspath(sys.argv[1])
HERE = os.path.dirname(os.path.abspath(__file__))
SCH = os.path.join(PROJ, 'olivia_v0.2.1.kicad_sch')
SPEC = json.load(open(os.path.join(HERE, 'olivia_bom.json'), encoding='utf-8'))
FPS = json.load(open(os.path.join(HERE, 'footprints_asignados.json'), encoding='utf-8'))


def placed_symbols(t):
    """(inicio, fin, referencia) de cada símbolo colocado (hijo directo de kicad_sch)."""
    out = []
    for blk_start in [i for i in range(len(t)) if t.startswith('\n\t(symbol\n\t\t(lib_id', i)]:
        st = blk_start + 2
        en = block_end(t, st)
        blk = t[st:en + 1]
        k = blk.find('(property "Reference" "')
        ref = blk[k + 23:blk.index('"', k + 23)]
        out.append((st, en, ref))
    return out


def hidden_prop(name, value, at):
    return (f'(property "{name}" "{value}"\n\t\t\t(at {at})\n\t\t\t(effects\n\t\t\t\t(font\n'
            f'\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n\t\t\t\t(hide yes)\n\t\t\t)\n\t\t)')


def set_prop_value(kids, name, value):
    for k, ch in enumerate(kids):
        if ch.startswith(f'(property "{name}" '):
            rest = ch.split('\n', 1)[1]
            kids[k] = f'(property "{name}" "{value}"\n' + rest
            return True
    return False


def main():
    t = open(SCH, encoding='utf-8').read()
    spec = {}
    for g in SPEC['groups']:
        for r in g['refs']:
            spec[r] = g
    syms = placed_symbols(t)
    by_ref = {}
    for st, en, ref in syms:
        by_ref.setdefault(ref, []).append((st, en))
    missing = [r for r in spec if r not in by_ref]
    assert not missing, f'sin símbolo: {missing}'
    dup = [r for r in spec if len(by_ref[r]) != 1]
    assert not dup, f'símbolos repetidos: {dup}'
    # editar de atrás hacia adelante para no correr los índices
    for ref in sorted(spec, key=lambda r: by_ref[r][0][0], reverse=True):
        g = spec[ref]
        st, en = by_ref[ref][0]
        blk = t[st:en + 1]
        head = blk[:blk.index('\n')]
        kids = children(blk)
        at = next(k for k in kids if k.startswith('(at ')).strip('()').split(None, 1)[1]
        at = ' '.join(at.split()[:2]) + ' 0'
        if ref in FPS:
            assert set_prop_value(kids, 'Footprint', FPS[ref]), ref
        if 'value' in g:
            assert set_prop_value(kids, 'Value', g['value']), ref
        for k, ch in enumerate(kids):
            if ch.startswith('(dnp '):
                kids[k] = '(dnp no)'
        kids = [k for k in kids if not k.startswith(('(property "Manufacturer" ', '(property "MPN" '))]
        if not g.get('dnp'):
            last = max(i for i, k in enumerate(kids) if k.startswith('(property '))
            kids[last + 1:last + 1] = [hidden_prop('Manufacturer', g['manufacturer'], at),
                                       hidden_prop('MPN', g['mpn'], at)]
        new_blk = head + ''.join('\n\t\t' + k for k in kids) + '\n\t)'
        t = t[:st] + new_blk + t[en + 1:]
    open(SCH, 'w', encoding='utf-8').write(t)
    print(f'{len(spec)} símbolos actualizados en {SCH}')


if __name__ == '__main__':
    main()
