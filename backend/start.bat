@echo off
REM Script para iniciar el backend en Windows

echo.
echo ====================================
echo  Gym Progress Backend - Windows
echo ====================================
echo.

REM Verificar si Python está instalado
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python no está instalado o no está en el PATH
    echo Descarga Python desde https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/3] Verificando/Creando entorno virtual...
if not exist venv (
    python -m venv venv
    echo Entorno virtual creado
) else (
    echo Entorno virtual ya existe
)

echo.
echo [2/3] Activando entorno virtual...
call venv\Scripts\activate.bat

echo.
echo [3/3] Instalando dependencias...
pip install -q -r requirements.txt

echo.
echo ====================================
echo  ✓ Iniciando servidor
echo ====================================
echo.
echo El servidor estará disponible en:
echo   http://localhost:5000
echo.
echo API Base URL:
echo   http://localhost:5000/api
echo.
echo Health Check:
echo   http://localhost:5000/api/health
echo.
echo Presiona Ctrl+C para detener el servidor
echo.

python app.py

pause
