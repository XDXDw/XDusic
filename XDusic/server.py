#!/usr/bin/env python3
"""Small local bridge between XDusic and YouTube via yt-dlp."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, urlparse, quote
import json
import subprocess
import sys
import shutil
from paths import resource_root

ROOT = resource_root()
YTDLP = shutil.which("yt-dlp") or shutil.which("yt-dlp.exe") or str(ROOT / "yt-dlp.exe")

def run_ytdlp(args):
    cmd = [YTDLP, "--dump-single-json", "--no-warnings", "--skip-download", *args]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=35)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "YouTube request failed")
    return json.loads(result.stdout)

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_json(self, payload, status=200):
        data = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        try:
            if parsed.path == "/api/search":
                term = query.get("q", [""])[0].strip()
                if not term: return self.send_json({"results": []})
                data = run_ytdlp([f"ytsearch8:{term}", "--flat-playlist"])
                results = [{"id": x.get("id"), "title": x.get("title", "Untitled"),
                            "artist": x.get("channel", x.get("uploader", "YouTube Music")),
                            "duration": x.get("duration_string", ""),
                            "thumbnail": x.get("thumbnail", ""),
                            "url": x.get("webpage_url") or f"https://www.youtube.com/watch?v={x.get('id')}"}
                           for x in data.get("entries", []) if x.get("id")]
                return self.send_json({"results": results})
            if parsed.path in ("/api/resolve", "/api/stream", "/api/download"):
                url = query.get("url", [""])[0]
                if not url: return self.send_json({"error": "Missing video URL"}, 400)
                result = subprocess.run([YTDLP, "--no-playlist", "-g", "-f", "bestaudio[ext=m4a]/bestaudio", url], capture_output=True, text=True, timeout=35)
                if result.returncode: raise RuntimeError(result.stderr.strip() or "Could not resolve audio")
                stream = result.stdout.strip().splitlines()[0]
                if parsed.path == "/api/stream":
                    self.send_response(302)
                    self.send_header("Location", stream)
                    self.end_headers()
                    return
                if parsed.path == "/api/download":
                    name = query.get("name", ["XDusic song"])[0][:100]
                    download = subprocess.Popen([YTDLP, "--no-playlist", "-f", "bestaudio[ext=m4a]/bestaudio", "-o", "-", url], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
                    self.send_response(200)
                    self.send_header("Content-Type", "audio/mp4")
                    self.send_header("Content-Disposition", f"attachment; filename*=UTF-8''{quote(name)}.m4a")
                    self.end_headers()
                    for chunk in iter(lambda: download.stdout.read(64 * 1024), b""):
                        self.wfile.write(chunk)
                    download.wait()
                    return
                return self.send_json({"stream": stream})
        except Exception as exc:
            return self.send_json({"error": str(exc)}, 502)
        if parsed.path in ("/", "/XDusic.html"):
            self.path = "/XDusic.html"
            return super().do_GET()
        self.send_error(404)

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
