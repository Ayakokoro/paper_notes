@echo off
setlocal
cd /d "%~dp0"
if exist "%APPDATA%\fnm\aliases\default\node.exe" set "PATH=%APPDATA%\fnm\aliases\default;%PATH%"
where.exe node.exe >nul 2>nul
if errorlevel 1 (
  echo Node.js was not found. Install Node.js LTS or set the fnm default version.
  pause
  exit /b 1
)
if not exist "node_modules\vitepress\bin\vitepress.js" (
  echo Run pnpm.cmd install --frozen-lockfile first.
  pause
  exit /b 1
)
powershell.exe -NoProfile -Command "try { $s = Invoke-WebRequest -UseBasicParsing -Uri http://127.0.0.1:5173/mark.svg -TimeoutSec 2; if ([Text.Encoding]::UTF8.GetString($s.RawContentStream.ToArray()).Trim() -eq (Get-Content -Raw -LiteralPath 'docs\public\mark.svg').Trim()) {exit 0} } catch {} exit 1"
if not errorlevel 1 (
  start "" "http://127.0.0.1:5173/"
  exit /b 0
)
echo Paper Notes - keep this window open while reading. Press Ctrl+C to stop.
node "node_modules\vitepress\bin\vitepress.js" dev docs --host 127.0.0.1 --port 5173 --open
if errorlevel 1 pause
