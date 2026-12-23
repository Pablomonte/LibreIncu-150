#!/usr/bin/env python3
"""Olivia v0.2.1 — genera el paquete de producción desde el diseño KiCad.

Uso:  python3 exportar_produccion.py <dir_proyecto> <dir_salida>

Usa kicad-cli del flatpak de KiCad. Salida:
  gerber/ drill/ olivia_v0.2.1_CPL.csv olivia_v0.2.1_BOM.csv/.xlsx
  ensamble_superior.pdf ensamble_inferior.pdf esquematico.pdf
y verifica la coherencia BOM ↔ CPL ↔ PCB.
"""
import csv
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from actualizar_pcb import children, footprint_span  # noqa: E402

PROJ = os.path.abspath(sys.argv[1])
OUT = os.path.abspath(sys.argv[2])
HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'olivia_v0.2.1'
PCB = os.path.join(PROJ, NAME + '.kicad_pcb')
SCH = os.path.join(PROJ, NAME + '.kicad_sch')
SPEC = json.load(open(os.path.join(HERE, 'olivia_bom.json'), encoding='utf-8'))
KC = ['flatpak', 'run', f'--filesystem={OUT}', '--command=kicad-cli', 'org.kicad.KiCad']


def kc(*args):
    r = subprocess.run(KC + list(args), capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f'kicad-cli falló: {" ".join(args)}\n{r.stdout}\n{r.stderr}')


def natural(ref):
    m = re.match(r'([A-Z]+)(\d+)', ref)
    return (m.group(1), int(m.group(2))) if m else (ref, 0)


