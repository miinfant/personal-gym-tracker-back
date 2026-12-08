# Training App — backend (personal-gym-tracker-back)

App personal de registro de entrenamiento. Este repo es la API (Flask) y el empaquetado como
ejecutable de escritorio. El frontend vive en el repo hermano `../personal-gym-tracker-front`
(ver su `CLAUDE.md`). Idioma del producto, el código comentado y los mensajes de error: **español**.

## Estado (diciembre 2026)

Rama de trabajo: `feat/rediseno-forja` (sin subir al remoto, sin PR). Commits sobre `main`:
1. `2a14b17` API adaptada al rediseño ("Forja", nombre inicial del diseño).
2. `e028e08` Almacenamiento en SQLite + renombrado a **Training App**.
3. `adf0c68` Ejecutable de escritorio (`dist\TrainingApp.exe`).

`data/` en la raíz del repo (CSV antiguos, sin seguimiento) es un resto de la versión anterior; no se usa.

## Estructura

- `backend/app.py` — rutas Flask (`/api/...`), validación (`ValidationError` → 400 con mensaje en español).
  Si `GYM_FRONTEND_DIR` apunta a un frontend compilado, también lo sirve (catch-all a `index.html`).
- `backend/store.py` — acceso a datos en SQLite (`training.db`). Devuelve dicts con la forma de la API
  (sesiones con `exercises[]` y `sets[]` anidados). Tablas: `profile` (clave/valor JSON), `exercises`,
  `sessions` (columna `grp` = grupo), `session_exercises`, `sets`, `body_weight`. FKs con
  `ON DELETE CASCADE` (sesión → ejercicios → series) y `SET NULL` (ejercicio de biblioteca borrado:
  las sesiones conservan el nombre).
- `backend/stats.py` — cálculos puros: volumen (Σ kg×reps), racha semanal, récords, 1RM (Epley),
  progresión de 16 semanas, resumen, volumen semanal, calendario/heatmap.
- `backend/seed.py` — biblioteca inicial de 18 ejercicios y generador de un año de datos de ejemplo.
- `backend/desktop.py` — lanzador de escritorio (ver abajo).
- `packaging/build.ps1`, `packaging/icon.ico` — build del `.exe`.

El antiguo `data_manager.py` (CSV) y `config.py` se eliminaron.

## Ejecutar

```powershell
cd backend; .\venv\Scripts\python.exe app.py      # http://localhost:8200/api
```

Variables: `PORT` (8200), `GYM_DATA_DIR` (por defecto `backend/data`), `GYM_SEED_DEMO`
(`0` por defecto: base nueva vacía con solo la biblioteca; `1` = un año de datos de ejemplo),
`GYM_FRONTEND_DIR`. El venv usa Python 3.14. La base `backend/data/training.db*` está en `.gitignore`.

Decisión del usuario: **no migrar los datos mock** (ni el antiguo `db.json` ni los CSV).

## Reglas de dominio

- Sesión: `{id, date 'AAAA-MM-DDTHH:MM', name, group (Pecho|Espalda|Piernas|Hombros|Brazos|Cardio),
  durationMin, intensity 1–5, type (Fuerza|Cardio|Movilidad), exercises[]}`; la API añade
  `volumeKg`, `setCount`, `exerciseCount`. Sin nombre → «Sesión de {grupo}». Duración obligatoria.
- Ejercicio de sesión: fuerza `{exerciseId, name, sets:[{kg, reps}]}` o cardio
  `{exerciseId, name, cardio:{distanceKm, durationSec}}`.
- Ejercicio: `{id, name, category, mechanic, goal, difficulty 1–3, weighted}`; la API añade
  `prKg`, `timesLogged`, `lastDate`. `weighted` = lastre (la marca se muestra como «+20 kg»).
- Racha: semanas consecutivas (lun–dom) con ≥ `weeklyGoal` sesiones (perfil, por defecto 4);
  la semana en curso suma solo si ya se cumplió y no rompe la racha.
- Récord = mayor carga; `deltaKg` = mejora sobre el récord anterior. 1RM estimado con Epley
  (deliberadamente distinto del «PR × 1,08» del prototipo).
- Heatmap: nivel por día según intensidad máxima (1–2→1, 3→2, 4→3, 5→4).

## Endpoints (`/api`)

`GET/PUT /profile` · `GET/POST /body-weight` · `GET/POST /sessions` (`?q=&limit=`) ·
`GET/PUT/DELETE /sessions/<id>` · `GET/POST /exercises` (`?category=`) ·
`GET/PUT/DELETE /exercises/<id>` (detalle con `progression`, `history`, `e1rmKg`) ·
`GET /records` · `GET /stats/summary` · `GET /stats/weekly-volume?weeks=12` ·
`GET /stats/calendar?year=` o `?from=&to=` · `GET /health`. Detalle en `backend/README.md`.

## App de escritorio

```powershell
powershell -ExecutionPolicy Bypass -File packaging\build.ps1   # -Frontend <ruta> si no está al lado
```

Compila el frontend con `VITE_API_URL=/api` en `build/static`, instala `requirements-desktop.txt`
(pywebview, pyinstaller) y genera `dist\TrainingApp.exe` (onefile, ~15 MB, `--windowed`).
`desktop.py` levanta Flask con werkzeug en un puerto libre de 127.0.0.1 y abre una ventana
pywebview (Edge WebView2). Datos en `%LOCALAPPDATA%\TrainingApp\training.db` (separados de los de
desarrollo); errores en `training-app.log` en esa carpeta. `build/` y `dist/` están en `.gitignore`.

## Pendiente / ideas

- Editar sesiones desde la UI (la API ya soporta `PUT /sessions/<id>`).
- Incluir las fuentes (Barlow, IBM Plex Mono) en el exe para que funcione igual sin conexión.
- El exe no está firmado (aviso de SmartScreen la primera vez).
- Renombrar la rama `feat/rediseno-forja` (p. ej. `feat/training-app`) antes de subirla.
- No hay autenticación ni varios usuarios.
