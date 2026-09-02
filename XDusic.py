"""MyApp desktop launcher: embedded webview + local audio backend."""
from http.server import ThreadingHTTPServer
from pathlib import Path
import os
import sys
import threading
import time

if getattr(sys, "frozen", False):
    ROOT = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
else:
    ROOT = Path(__file__).resolve().parent / "XDusic"
sys.path.insert(0, str(ROOT))

from paths import data_root, resource_path
from server import Handler


def main() -> int:
    if sys.platform == "win32":
        fixed_webview = resource_path("WebView2")
        if fixed_webview.exists():
            os.environ["WEBVIEW2_BROWSER_EXECUTABLE_FOLDER"] = str(fixed_webview)
        os.environ["WEBVIEW2_USER_DATA_FOLDER"] = str(data_root() / "WebView2Data")

    try:
        import webview
    except ImportError:
        raise SystemExit("pywebview is required for the desktop application")

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, name="backend", daemon=True).start()
    port = server.server_address[1]
    url = f"http://127.0.0.1:{port}/XDusic.html"
    window = webview.create_window("MyApp", url, width=1200, height=780, min_size=(700, 520), resizable=True)

    def stop_backend():
        threading.Thread(target=server.shutdown, daemon=True).start()

    window.events.closed += stop_backend
    try:
        webview.start(storage_path=str(data_root() / "webview"), private_mode=False, debug=False)
    finally:
        server.shutdown()
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
