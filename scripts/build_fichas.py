#!/usr/bin/env python3
"""Genera el PDF de las fichas de armado desde docs/fichas-de-armado.md: una carilla A4 por ficha.

Uso:
    uv run --no-project --with markdown --with pymdown-extensions python scripts/build_fichas.py

Salida:
    docs/fichas_armado_libreincu_150.pdf

Requisitos: markdown, pymdown-extensions, Chromium (chromium o google-chrome) y pdfinfo (poppler-utils).

La misma fuente se publica en el sitio (mkdocs). El PDF usa docs/stylesheets/fuentes.css y fichas.css, más
la hoja de impresión de este script. Si una ficha no entra en una carilla, el script falla y dice cuál.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DOCS = REPO / "docs"
SRC = DOCS / "fichas-de-armado.md"
OUT = DOCS / "fichas_armado_libreincu_150.pdf"

PRINT_CSS = """
:root {
  --li-tinta: #1F3326; --li-tinta-2: #2C4A36; --li-bg: #F4EFE8; --li-surface: #EAE1D4; --li-line: #D8CBB8;
  --li-text: #1C2620; --li-muted: #5E5A4F; --li-accent: #C2653A; --li-yema: #F6BB26;
}
@page {
  size: A4;
  margin: 11mm 12mm 13mm 12mm;
  @bottom-left {
    content: "LibreIncu 150 v3 · Fichas de armado · Cotas en mm, desde adentro de la cámara";
    font: 7pt Inter, sans-serif; color: #5E5A4F;
  }
  @bottom-right {
    content: "Ficha " counter(page) " de " counter(pages);
    font: 7pt Inter, sans-serif; color: #5E5A4F;
  }
}
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; font-family: Inter, sans-serif; font-size: 9.6pt; line-height: 1.38; color: var(--li-text); }
a { color: inherit; text-decoration: none; }
p { margin: 0 0 1.5mm; }
.md-typeset > h1, .md-typeset .fichas-intro { display: none; }
.md-typeset .ficha { break-after: page; break-inside: auto; border: 0; border-radius: 0; padding: 0; margin: 0;
  background: none; }
.md-typeset .ficha:last-of-type { break-after: auto; }
.md-typeset .ficha h2 { font-family: Fraunces, serif; font-weight: 500; font-size: 21pt; line-height: 1.15;
  margin: 0 0 1mm; padding-bottom: 1.6mm; border-bottom: 2px solid var(--li-accent); }
.md-typeset .ficha h2 a.headerlink { display: none; }
.md-typeset .ficha-meta { font-size: 8.2pt; margin: 0 0 2.5mm; }
.md-typeset .ficha-h { font-size: 7.8pt; margin: 3.5mm 0 1.2mm; }
.md-typeset .ficha-grid { gap: 0 6mm; }
.md-typeset .ficha ul, .md-typeset .ficha ol { padding-left: 4.5mm; margin: 0 0 1.5mm; }
.md-typeset .ficha li { margin-bottom: 0.9mm; }
.md-typeset .ficha-fig { margin: 3mm 0 0; break-inside: avoid; }
.md-typeset .ficha-fig img { max-height: 105mm; border-radius: 4px; }
.md-typeset .ficha-fig-alta img { max-height: 120mm; }
.md-typeset .ficha-fig-media img { max-height: 88mm; }
.md-typeset .ficha-col .ficha-fig img { max-height: 125mm; }
.md-typeset .ficha-pie { font-size: 7.8pt; margin-top: 1.2mm; }
.md-typeset .ficha table { border-collapse: collapse; width: 100%; font-size: 8.6pt; margin: 2.5mm 0;
  break-inside: avoid; }
.md-typeset .ficha th { background: var(--li-surface); text-align: left; font-weight: 600; }
.md-typeset .ficha th, .md-typeset .ficha td { padding: 0.8mm 1.8mm; border-bottom: 0.6px solid var(--li-line); }
.md-typeset .ficha-ojo { font-size: 9pt; margin: 2.5mm 0 0; padding: 1.8mm 3mm; break-inside: avoid; }
.md-typeset .task-list { list-style: none; padding-left: 0; }
.md-typeset .task-list-item input { appearance: none; -webkit-appearance: none; width: 3.1mm; height: 3.1mm;
  margin: 0 2.2mm 0 0; vertical-align: -0.6mm; border: 1.1px solid var(--li-tinta); border-radius: 0.6mm;
  background: #fff; }
.md-typeset .ficha .task-list-item { padding-left: 5.3mm; text-indent: -5.3mm; margin-bottom: 1.2mm; }
"""


def find_chromium() -> str:
    for name in ("chromium", "chromium-browser", "google-chrome", "google-chrome-stable"):
        path = shutil.which(name)
        if path:
            return path
    sys.exit("Falta Chromium (chromium o google-chrome).")


def convert(text: str) -> str:
    import markdown

    md = markdown.Markdown(extensions=["tables", "sane_lists", "attr_list", "md_in_html", "pymdownx.tasklist"])
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)  # front matter de MkDocs
    return md.convert(text)


def page_html(body: str) -> str:
    base = DOCS.as_uri() + "/"
    return (
        '<!DOCTYPE html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n'
        f'<base href="{base}">\n<title>Fichas de armado · LibreIncu 150</title>\n'
        '<link rel="stylesheet" href="stylesheets/fuentes.css">\n'
        '<link rel="stylesheet" href="stylesheets/fichas.css">\n'
        f"<style>{PRINT_CSS}</style>\n</head>\n<body>\n"
        f'<article class="md-typeset">\n{body}\n</article>\n</body>\n</html>\n'
    )


def print_pdf(chromium: str, html: str, out: Path) -> int:
    """Imprime el HTML a PDF y devuelve la cantidad de páginas."""
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "fichas.html"
        src.write_text(html, encoding="utf-8")
        r = subprocess.run(
            [chromium, "--headless", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=10000",
             "--run-all-compositor-stages-before-draw", f"--print-to-pdf={out}", src.as_uri()],
            capture_output=True, text=True,
        )
    if r.returncode != 0 or not out.exists():
        sys.exit(f"Chromium no pudo imprimir:\n{r.stderr}")
    info = subprocess.run(["pdfinfo", str(out)], capture_output=True, text=True, check=True).stdout
    return int(re.search(r"^Pages:\s+(\d+)", info, re.M).group(1))


def main() -> None:
    if not shutil.which("pdfinfo"):
        sys.exit("Falta pdfinfo (poppler-utils).")
    chromium = find_chromium()
    body = convert(SRC.read_text(encoding="utf-8"))
    sections = re.findall(r'<section class="ficha[^"]*">.*?</section>', body, flags=re.S)
    if not sections:
        sys.exit(f"No hay fichas en {SRC.relative_to(REPO)}.")

    pages = print_pdf(chromium, page_html(body), OUT)
    if pages == len(sections):
        print(f"{OUT.relative_to(REPO)}: {pages} fichas, una por carilla.")
        return

    # Alguna ficha desborda: imprimir cada una sola para decir cuál.
    with tempfile.TemporaryDirectory() as tmp:
        largas = []
        for section in sections:
            n = print_pdf(chromium, page_html(section), Path(tmp) / "una.pdf")
            if n > 1:
                title = re.search(r"<h2[^>]*>(.*?)</h2>", section, flags=re.S)
                largas.append(f"  {re.sub(r'<[^>]+>', '', title.group(1)).strip() if title else '?'}: {n} carillas")
    sys.exit(f"{OUT.relative_to(REPO)} tiene {pages} carillas para {len(sections)} fichas.\n" + "\n".join(largas))


if __name__ == "__main__":
    main()
