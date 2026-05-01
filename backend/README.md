# Gym Progress Backend API

Backend en Flask para la aplicación web de registro de progreso en gimnasio.

## 📋 Descripción

Esta es una API REST que proporciona endpoints para gestionar:
- **Sesiones de entrenamiento**: Crear, leer, actualizar y eliminar entrenamientos
- **Ejercicios**: Gestionar la librería de ejercicios
- **Series de ejercicios**: Registrar y visualizar el progreso en cada ejercicio
- **Métricas del usuario**: Pasos diarios, altura, peso

## 🚀 Instalación

### Requisitos
- Python 3.8+
- pip

### Pasos de instalación

1. **Clonar o descargar el repositorio**
```bash
cd backend
```

2. **Crear un entorno virtual (opcional pero recomendado)**
```bash
python -m venv venv
# En Windows:
venv\Scripts\activate
# En macOS/Linux:
source venv/bin/activate
```

3. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

4. **Ejecutar el servidor**
```bash
python app.py
```

El servidor debería iniciarse en `http://localhost:5000`

## 📚 Documentación de Endpoints

### Base URL
```
http://localhost:5000/api
```

### Health Check
```
GET /health
```
Respuesta:
```json
{
  "status": "ok",
  "timestamp": "2024-05-01T12:30:45.123456"
}
```

### Sesiones de Entrenamiento

#### Obtener todas las sesiones
```
GET /trainingSessions
```
Respuesta:
```json
[
  {
    "id": "29402",
    "timestamp": "2023-10-24T10:30:00",
    "targetGroup": "HYPERTROPHY: POSTERIOR_CHAIN",
    "duration": 72,
    "intensity": 5,
    "type": "STRENGTH"
  },
  ...
]
```

#### Obtener una sesión específica
```
GET /trainingSessions/<session_id>
```

#### Crear una nueva sesión
```
POST /trainingSessions
Content-Type: application/json

{
  "timestamp": "2024-05-01T14:30:00",
  "targetGroup": "CHEST_WORKOUT",
  "duration": 60,
  "intensity": 4,
  "type": "STRENGTH"
}
```
Respuesta: `201 Created`

#### Actualizar una sesión
```
PUT /trainingSessions/<session_id>
Content-Type: application/json

{
  "duration": 75,
  "intensity": 5
}
```

#### Eliminar una sesión
```
DELETE /trainingSessions/<session_id>
```

### Ejercicios

#### Obtener todos los ejercicios
```
GET /exercises
```
Respuesta:
```json
[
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
  },
  ...
]
```

#### Obtener un ejercicio específico
```
GET /exercises/<exercise_id>
```

#### Crear un nuevo ejercicio
```
POST /exercises
Content-Type: application/json

{
  "name": "NEW EXERCISE",
  "category": "CHEST",
  "muscleGroup": "ISOLATION",
  "type": "HYPERTROPHY",
  "difficulty": "MODERATE"
}
```
Respuesta: `201 Created`

#### Actualizar un ejercicio
```
PUT /exercises/<exercise_id>
Content-Type: application/json

{
  "difficulty": "ELITE"
}
```

#### Eliminar un ejercicio
```
DELETE /exercises/<exercise_id>
```

### Series de Ejercicios

#### Obtener todas las series de un ejercicio
```
GET /exercises/<exercise_id>/sets
```
Respuesta:
```json
[
  {
    "date": "2023-10-15",
    "weight": 150,
    "reps": 5,
    "rir": 8.0
  },
  {
    "date": "2023-10-15",
    "weight": 155,
    "reps": 5,
    "rir": 8.5
  }
]
```

#### Añadir una nueva serie a un ejercicio
```
POST /exercises/<exercise_id>/sets
Content-Type: application/json

{
  "date": "2024-05-01",
  "weight": 165,
  "reps": 5,
  "rir": 9.0
}
```
Respuesta: `201 Created` (Devuelve el ejercicio actualizado)

### Métricas del Usuario

#### Obtener métricas del usuario
```
GET /user/metrics
```
Respuesta:
```json
{
  "dailySteps": 12482,
  "height": 188,
  "weight": 84.2,
  "lastUpdated": "2024-05-01T12:30:45.123456"
}
```

#### Actualizar métricas del usuario
```
PUT /user/metrics
Content-Type: application/json

{
  "weight": 82.5,
  "dailySteps": 15000
}
```

## 📂 Estructura de Archivos

```
backend/
├── app.py                 # Aplicación principal de Flask
├── data_manager.py        # Gestor de datos (CSV)
├── requirements.txt       # Dependencias Python
├── data/                  # Directorio de almacenamiento (se crea automáticamente)
│   ├── training_sessions.csv
│   ├── exercises.csv
│   ├── exercise_sets.csv
│   └── user_metrics.json
└── README.md             # Este archivo
```

## 🔧 Configuración

La aplicación se ejecuta en modo debug por defecto. Para cambiar la configuración, edita el archivo `app.py`:

```python
if __name__ == '__main__':
    app.run(debug=True, port=5000)
```

### Variables que puedes cambiar:
- `debug=False`: Desactiva el modo debug en producción
- `port=5000`: Cambia el puerto donde corre el servidor
- `host='0.0.0.0'`: Para que sea accesible desde otras máquinas

## 💾 Almacenamiento de Datos

Los datos se guardan en archivos CSV y JSON en el directorio `data/`:

- **training_sessions.csv**: Sesiones de entrenamiento
- **exercises.csv**: Ejercicios disponibles
- **exercise_sets.csv**: Series registradas de cada ejercicio
- **user_metrics.json**: Métricas del usuario (altura, peso, pasos)

Todos estos archivos se crean automáticamente la primera vez que ejecutas la aplicación.

## 🔄 Integración con el Frontend

Para conectar el frontend con este backend, necesitas hacer llamadas HTTP a estos endpoints.

### Ejemplo con fetch (TypeScript):

```typescript
// Obtener todos los ejercicios
const exercises = await fetch('http://localhost:5000/api/exercises')
  .then(res => res.json());

// Crear un nuevo entrenamiento
await fetch('http://localhost:5000/api/trainingSessions', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    timestamp: new Date().toISOString(),
    targetGroup: 'CHEST_WORKOUT',
    duration: 60,
    intensity: 4,
    type: 'STRENGTH'
  })
});

// Añadir una serie a un ejercicio
await fetch('http://localhost:5000/api/exercises/1/sets', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    date: '2024-05-01',
    weight: 165,
    reps: 5,
    rir: 9.0
  })
});
```

## 🐛 Solución de Problemas

### El servidor no inicia
- Asegúrate de que Python 3.8+ está instalado
- Verifica que las dependencias estén instaladas: `pip install -r requirements.txt`
- Comprueba que el puerto 5000 no está siendo usado por otra aplicación

### CORS errors en el frontend
- La aplicación ya tiene CORS habilitado para todas las origins
- Si aún tienes problemas, verifica que la URL del backend sea correcta

### No puedo conectarme desde otra máquina
- Cambia `host='127.0.0.1'` a `host='0.0.0.0'` en `app.py`
- Asegúrate de que el firewall permite la conexión en el puerto 5000

## 📝 Licencia

Este proyecto es parte de la aplicación Gym Progress.

## 🤝 Contribuciones

Siéntete libre de crear pull requests o reportar issues.
