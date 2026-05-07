# -*- coding: utf-8 -*-
import subprocess, sys, time, os
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

ARCHIVO = "Aplicativo.py"
proceso = None

def reiniciar():
    global proceso
    if proceso and proceso.poll() is None:
        proceso.terminate()
        proceso.wait()
    print("[*] Reiniciando", ARCHIVO, "...")
    proceso = subprocess.Popen([sys.executable, ARCHIVO])

class Handler(FileSystemEventHandler):
    def _es_objetivo(self, path):
        return os.path.basename(path) == ARCHIVO

    # VS Code guarda atomicamente: crea temp y lo renombra -> on_moved/on_closed
    def on_modified(self, event):
        if not event.is_directory and self._es_objetivo(event.src_path):
            reiniciar()

    def on_closed(self, event):
        if not event.is_directory and self._es_objetivo(event.src_path):
            reiniciar()

    def on_moved(self, event):
        if not event.is_directory and self._es_objetivo(event.dest_path):
            reiniciar()

print("[*] Vigilando cambios en", ARCHIVO, "- Presiona Ctrl+C para detener")
reiniciar()

observer = Observer()
observer.schedule(Handler(), path=".", recursive=False)
observer.start()
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("[*] Deteniendo...")
    observer.stop()
    if proceso and proceso.poll() is None:
        proceso.terminate()
observer.join()
