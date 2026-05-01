#!/bin/bash

# Script para iniciar el backend en macOS/Linux

echo ""
echo "===================================="
echo "  Gym Progress Backend - Unix"
echo "===================================="
echo ""

# Verificar si Python está instalado
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python3 no está instalado"
    echo "Instálalo con: brew install python3 (macOS) o apt-get install python3 (Linux)"
    exit 1
fi

echo "[1/3] Verificando/Creando entorno virtual..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "Entorno virtual creado"
else
    echo "Entorno virtual ya existe"
fi

echo ""
echo "[2/3] Activando entorno virtual..."
source venv/bin/activate

echo ""
echo "[3/3] Instalando dependencias..."
pip install -q -r requirements.txt

echo ""
echo "===================================="
echo "  ✓ Iniciando servidor"
echo "===================================="
echo ""
echo "El servidor estará disponible en:"
echo "  http://localhost:8200"
echo ""
echo "API Base URL:"
echo "  http://localhost:8200/api"
echo ""
echo "Health Check:"
echo "  http://localhost:8200/api/health"
echo ""
echo "Presiona Ctrl+C para detener el servidor"
echo ""

python app.py
