#!/usr/bin/env python3
"""Compara dos juegos de Gerber/drill exportados con kicad-cli.

Uso: python3 comparar_cobre.py <dir_a> <dir_b> [capas...]
Cada dir tiene gerber/ y drill/. Se ignoran comentarios y atributos de cabecera
(G04, %TF, %TA, %TO, %TD). Imprime IDÉNTICO o las diferencias por capa.
"""
import collections
import os
import re
import sys

a_dir, b_dir = sys.argv[1], sys.argv[2]
layers = sys.argv[3:] or ['F_Cu', 'B_Cu', 'F_Mask', 'B_Mask', 'F_Paste', 'B_Paste', 'Edge_Cuts']


def norm(path):
    out = []
    for line in open(path, encoding='utf-8', errors='replace').read().splitlines():
        if line.startswith(('G04', '%TF.', '%TA.', '%TO.', '%TD', ';')):
            continue
        out.append(line)
    return out


def ops(lines):
    ap, cur, x, y = {}, None, None, None
    out = collections.Counter()
    for line in lines:
        m = re.match(r'%ADD(\d+)(.*)\*%', line)
        if m:
            ap[m.group(1)] = m.group(2)
            continue
        m = re.match(r'^D(\d{2,})\*$', line)
        if m:
            cur = ap.get(m.group(1), m.group(1))
            continue
        m = re.match(r'^(?:X(-?\d+))?(?:Y(-?\d+))?(?:I-?\d+J-?\d+)?D0([123])\*$', line)
        if m:
            x = m.group(1) or x
            y = m.group(2) or y
            out[(cur, x, y, m.group(3))] += 1
    return out


ok = True
for layer in layers:
    pa = os.path.join(a_dir, 'gerber', f'v-{layer}.gbr')
    pb = os.path.join(b_dir, 'gerber', f'v-{layer}.gbr')
    la, lb = norm(pa), norm(pb)
    if la == lb:
        print(f'{layer:10} IDÉNTICO')
        continue
    oa, ob = ops(la), ops(lb)
    if oa == ob:
        print(f'{layer:10} misma geometría (difiere solo el orden/formato)')
        continue
    ok = False
    print(f'{layer:10} DIFIERE: {sum((oa - ob).values())} ops solo en A, {sum((ob - oa).values())} solo en B')
for f in ('PTH', 'NPTH'):
    pa = os.path.join(a_dir, 'drill', f'v-{f}.drl')
    pb = os.path.join(b_dir, 'drill', f'v-{f}.drl')
    same = norm(pa) == norm(pb)
    ok &= same
    print(f'{f:10} {"IDÉNTICO" if same else "DIFIERE"}')
print('RESULTADO:', 'cobre, máscara, pasta, contorno y agujeros IDÉNTICOS' if ok else 'HAY DIFERENCIAS')
sys.exit(0 if ok else 1)
