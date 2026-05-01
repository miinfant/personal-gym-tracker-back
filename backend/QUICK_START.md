# 🚀 Guía de Uso Rápido - Gym Progress Backend

## Inicio Rápido (2 minutos)

### Windows
1. Abre el archivo `start.bat` haciendo doble clic
2. Espera a que termine de instalar dependencias
3. El servidor estará listo en `http://localhost:5000`

### macOS / Linux
1. Abre terminal en el directorio `backend/`
2. Ejecuta: `chmod +x start.sh && ./start.sh`
3. El servidor estará listo en `http://localhost:5000`

---

## Verificar que el backend está funcionando

Abre en tu navegador:
```
http://localhost:5000/api/health
```

Deberías ver:
```json
{
  "status": "ok",
  "timestamp": "2024-05-01T12:30:45.123456"
}
```

---

## Endpoints Principales

### 📊 Ver Datos

```bash
# Obtener todos los ejercicios
curl http://localhost:5000/api/exercises

# Obtener todas las sesiones de entrenamiento
curl http://localhost:5000/api/trainingSessions

# Obtener métricas del usuario
curl http://localhost:5000/api/user/metrics
```

### ➕ Crear Datos

```bash
# Crear un entrenamiento nuevo
curl -X POST http://localhost:5000/api/trainingSessions \
  -H "Content-Type: application/json" \
  -d '{
    "timestamp": "2024-05-01T15:00:00",
    "targetGroup": "CHEST_WORKOUT",
    "duration": 60,
    "intensity": 4,
    "type": "STRENGTH"
  }'

# Crear un ejercicio nuevo
curl -X POST http://localhost:5000/api/exercises \
  -H "Content-Type: application/json" \
  -d '{
    "name": "PUSH_UPS",
    "category": "CHEST",
    "muscleGroup": "COMPOUND",
    "type": "STRENGTH",
    "difficulty": "MODERATE"
  }'

# Añadir una serie a un ejercicio (reemplaza "1" con el ID del ejercicio)
curl -X POST http://localhost:5000/api/exercises/1/sets \
  -H "Content-Type: application/json" \
  -d '{
    "date": "2024-05-01",
    "weight": 100,
    "reps": 10,
    "rir": 2.0
  }'
```

---

## Integración con el Frontend

### Instalación de dependencias

Desde el directorio raíz del frontend:

```bash
npm install axios
```

### Modificar el AppContext

1. Ve a `src/app/context/AppContext.tsx`
2. Reemplaza el contenido con el ejemplo en `backend/INTEGRATION_EXAMPLE.tsx`
3. Guarda los cambios

El contexto ahora:
- ✅ Cargará datos del backend al iniciar
- ✅ Sincronizará automáticamente cambios con el servidor
- ✅ Mostrará un estado de carga mientras obtiene datos

---

## 📁 Archivos de Datos

Los datos se guardan automáticamente en `backend/data/`:

```
backend/data/
├── training_sessions.csv    # Sesiones de entrenamiento
├── exercises.csv            # Ejercicios disponibles
├── exercise_sets.csv        # Series registradas
└── user_metrics.json        # Datos del usuario
```

### Para resetear todos los datos:
1. Detén el servidor (Ctrl+C)
2. Elimina la carpeta `backend/data/`
3. Reinicia el servidor

Los datos de ejemplo se crearán automáticamente de nuevo.

---

## 🔧 Solución de Problemas

### "Address already in use"
El puerto 5000 ya está siendo usado. Opciones:
- Cierra otras aplicaciones que usen el puerto 5000
- O modifica `app.py` línea final: `app.run(debug=True, port=5001)`

### "ModuleNotFoundError: No module named 'flask'"
Las dependencias no se instalaron. Ejecuta:
```bash
pip install -r requirements.txt
```

### "Cannot find python"
Python no está en el PATH. Instálalo desde:
- Windows: https://www.python.org/downloads/ (marca "Add Python to PATH")
- macOS: `brew install python3`
- Linux: `apt-get install python3`

### El frontend no puede conectarse al backend
- Verifica que el backend está corriendo en `http://localhost:5000`
- Comprueba que `API_BASE_URL` en el frontend es correcto
- En navegador abre: `http://localhost:5000/api/health`

---

## 📝 Estructura de Datos

### TrainingSession
```json
{
  "id": "29402",
  "timestamp": "2023-10-24T10:30:00",
  "targetGroup": "HYPERTROPHY: POSTERIOR_CHAIN",
  "duration": 72,
  "intensity": 5,
  "type": "STRENGTH"
}
```

### Exercise
```json
{
  "id": "1",
  "name": "BENCH PRESS",
  "category": "CHEST",
  "muscleGroup": "COMPOUND",
  "type": "STRENGTH",
  "difficulty": "HEAVY",
  "sets": [
    {
      "date": "2023-10-15",
      "weight": 150,
      "reps": 5,
      "rir": 8.0
    }
  ]
}
```

### UserMetrics
```json
{
  "dailySteps": 12482,
  "height": 188,
  "weight": 84.2,
  "lastUpdated": "2024-05-01T12:30:45.123456"
}
```

---

## 🌐 Cambiar el puerto

Si quieres usar otro puerto diferente a 5000:

1. Abre `backend/app.py`
2. Ve a la última línea
3. Cambia `port=5000` por el puerto que quieras, ej: `port=3001`

También necesitarás actualizar el `API_BASE_URL` en tu frontend.

---

## ✨ Próximas Mejoras

Cosas que podrías añadir:

- [ ] Autenticación de usuarios
- [ ] Base de datos (SQLite, PostgreSQL)
- [ ] Validación más estricta de datos
- [ ] Logging de errores
- [ ] Backup automático de datos
- [ ] Paginación en endpoints
- [ ] Filtros avanzados (por fecha, categoría, etc.)

---

## 📞 Soporte

Si tienes problemas:

1. Verifica que el backend está corriendo (`http://localhost:5000/api/health`)
2. Revisa la consola del backend para mensajes de error
3. Asegúrate de tener Python 3.8+ instalado
4. Comprueba que las dependencias están instaladas: `pip list`

¡Listo para usar! 🎉
