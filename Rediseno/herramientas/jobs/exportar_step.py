"""Exporta los STEP del manual desde el FCStd congelado. Variables: SCRIPTS, SRC, OUT, MANIFEST, LOG."""
import importlib
import json
import sys
from pathlib import Path

sys.path.insert(0, SCRIPTS)
import export_manual
importlib.reload(export_manual)

src = Path(SRC)
doc = App.openDocument(str(src))
try:
    manifest = export_manual.export_document(doc, src, Path(OUT))
    Path(MANIFEST).write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    Path(LOG).write_text(json.dumps([
        {'archivo': e['archivo'], 'valido': e['valido'], 'solidos': e['step_reimportado']['solidos']}
        for e in manifest['exportaciones']], ensure_ascii=False, indent=1))
finally:
    App.closeDocument(doc.Name)
