"""Corre scripts/render_manual.FCMacro sin cerrar FreeCAD. Variables: SRC, OUT, MACRO."""
import os

os.environ['LIBREINCU_FCSTD'] = SRC
os.environ['LIBREINCU_RENDER_DIR'] = OUT
os.environ['LIBREINCU_KEEP_OPEN'] = '1'
exec(compile(open(MACRO).read(), MACRO, 'exec'), {'__name__': '__macro__'})
