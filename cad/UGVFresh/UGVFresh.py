"""Run only the fresh design's builder in the active Fusion session."""
import adsk.core
import adsk.fusion
import importlib.util
import json
import pathlib
import threading
import time
import traceback

ROOT = pathlib.Path(__file__).resolve().parents[3]
WORK = ROOT / 'UGV_Fresh_2026-09-27'
TEMP = ROOT / 'tmp'
EVENT = 'UGVFresh20260927'
handlers = []
stop_event = threading.Event()

class JobHandler(adsk.core.CustomEventHandler):
    def notify(self, args):
        try:
            spec = importlib.util.spec_from_file_location('ugv_fresh_build', WORK / 'cad' / 'build.py')
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            result = module.main(adsk.core.Application.get(), WORK)
            (TEMP / 'fusion_result.json').write_text(json.dumps({'ok': True, 'result': result}, indent=2))
        except Exception:
            (TEMP / 'fusion_result.json').write_text(json.dumps({'ok': False, 'traceback': traceback.format_exc()}, indent=2))

def watch(app):
    previous = None
    while not stop_event.wait(0.5):
        path = TEMP / 'fusion_job.txt'
        if path.exists():
            token = path.read_text()
            if token != previous:
                previous = token
                app.fireCustomEvent(EVENT, '')

def run(context):
    app = adsk.core.Application.get()
    try:
        app.unregisterCustomEvent(EVENT)
    except Exception:
        pass
    event = app.registerCustomEvent(EVENT)
    handler = JobHandler()
    event.add(handler)
    handlers.append(handler)
    threading.Thread(target=watch, args=(app,), daemon=True).start()
    adsk.autoTerminate(False)
    (TEMP / 'fusion_ready.txt').write_text(app.version)

def stop(context):
    stop_event.set()
    adsk.core.Application.get().unregisterCustomEvent(EVENT)
    handlers.clear()
