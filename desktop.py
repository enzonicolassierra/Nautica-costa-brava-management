"""Aplicación de escritorio Costa Brava Management."""
import os, sys, threading, time
from pathlib import Path
import uvicorn
import webview

# En modo instalado, la base de datos se conserva en el perfil del usuario.
app_data = Path(os.environ.get("APPDATA", str(Path.home()))) / "CostaBravaManagement"
app_data.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("COSTA_BRAVA_DATA", str(app_data))
os.environ.setdefault("HOST", "127.0.0.1")
os.environ.setdefault("PORT", "8765")
os.environ.setdefault("COOKIE_SECURE", "0")
from app import app

def run_server():
    uvicorn.run(app, host="127.0.0.1", port=8765, log_level="error", access_log=False)

if __name__ == "__main__":
    threading.Thread(target=run_server, daemon=True).start()
    time.sleep(1.5)
    webview.create_window("Costa Brava Management", "http://127.0.0.1:8765", width=1440, height=920, min_size=(980, 650))
    webview.start()
