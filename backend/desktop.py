"""
Training App — lanzador de escritorio.

Arranca la API (Flask) en un puerto local libre, sirve el frontend compilado desde
el mismo servidor y lo muestra en una ventana nativa (pywebview + Edge WebView2).
Al cerrar la ventana se cierra todo.

Los datos se guardan en %LOCALAPPDATA%\\TrainingApp\\training.db
(se puede cambiar con la variable de entorno GYM_DATA_DIR).

Uso en desarrollo (con el frontend ya compilado):
    set GYM_FRONTEND_DIR=..\\..\\personal-gym-tracker-front\\frontend\\dist
    python desktop.py
"""
import logging
import os
import socket
import sys
import threading
import traceback

APP_NAME = 'Training App'
BASE_DIR = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.environ.get('GYM_DATA_DIR') or os.path.join(
    os.environ.get('LOCALAPPDATA') or os.path.expanduser('~'), 'TrainingApp')
os.makedirs(DATA_DIR, exist_ok=True)

# Configuración que app.py lee al importarse
os.environ['GYM_DATA_DIR'] = DATA_DIR
if getattr(sys, 'frozen', False) or not os.environ.get('GYM_FRONTEND_DIR'):
    os.environ['GYM_FRONTEND_DIR'] = os.path.join(BASE_DIR, 'static')

logging.basicConfig(filename=os.path.join(DATA_DIR, 'training-app.log'), level=logging.WARNING,
                    format='%(asctime)s %(levelname)s %(message)s')
logging.getLogger('werkzeug').setLevel(logging.WARNING)  # sin registro de cada petición


def message_box(text: str) -> None:
    try:
        import ctypes
        ctypes.windll.user32.MessageBoxW(None, text, APP_NAME, 0x10)
    except Exception:  # pragma: no cover - fuera de Windows
        print(text, file=sys.stderr)


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def main() -> None:
    from werkzeug.serving import make_server
    from app import app

    port = free_port()
    server = make_server('127.0.0.1', port, app, threaded=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    import webview
    webview.create_window(APP_NAME, f'http://127.0.0.1:{port}/', width=1320, height=860,
                          min_size=(380, 600), background_color='#0e0f10')
    webview.start(private_mode=False, storage_path=os.path.join(DATA_DIR, 'webview'))
    server.shutdown()


if __name__ == '__main__':
    try:
        main()
    except Exception:
        logging.error(traceback.format_exc())
        message_box('No se pudo iniciar Training App.\n\n'
                    'Si el problema persiste, instala o actualiza "Microsoft Edge WebView2 Runtime".\n'
                    f'Detalles en: {os.path.join(DATA_DIR, "training-app.log")}')
        sys.exit(1)
