"""Genera docs/inventario.md del manual desde la lista R de despiece_v3_xlsx.py.

Uso: python3 inventario_md.py [salida.md]  (por defecto, docs/inventario.md de este repositorio)
"""
import sys
import unicodedata
from pathlib import Path

from despiece_v3_xlsx import R

DST = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent.parent / "docs" / "inventario.md")


def cant(c, uni):
    if c is None:
        return "**a definir**"
    n = ("%g" % c).replace(".", ",")
    return n + (" " + uni if uni else "")


def detalle(mat):
    mat = mat.strip()
    if mat.startswith("Comercial"):
        mat = mat[len("Comercial"):].lstrip(" ,;").strip()
        mat = mat[1:-1] if mat.startswith("(") and mat.endswith(")") else mat
    return (mat[:1].upper() + mat[1:]).replace("|", "/")


secs = []
for item in R:
    if isinstance(item, str):
        secs.append((item, []))
    else:
        secs[-1][1].append(item)

n_items = sum(len(r) for _, r in secs)
n_sin = sum(1 for _, r in secs for it in r if it[2] is None)

out = [
    "---",
    "icon: material/format-list-checks",
    "---",
    "",
    "<!-- Generado por Rediseno/inventario_md.py desde despiece_v3_xlsx.py. No editar a mano. -->",
    "",
    "# Inventario",
    "",
    "Antes de empezar el montaje, contar las piezas de cada tabla y marcar la columna ✓. "
    "Las cantidades son para **una** incubadora y se cuentan en la unidad indicada.",
    "",
    "!!! note \"Cómo leer las tablas\"",
    "    - Cada fila es una sola pieza: si hay piezas parecidas de distinto largo, van en filas separadas.",
    "    - **a definir**: la cantidad todavía no está fijada.",
    "    - **[S]**: medida supuesta; confirmarla antes de comprar o cortar.",
    "",
    "| Sistema | Ítems |",
    "|---|---:|",
]
for name, rows in secs:
    out.append("| [%s](#%s) | %d |" % (name, unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower().replace(" ", "-"), len(rows)))
out.append("| **Total** | **%d** (%d a definir) |" % (n_items, n_sin))

for name, rows in secs:
    out += ["", "## " + name, "", "| ✓ | Cant. | Pieza | Medida / detalle |", "|:-:|--:|---|---|"]
    for it in rows:
        out.append("|   | %s | %s | %s |" % (cant(it[2], it[3]), it[1].replace("|", "/"), detalle(it[4])))

open(DST, "w").write("\n".join(out) + "\n")
print("%s: %d ítems, %d sin cantidad" % (DST, n_items, n_sin))
