# PyInstaller production spec for the embedded-webview build.
from pathlib import Path
from PyInstaller.utils.hooks import collect_all
from PyInstaller.building.build_main import Analysis, PYZ, EXE, COLLECT

root = Path(SPECPATH)
webview_datas, webview_binaries, webview_hidden = collect_all("webview")
webview_dir = root / "build" / "webview2"
datas = [
    (str(root / "XDusic" / "XDusic.html"), "."),
    (str(root / "XDusic" / "youtube-music.ico"), "."),
]
if webview_dir.exists():
    for item in webview_dir.rglob("*"):
        if item.is_file():
            datas.append((str(item), str(Path("WebView2") / item.relative_to(webview_dir).parent)))

a = Analysis(
    [str(root / "XDusic.py")],
    pathex=[str(root / "XDusic")],
    binaries=webview_binaries,
    datas=datas + webview_datas,
    hiddenimports=["server", "paths"] + webview_hidden,
    hookspath=[],
    runtime_hooks=[],
    excludes=["tkinter"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, a.binaries, a.datas, [],
    name="MyApp", debug=False, bootloader_ignore_signals=False,
    strip=False, upx=True, console=False,
    icon=str(root / "XDusic" / "youtube-music.ico"),
)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=True, name="MyApp")