def pcb_parts():
    """Cara, tipo de montaje y DNP de cada footprint, leídos del .kicad_pcb."""
    t = open(PCB, encoding='utf-8').read()
    out = {}
    for m in re.finditer(r'\(property "Reference" "([A-Z]+\d+)"', t):
        ref = m.group(1)
        st, en = footprint_span(t, ref)
        kids = children(t[st:en + 1])
        attr = next(k for k in kids if k.startswith('(attr'))
        out[ref] = dict(
            side='Bottom' if any(k == '(layer "B.Cu")' for k in kids) else 'Top',
            mount='SMT' if ' smd' in attr else 'THT',
            dnp=' dnp' in attr,
            footprint=t[st + 12:t.index('"', st + 12)])
    return out


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    # 1. Gerber y drill
    layers = 'F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts'
    kc('pcb', 'export', 'gerbers', '--subtract-soldermask', '--layers', layers,
       '-o', os.path.join(OUT, 'gerber') + '/', PCB)
    kc('pcb', 'export', 'drill', '--format', 'excellon', '--excellon-separate-th', '--excellon-units', 'mm',
       '--generate-map', '--map-format', 'pdf', '-o', os.path.join(OUT, 'drill') + '/', PCB)
    # 2. CPL (sin DNP)
    raw_pos = os.path.join(OUT, '_pos.csv')
    kc('pcb', 'export', 'pos', '--format', 'csv', '--units', 'mm', '--side', 'both', '--exclude-dnp', '-o', raw_pos, PCB)
    rows = list(csv.DictReader(open(raw_pos, encoding='utf-8')))
    os.remove(raw_pos)
    with open(os.path.join(OUT, f'{NAME}_CPL.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['Designator', 'Value', 'Package', 'Mid X (mm)', 'Mid Y (mm)', 'Rotation', 'Layer'])
        for r in sorted(rows, key=lambda r: natural(r['Ref'])):
            w.writerow([r['Ref'], r['Val'], r['Package'], r['PosX'], r['PosY'], r['Rot'], r['Side'].capitalize()])
    cpl_refs = {r['Ref'] for r in rows}
    # 3. BOM de KiCad (sin DNP) y BOM para proveedores
    raw_bom = os.path.join(OUT, '_bom.csv')
    kc('sch', 'export', 'bom', '--fields', 'Reference,Value,Footprint,Manufacturer,MPN',
       '--labels', 'Ref,Value,Footprint,Manufacturer,MPN', '-o', raw_bom, SCH)
    kbom = {r['Ref']: r for r in csv.DictReader(open(raw_bom, encoding='utf-8'))}
    os.remove(raw_bom)
    parts = pcb_parts()
    groups = [g for g in SPEC['groups'] if not g.get('dnp')]
    dnp_groups = [g for g in SPEC['groups'] if g.get('dnp')]
    errors = []
    header = ['Item', 'Designators', 'Qty/board', 'Value', 'Description', 'Manufacturer', 'MPN',
              'Footprint', 'Mount', 'Side', 'Notes']
    lines = []
    for i, g in enumerate(sorted(groups, key=lambda g: natural(g['refs'][0])), 1):
        refs = sorted(g['refs'], key=natural)
        for r in refs:
            k = kbom.get(r)
            if not k:
                errors.append(f'{r}: falta en la BOM de KiCad')
                continue
            if (k['Manufacturer'], k['MPN']) != (g['manufacturer'], g['mpn']):
                errors.append(f'{r}: Manufacturer/MPN del esquemático no coincide con olivia_bom.json')
            if k['Footprint'] != parts[r]['footprint']:
                errors.append(f'{r}: footprint esquemático {k["Footprint"]} ≠ PCB {parts[r]["footprint"]}')
            if parts[r]['dnp']:
                errors.append(f'{r}: marcado DNP en el PCB')
        k = kbom[refs[0]]
        vals = list(dict.fromkeys(kbom[r]['Value'] for r in refs))
        lines.append([i, ', '.join(refs), len(refs), ' / '.join(vals), g['desc'], g['manufacturer'], g['mpn'],
                      k['Footprint'].split(':', 1)[1], parts[refs[0]]['mount'],
                      '/'.join(sorted({parts[r]['side'] for r in refs})), g.get('note', '')])
    mounted = {r for g in groups for r in g['refs']}
    dnp = sorted((r for g in dnp_groups for r in g['refs']), key=natural)
    if mounted != cpl_refs:
        errors.append(f'BOM ≠ CPL: solo BOM {sorted(mounted - cpl_refs)}, solo CPL {sorted(cpl_refs - mounted)}')
    # el esquemático no marca DNP: la BOM de KiCad trae todo y el DNP sale de olivia_bom.json (y del PCB)
    if set(kbom) - set(dnp) != mounted:
        errors.append(f'BOM KiCad ≠ olivia_bom.json: {sorted((set(kbom) - set(dnp)) ^ mounted)}')
    for r in dnp:
        if not parts[r]['dnp']:
            errors.append(f'{r}: debería ser DNP en el PCB')
    bom_csv = os.path.join(OUT, f'{NAME}_BOM.csv')
    with open(bom_csv, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(lines)
        w.writerow([])
        w.writerow(['DO NOT POPULATE (DNP)'])
        w.writerow(['Designators', 'Description'])
        for g in dnp_groups:
            w.writerow([', '.join(sorted(g['refs'], key=natural)), g['desc']])
    # xlsx con LibreOffice (perfil propio para no chocar con una sesión abierta)
    prof = os.path.join(OUT, '_lo_profile')
    subprocess.run(['soffice', f'-env:UserInstallation=file://{prof}', '--headless', '--infilter=CSV:44,34,76,1',
                    '--convert-to', 'xlsx:Calc MS Excel 2007 XML', '--outdir', OUT, bom_csv],
                   capture_output=True, text=True, timeout=180)
    shutil.rmtree(prof, ignore_errors=True)
    # 4. Planos de ensamble y esquemático
    common = ['--crossout-DNP-footprints-on-fab-layers', '--sketch-pads-on-fab-layers', '--include-border-title',
              '--mode-single']
    kc('pcb', 'export', 'pdf', *common, '--layers', 'F.Fab,F.Silkscreen,F.Courtyard,Edge.Cuts',
       '-o', os.path.join(OUT, 'ensamble_superior.pdf'), PCB)
    kc('pcb', 'export', 'pdf', *common, '--mirror', '--layers', 'B.Fab,B.Silkscreen,B.Courtyard,Edge.Cuts',
       '-o', os.path.join(OUT, 'ensamble_inferior.pdf'), PCB)
    kc('sch', 'export', 'pdf', '-o', os.path.join(OUT, 'esquematico.pdf'), SCH)
    # 5. archivos fijos (especificaciones, hoja de ensamble, imágenes) y zip
    est = os.path.join(HERE, 'produccion_estatico')
    for f in sorted(os.listdir(est)):
        shutil.copy2(os.path.join(est, f), OUT)
    zip_path = os.path.join(os.path.dirname(OUT), f'{NAME}_produccion')
    if os.path.exists(zip_path + '.zip'):
        os.remove(zip_path + '.zip')
    shutil.make_archive(zip_path, 'zip', OUT)
    shutil.move(zip_path + '.zip', os.path.join(OUT, f'{NAME}_produccion.zip'))
    # 6. resumen
    print(f'BOM: {len(lines)} líneas, {len(mounted)} piezas por placa | CPL: {len(cpl_refs)} | DNP: {", ".join(dnp)}')
    if errors:
        print('ERRORES:'); [print(' -', e) for e in errors]
        sys.exit(1)
    print('coherencia BOM ↔ CPL ↔ esquemático ↔ PCB: OK')


if __name__ == '__main__':
    main()
