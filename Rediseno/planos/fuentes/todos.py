"""Genera todos los planos de la v3: python3 -I planos/fuentes/todos.py

Corre los generadores en orden: los planos en PDF, la chapa ranurada (PDF y desarrollo para el despiece) y los
DXF de corte de las piezas (dxf_corte.py, en planos/corte/).
"""

import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for name in ("planos_v3", "planos_perfiles", "planos_camara", "planos_conjuntos", "chapa_ranurada", "dxf_corte"):
    runpy.run_path(os.path.join(HERE, name + ".py"), run_name="__main__")

# SHA-256 de cada PDF y DXF de corte, para el informe y para comparar regeneraciones
import glob  # noqa: E402
import hashlib  # noqa: E402

PLANOS = os.path.dirname(HERE)
rows = []
for path in sorted(glob.glob(os.path.join(PLANOS, "**", "LI150-V3-*.*"), recursive=True)):
    if path.endswith((".pdf", ".dxf")):
        rows.append("%s  %s" % (hashlib.sha256(open(path, "rb").read()).hexdigest(), os.path.relpath(path, PLANOS)))
with open(os.path.join(PLANOS, "SHA256SUMS"), "w") as fh:
    fh.write("\n".join(rows) + "\n")
print("SHA256SUMS: %d archivos" % len(rows))
