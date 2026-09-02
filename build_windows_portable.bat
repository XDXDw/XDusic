@echo off
setlocal EnableExtensions
cd /d "%~dp0"
set "VENV=.venv-windows-build"
set "OUT=dist\windows-portable"
set "WEBVIEW_VERSION=151.0.4129.107"
set "WEBVIEW_ZIP=build\webview2.zip"

where py >nul 2>&1 || (echo ERROR: Python 3.11+ is required for building.&exit /b 1)
if not exist "%VENV%\Scripts\python.exe" py -3.11 -m venv "%VENV%"
if errorlevel 1 exit /b 1
set "PY=%CD%\%VENV%\Scripts\python.exe"
"%PY%" -m pip install --upgrade pip
"%PY%" -m pip install --requirement requirements-build.txt
if errorlevel 1 exit /b 1

if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
mkdir build\webview2
powershell -NoProfile -ExecutionPolicy Bypass -Command "Invoke-WebRequest -UseBasicParsing -Uri 'https://api.nuget.org/v3-flatcontainer/webview2.runtime.x64/%WEBVIEW_VERSION%/webview2.runtime.x64.%WEBVIEW_VERSION%.nupkg' -OutFile '%WEBVIEW_ZIP%'"
if errorlevel 1 (echo ERROR: Could not download pinned WebView2 runtime.&exit /b 1)
powershell -NoProfile -ExecutionPolicy Bypass -Command "Expand-Archive -Force '%WEBVIEW_ZIP%' 'build\webview2-expanded'; Copy-Item 'build\webview2-expanded\contentFiles\any\any\WebView2\*' 'build\webview2' -Recurse -Force"
if errorlevel 1 (echo ERROR: Could not unpack WebView2 runtime.&exit /b 1)

"%PY%" -m PyInstaller --noconfirm --clean --distpath "%CD%\build\pyinstaller-dist" --workpath "%CD%\build\pyinstaller-work" MyApp.spec
if errorlevel 1 exit /b 1
mkdir "%OUT%"
xcopy /e /i /y "build\pyinstaller-dist\MyApp\*" "%OUT%\" >nul
if not exist "%OUT%\MyApp.exe" (echo ERROR: MyApp.exe missing.&exit /b 1)
if not exist "%OUT%\WebView2\msedgewebview2.exe" for /r "%OUT%" %%F in (msedgewebview2.exe) do (if not exist "%OUT%\WebView2\msedgewebview2.exe" xcopy /e /i /y "%%~dpF*" "%OUT%\WebView2\" >nul)
if not exist "%OUT%\WebView2\msedgewebview2.exe" (echo ERROR: Fixed WebView2 runtime missing.&exit /b 1)
if not exist "%OUT%\yt-dlp.exe" copy /y "%VENV%\Scripts\yt-dlp.exe" "%OUT%\yt-dlp.exe" >nul
if not exist "%OUT%\yt-dlp.exe" (echo ERROR: yt-dlp.exe missing.&exit /b 1)

echo SUCCESS: %OUT%\MyApp.exe
echo Portable runtime is included beside the executable.
exit /b 0
