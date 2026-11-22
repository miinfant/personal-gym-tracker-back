# Training App — API (Flask)

Backend del registro personal de entrenamiento. Da servicio al frontend `personal-gym-tracker-front`
(rediseño "Training App": Inicio, Entrenamientos, Ejercicios, Progreso, Calendario anual y Ajustes).

## Arranque

```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py          # http://localhost:8200/api
```

También puedes usar `start.bat` (Windows) o `start.sh` (macOS/Linux).

Variables de entorno opcionales:

| Variable | Defecto | Uso |
|---|---|---|
| `PORT` | `8200` | Puerto HTTP |
| `GYM_DATA_DIR` | `backend/data` | Carpeta donde se guarda `training.db` |
| `GYM_SEED_DEMO` | `0` | Con `1`, al crear la base por primera vez se rellena con un año de datos de ejemplo |

## Almacenamiento

Los datos se guardan en una base SQLite local: `data/training.db` (tablas `profile`, `exercises`, `sessions`,
`session_exercises`, `sets` y `body_weight`). Si no existe, se crea al arrancar **vacía**, solo con la
biblioteca de ejercicios inicial. Para empezar de cero, para el servidor y borra `training.db*`.
Para copias de seguridad basta con copiar `training.db` con el servidor parado.

## Modelo

- **Sesión**: `{id, date "AAAA-MM-DDTHH:MM", name, group (Pecho|Espalda|Piernas|Hombros|Brazos|Cardio), durationMin, intensity 1–5, type (Fuerza|Cardio|Movilidad), exercises[]}`
  - Ejercicio de fuerza: `{exerciseId, name, sets: [{kg, reps}]}`
  - Ejercicio de cardio: `{exerciseId, name, cardio: {distanceKm, durationSec}}`
  - La API añade `volumeKg` (Σ kg × reps), `setCount` y `exerciseCount`.
- **Ejercicio**: `{id, name, category, mechanic (Compuesto|Aislamiento), goal (Fuerza|Hipertrofia|Resistencia), difficulty 1–3, weighted}`
  - La API añade `prKg` (mejor carga registrada), `timesLogged` y `lastDate`.
- **Perfil**: `{name, memberSince, heightCm, weeklyGoal, units, theme (claro|oscuro), accent}`

## Endpoints (`/api`)

| Método | Ruta | Descripción |
|---|---|---|
| GET/PUT | `/profile` | Perfil y preferencias (tema, acento, objetivo semanal) |
| GET/POST | `/body-weight` | Registro de peso corporal (`{date?, kg}`; una entrada por día) |
| GET | `/sessions?q=&limit=` | Sesiones (más recientes primero), búsqueda por nombre o grupo |
| POST | `/sessions` | Crear sesión. Si falta `name` se usa «Sesión de {grupo}». `durationMin` obligatorio |
| GET/PUT/DELETE | `/sessions/<id>` | Detalle / editar / borrar |
| GET | `/exercises?category=` | Biblioteca con mejor marca y veces registrado |
| POST | `/exercises` | Crear ejercicio |
| GET | `/exercises/<id>?weeks=16` | Detalle: mejor marca, 1RM estimado (Epley), progresión semanal con récords e historial (5 últimas) |
| PUT/DELETE | `/exercises/<id>` | Editar / borrar (las sesiones conservan el nombre) |
| GET | `/records?limit=` | Récords personales: marca, mejora sobre la anterior y fecha |
| GET | `/stats/summary` | Racha, sesiones de la semana, volumen semanal y variación, volumen 30 días, intensidad media, tiempo semanal, aviso de volumen, peso corporal |
| GET | `/stats/weekly-volume?weeks=12` | Serie de volumen por semana (lunes a domingo) |
| GET | `/stats/calendar?year=` o `?from=&to=` | Heatmap diario (nivel 0–4 por intensidad máxima) + estadísticas: sesiones, semanas con objetivo, racha, desglose mensual |
| GET | `/health` | Estado |

La **racha** cuenta semanas consecutivas con al menos `weeklyGoal` sesiones; la semana en curso solo suma
cuando ya se ha cumplido y no rompe la racha mientras está en curso.

## App de escritorio (.exe)

`packaging/build.ps1` compila el frontend y lo empaqueta junto al backend en un único ejecutable:

```powershell
powershell -ExecutionPolicy Bypass -File packaging\build.ps1
# o, si el frontend no está en ..\personal-gym-tracker-front\frontend:
powershell -ExecutionPolicy Bypass -File packaging\build.ps1 -Frontend C:\ruta\al\frontend
```

Genera `dist\TrainingApp.exe`. Al abrirlo, `backend/desktop.py` arranca la API en un puerto local libre,
sirve el frontend desde el mismo servidor y lo muestra en una ventana nativa (pywebview + Edge WebView2,
incluido en Windows 10/11). Al cerrar la ventana se cierra todo.

- Datos: `%LOCALAPPDATA%\TrainingApp\training.db` (independiente de `backend/data` del modo desarrollo).
- Errores: `%LOCALAPPDATA%\TrainingApp\training-app.log`.
- Requisitos para compilar: Node.js y Python 3 (el script crea `backend/venv` e instala `requirements-desktop.txt`).
