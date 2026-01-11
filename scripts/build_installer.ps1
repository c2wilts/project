$ErrorActionPreference = "Stop"

$root = Resolve-Path "$PSScriptRoot/.."
Set-Location $root

if (-not (Get-Command pyinstaller -ErrorAction SilentlyContinue)) {
  Write-Error "PyInstaller not found. Install with: pip install pyinstaller"
}

if (-not (Get-Command makensis -ErrorAction SilentlyContinue)) {
  Write-Error "NSIS (makensis) not found. Install NSIS and ensure makensis is on PATH."
}

pyinstaller --name CCTVServer --onefile --add-data "cctv_server/templates;templates" --add-data "cctv_server/static;static" cctv_server/__main__.py

$installerScript = Join-Path $root "installer\cctv_server.nsi"
makensis $installerScript
