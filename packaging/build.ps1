# Compila Training App como un único ejecutable de Windows (dist\TrainingApp.exe).
#
#   1. Compila el frontend (Vite) apuntando a la API del mismo origen (/api).
#   2. Empaqueta backend + frontend + lanzador de escritorio con PyInstaller.
#
# Uso (desde la raíz del repo del backend):
#   powershell -ExecutionPolicy Bypass -File packaging\build.ps1
#   powershell -ExecutionPolicy Bypass -File packaging\build.ps1 -Frontend C:\ruta\al\frontend
param(
    [string]$Frontend = (Join-Path $PSScriptRoot '..\..\personal-gym-tracker-front\frontend')
)
$ErrorActionPreference = 'Stop'

$Root    = Resolve-Path (Join-Path $PSScriptRoot '..')
$Backend = Join-Path $Root 'backend'
$Build   = Join-Path $Root 'build'
$Static  = Join-Path $Build 'static'
$Dist    = Join-Path $Root 'dist'
$Venv    = Join-Path $Backend 'venv'
$Python  = Join-Path $Venv 'Scripts\python.exe'

if (-not (Test-Path (Join-Path $Frontend 'package.json'))) {
    throw "No se encuentra el frontend en '$Frontend'. Pásalo con -Frontend <ruta>."
}
$Frontend = Resolve-Path $Frontend

Write-Host '==> [1/3] Compilando el frontend' -ForegroundColor Cyan
Push-Location $Frontend
try {
    if (-not (Test-Path 'node_modules')) { npm install; if ($LASTEXITCODE) { throw 'npm install falló' } }
    $env:VITE_API_URL = '/api'
    npx vite build --outDir $Static --emptyOutDir
    if ($LASTEXITCODE) { throw 'La compilación del frontend falló' }
} finally {
    Remove-Item Env:VITE_API_URL -ErrorAction SilentlyContinue
    Pop-Location
}

Write-Host '==> [2/3] Preparando el entorno de Python' -ForegroundColor Cyan
if (-not (Test-Path $Python)) { python -m venv $Venv; if ($LASTEXITCODE) { throw 'No se pudo crear el entorno virtual' } }
& $Python -m pip install -q -r (Join-Path $Backend 'requirements.txt') -r (Join-Path $Backend 'requirements-desktop.txt')
if ($LASTEXITCODE) { throw 'pip install falló' }

Write-Host '==> [3/3] Empaquetando con PyInstaller' -ForegroundColor Cyan
& $Python -m PyInstaller --noconfirm --clean --onefile --windowed `
    --name TrainingApp `
    --icon (Join-Path $PSScriptRoot 'icon.ico') `
    --paths $Backend `
    --add-data "$Static;static" `
    --distpath $Dist `
    --workpath (Join-Path $Build 'pyinstaller') `
    --specpath $Build `
    (Join-Path $Backend 'desktop.py')
if ($LASTEXITCODE) { throw 'PyInstaller falló' }

$Exe = Join-Path $Dist 'TrainingApp.exe'
Write-Host ''
Write-Host "Listo: $Exe" -ForegroundColor Green
Write-Host "Los datos se guardan en $env:LOCALAPPDATA\TrainingApp\training.db"
