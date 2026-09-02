# MyApp Windows portable build

## Detected stack

- Python launcher: `XDusic.py`
- Local Python HTTP backend: `XDusic/server.py`
- HTML/CSS/JavaScript frontend: `XDusic/XDusic.html`
- `yt-dlp` audio-only resolver and downloader
- Embedded `pywebview` desktop GUI using WebView2 on Windows
- Browser local storage for liked songs and preferences
- No database and no required environment variables

## Packaging strategy

The previous launcher opened Chromium with `--app`. It now starts a localhost backend on an OS-assigned loopback port and opens the page with `pywebview`. The GUI no longer launches Chrome, Chromium, Edge, or `webbrowser`.

PyInstaller `--onedir --windowed` is intentionally used. A fixed WebView2 runtime contains native DLLs and is large; `--onefile` would extract those files at every startup and is less reliable. The output is still completely portable: copy the entire directory, not only the EXE.

The build bundles a pinned WebView2 Fixed Version Runtime, pywebview/Python runtime, frontend resources, icon, and `yt-dlp.exe`. Audio is served directly in audio-only format, so FFmpeg is not required by the current code path.

## Build command

On a Windows 10/11 x64 build machine with Python 3.11+ and PowerShell:

```bat
build_windows_portable.bat
```

The script creates a clean `.venv-windows-build`, installs pinned dependencies from `requirements-build.txt`, downloads the pinned WebView2 Fixed Version Runtime, runs `MyApp.spec`, and verifies all required runtime files.

## Output

```text
dist/windows-portable/MyApp.exe
dist/windows-portable/yt-dlp.exe
dist/windows-portable/WebView2/...
dist/windows-portable/_internal/...
```

Copy `dist/windows-portable` to another Windows x64 PC and double-click `MyApp.exe`. Python, Node.js, Chrome, Chromium, Edge, and development tools are not required on the target machine. The fixed WebView2 runtime is bundled.

## Resource and data handling

`XDusic/paths.py` is the central path helper. Read-only assets use the source directory in development and PyInstaller's resource directory when frozen. Writable WebView2 data uses a `data` folder beside the portable EXE when writable, falling back to `%LOCALAPPDATA%\XDusic` if the EXE is placed in a protected directory.

The backend binds only to `127.0.0.1` and uses a dynamically assigned port. Static serving is limited to the frontend page; arbitrary local files are not exposed. Subprocesses use argument arrays without `shell=True`.

## Windows-specific changes

- Replaced external browser launch with embedded pywebview/WebView2.
- Added dynamic localhost port allocation.
- Added clean window-close backend shutdown.
- Added PyInstaller-safe resource/data path helpers.
- Added packaged `yt-dlp.exe` discovery.
- Added fixed WebView2 runtime download and packaging.
- Added Windows x64 icon and executable metadata through the PyInstaller spec.
- Removed dependence on Linux-only browser paths from the packaged launcher.

## CI

`.github/workflows/build-windows-portable.yml` builds on `windows-latest`, runs a startup smoke test, and uploads the complete portable directory as `MyApp-windows-x64-portable`.

## Verification limitation

This development machine is Linux, so a genuine Windows PE executable cannot be built or run here. Python syntax and the existing local backend were checked here. The Windows runner/build script is the authoritative production build and performs the executable existence, WebView2 presence, yt-dlp presence, and startup checks.
