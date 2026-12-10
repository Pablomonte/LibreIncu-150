#!/usr/bin/env python3
"""Cliente del bridge MCP de FreeCAD (MCP-FreeCad, XML-RPC en el puerto 9875).

Uso:
    fc_bridge.py ping
    fc_bridge.py launch                        # abre FreeCAD con el bridge y espera el ping
    fc_bridge.py exec script.py [VAR=valor ...]  # o código por stdin; menos de 30 s
    fc_bridge.py job script.py [VAR=valor ...] [--timeout 900]

Notas:
- `execute` espera la respuesta como máximo 30 s (límite del servidor). El código
  sigue corriendo en el hilo principal de FreeCAD aunque la respuesta venza.
  Para exportaciones o capturas largas usar `job`: programa el script con un
  QTimer dentro de FreeCAD, vuelve enseguida y espera un archivo de fin.
- El script ve App, Gui, FreeCAD y FreeCADGui; cada VAR=valor llega como una
  variable de texto. En `exec`, asignar `_result_` para devolver un valor.
- No ejecutar código que cierre la ventana principal: cierra FreeCAD y el bridge.
- En `job`, lo que el script imprime no vuelve al cliente: escribir resultados
  a un archivo. No llamar a sys.exit() (unittest.main() lo hace).
"""
import json
import os
import subprocess
import sys
import tempfile
import time
import xmlrpc.client

URL = os.environ.get("FREECAD_BRIDGE_URL", "http://localhost:9875")
TOKEN_FILE = os.path.expanduser("~/.config/freecad-mcp/bridge-token")
APPIMAGE = "/home/pablo/Escritorio/FreeCAD_1.1.3-Linux-x86_64-py311.AppImage"
STARTUP = "/home/pablo/repos/MCP-FreeCad/freecad/RobustMCPBridge/freecad_mcp_bridge/startup_bridge.py"

JOB_WRAPPER = r'''
import json, traceback
from PySide import QtCore
def _fc_bridge_job():
    status = {"ok": False}
    try:
        ns = {"__name__": "__fc_bridge_job__", "App": App, "Gui": Gui, "FreeCAD": App, "FreeCADGui": Gui}
        ns.update(_JOB_VARS)
        exec(compile(open(_JOB_FILE).read(), _JOB_FILE, "exec"), ns)
        status["ok"] = True
    except Exception:
        status["error"] = traceback.format_exc()
    with open(_JOB_DONE, "w") as fh:
        json.dump(status, fh)
App._fc_bridge_job = _fc_bridge_job  # mantener la referencia viva
QtCore.QTimer.singleShot(0, _fc_bridge_job)
'''


def proxy():
    return xmlrpc.client.ServerProxy(URL, allow_none=True)


def ping():
    try:
        return proxy().ping()
    except OSError:
        return None


def parse_vars(args):
    return dict(a.split("=", 1) for a in args)


def execute(code):
    token = open(TOKEN_FILE).read().strip()
    res = proxy().execute(code, token)
    sys.stdout.write(res.get("stdout") or "")
    if res.get("stderr"):
        sys.stderr.write(res["stderr"])
    if res.get("result") is not None:
        print("RESULT:", res["result"])
    if not res.get("success"):
        print(res.get("error_traceback") or res, file=sys.stderr)
        sys.exit(1)


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return
    cmd = args.pop(0)
    if cmd == "ping":
        res = ping()
        print(res or "sin respuesta")
        sys.exit(0 if res else 1)
    if cmd == "launch":
        if not ping():
            subprocess.Popen([APPIMAGE, STARTUP], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             start_new_session=True)
            for _ in range(180):
                if ping():
                    break
                time.sleep(1)
        print(ping() or "sin respuesta")
        return
    timeout = 900
    if "--timeout" in args:
        i = args.index("--timeout")
        timeout = float(args[i + 1])
        del args[i:i + 2]
    script = None
    if args and "=" not in args[0]:
        script = os.path.abspath(args.pop(0))
    variables = parse_vars(args)
    if cmd == "exec":
        code = open(script).read() if script else sys.stdin.read()
        execute("".join("%s = %r\n" % kv for kv in variables.items()) + code)
    elif cmd == "job":
        if not script:
            sys.exit("job necesita un archivo de script")
        done = tempfile.mktemp(prefix="fc_job_", suffix=".json")
        execute("_JOB_FILE = %r\n_JOB_DONE = %r\n_JOB_VARS = %r\n" % (script, done, variables) + JOB_WRAPPER)
        start = time.time()
        while not os.path.exists(done):
            if time.time() - start > timeout:
                sys.exit("job sin terminar después de %d s (sigue corriendo en FreeCAD)" % timeout)
            time.sleep(1)
        time.sleep(0.2)
        status = json.load(open(done))
        os.remove(done)
        print("job ok en %.0f s" % (time.time() - start) if status["ok"] else status["error"])
        sys.exit(0 if status["ok"] else 1)
    else:
        sys.exit("comando desconocido: " + cmd)


if __name__ == "__main__":
    main()
