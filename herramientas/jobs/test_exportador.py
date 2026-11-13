"""Corre scripts/test_export_manual.py del manual. Variables: SCRIPTS, LOG."""
import importlib
import sys
import unittest

sys.path.insert(0, SCRIPTS)
for name in ('export_manual', 'test_export_manual'):
    if name in sys.modules:
        importlib.reload(sys.modules[name])
import test_export_manual

with open(LOG, 'w') as fh:
    suite = unittest.defaultTestLoader.loadTestsFromModule(test_export_manual)
    result = unittest.TextTestRunner(stream=fh, verbosity=2).run(suite)
    fh.write('\nRESUMEN ok=%s run=%d fallas=%d errores=%d\n' % (
        result.wasSuccessful(), result.testsRun, len(result.failures), len(result.errors)))
