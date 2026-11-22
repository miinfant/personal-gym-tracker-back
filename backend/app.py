"""
API de Training App — registro personal de entrenamiento.
Ejecuta:  python app.py   (puerto por defecto 8200, configurable con PORT)
"""
import os
from datetime import date, datetime

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

import stats
from store import Store

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get('GYM_DATA_DIR', os.path.join(BASE_DIR, 'data'))
SEED_DEMO = os.environ.get('GYM_SEED_DEMO', '0') == '1'

app = Flask(__name__)
app.json.ensure_ascii = False
CORS(app)
store = Store(DATA_DIR, seed_demo=SEED_DEMO)

GROUPS = ['Pecho', 'Espalda', 'Piernas', 'Hombros', 'Brazos', 'Cardio']
SESSION_TYPES = ['Fuerza', 'Cardio', 'Movilidad']
CATEGORIES = ['Pecho', 'Espalda', 'Piernas', 'Hombros', 'Brazos', 'Cardio']
MECHANICS = ['Compuesto', 'Aislamiento']
GOALS = ['Fuerza', 'Hipertrofia', 'Resistencia']
ACCENTS = ['naranja', 'lima', 'rojo', 'violeta', 'ambar', 'cian', 'rosa', 'acero', 'ninguno']


class ValidationError(Exception):
    pass


def today() -> date:
    return date.today()


def body() -> dict:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValidationError('El cuerpo de la petición debe ser un objeto JSON')
    return data


def as_number(value, field, minimum=None, maximum=None, integer=False):
    try:
        n = int(value) if integer else float(value)
    except (TypeError, ValueError):
        raise ValidationError(f'«{field}» debe ser un número')
    if integer and float(value) != n:
        raise ValidationError(f'«{field}» debe ser un número entero')
    if minimum is not None and n < minimum:
        raise ValidationError(f'«{field}» debe ser ≥ {minimum}')
    if maximum is not None and n > maximum:
        raise ValidationError(f'«{field}» debe ser ≤ {maximum}')
    return n


def one_of(value, field, options):
    if value not in options:
        raise ValidationError(f'«{field}» debe ser uno de: {", ".join(options)}')
    return value


@app.errorhandler(ValidationError)
def handle_validation(err):
    return jsonify({'error': str(err)}), 400


@app.errorhandler(404)
def not_found(_):
    return jsonify({'error': 'No encontrado'}), 404


@app.errorhandler(500)
def internal_error(_):
    return jsonify({'error': 'Error interno del servidor'}), 500


# ================================================================ perfil
@app.get('/api/profile')
def get_profile():
    return jsonify(store.get_profile())


@app.put('/api/profile')
def update_profile():
    data = body()
    clean = {}
    if 'name' in data:
        clean['name'] = str(data['name']).strip()[:60]
    if 'heightCm' in data:
        clean['heightCm'] = as_number(data['heightCm'], 'heightCm', 100, 250, integer=True)
    if 'weeklyGoal' in data:
        clean['weeklyGoal'] = as_number(data['weeklyGoal'], 'weeklyGoal', 1, 7, integer=True)
    if 'theme' in data:
        clean['theme'] = one_of(data['theme'], 'theme', ['claro', 'oscuro'])
    if 'accent' in data:
        clean['accent'] = one_of(data['accent'], 'accent', ACCENTS)
    if 'units' in data:
        clean['units'] = one_of(data['units'], 'units', ['kg'])
    return jsonify(store.update_profile(clean))


# ========================================================== peso corporal
@app.get('/api/body-weight')
def list_body_weight():
    return jsonify(store.list_body_weight())


@app.post('/api/body-weight')
def add_body_weight():
    data = body()
    kg = as_number(data.get('kg'), 'kg', 20, 400)
    day = data.get('date') or today().isoformat()
    try:
        day = date.fromisoformat(str(day)[:10]).isoformat()
    except ValueError:
        raise ValidationError('«date» debe tener formato AAAA-MM-DD')
    return jsonify(store.add_body_weight(day, round(kg, 1))), 201


# ============================================================== sesiones
def parse_session_exercises(items) -> list:
    if items is None:
        return []
    if not isinstance(items, list):
        raise ValidationError('«exercises» debe ser una lista')
    out = []
    for i, item in enumerate(items, 1):
        if not isinstance(item, dict):
            raise ValidationError(f'Ejercicio {i}: formato no válido')
        ex_id = item.get('exerciseId')
        name = (item.get('name') or '').strip()
        if ex_id:
            ex = store.get_exercise(ex_id)
            if not ex:
                raise ValidationError(f'Ejercicio {i}: no existe en la biblioteca')
            name = ex['name']
        if not name:
            raise ValidationError(f'Ejercicio {i}: falta el nombre o el ejercicio de la biblioteca')
        entry = {'exerciseId': ex_id or None, 'name': name}
        if item.get('cardio'):
            c = item['cardio']
            entry['cardio'] = {
                'distanceKm': round(as_number(c.get('distanceKm'), 'distanceKm', 0, 500), 2),
                'durationSec': as_number(c.get('durationSec'), 'durationSec', 1, 86400, integer=True),
            }
        else:
            sets = item.get('sets') or []
            if not isinstance(sets, list) or not sets:
                raise ValidationError(f'«{name}»: añade al menos una serie')
            entry['sets'] = [{'kg': round(as_number(s.get('kg'), 'kg', 0, 1000), 2),
                              'reps': as_number(s.get('reps'), 'reps', 1, 200, integer=True)} for s in sets]
        out.append(entry)
    return out


def parse_session(data: dict, partial=False) -> dict:
    clean = {}
    if not partial or 'group' in data:
        clean['group'] = one_of(data.get('group'), 'group', GROUPS)
    if not partial or 'date' in data:
        raw = data.get('date')
        try:
            clean['date'] = datetime.fromisoformat(str(raw)).isoformat(timespec='minutes')
        except (TypeError, ValueError):
            raise ValidationError('«date» debe ser una fecha y hora ISO (AAAA-MM-DDTHH:MM)')
    if not partial or 'durationMin' in data:
        if data.get('durationMin') in (None, ''):
            raise ValidationError('La duración es obligatoria')
        clean['durationMin'] = as_number(data.get('durationMin'), 'durationMin', 1, 600, integer=True)
    if not partial or 'intensity' in data:
        clean['intensity'] = as_number(data.get('intensity', 3), 'intensity', 1, 5, integer=True)
    if not partial or 'type' in data:
        clean['type'] = one_of(data.get('type', 'Fuerza'), 'type', SESSION_TYPES)
    if not partial or 'name' in data:
        name = str(data.get('name') or '').strip()[:120]
        group = clean.get('group') or data.get('group') or ''
        clean['name'] = name or f'Sesión de {group.lower()}'.strip()
    if not partial or 'exercises' in data:
        clean['exercises'] = parse_session_exercises(data.get('exercises'))
    return clean


@app.get('/api/sessions')
def list_sessions():
    q = (request.args.get('q') or '').strip().lower()
    sessions = [stats.enrich_session(s) for s in store.list_sessions()]
    if q:
        sessions = [s for s in sessions if q in (s['name'] + ' ' + s['group']).lower()]
    limit = request.args.get('limit', type=int)
    return jsonify(sessions[:limit] if limit else sessions)


@app.post('/api/sessions')
def create_session():
    s = store.add_session(parse_session(body()))
    return jsonify(stats.enrich_session(s)), 201


@app.get('/api/sessions/<sid>')
def get_session(sid):
    s = store.get_session(sid)
    if not s:
        return jsonify({'error': 'Sesión no encontrada'}), 404
    return jsonify(stats.enrich_session(s))


@app.put('/api/sessions/<sid>')
def update_session(sid):
    if not store.get_session(sid):
        return jsonify({'error': 'Sesión no encontrada'}), 404
    s = store.update_session(sid, parse_session(body(), partial=True))
    return jsonify(stats.enrich_session(s))


@app.delete('/api/sessions/<sid>')
def delete_session(sid):
    if not store.delete_session(sid):
        return jsonify({'error': 'Sesión no encontrada'}), 404
    return jsonify({'ok': True})


# ============================================================ ejercicios
def parse_exercise(data: dict, partial=False) -> dict:
    clean = {}
    if not partial or 'name' in data:
        name = str(data.get('name') or '').strip()[:80]
        if not name:
            raise ValidationError('El nombre del ejercicio es obligatorio')
        clean['name'] = name
    if not partial or 'category' in data:
        clean['category'] = one_of(data.get('category'), 'category', CATEGORIES)
    if not partial or 'mechanic' in data:
        clean['mechanic'] = one_of(data.get('mechanic', 'Compuesto'), 'mechanic', MECHANICS)
    if not partial or 'goal' in data:
        clean['goal'] = one_of(data.get('goal', 'Fuerza'), 'goal', GOALS)
    if not partial or 'difficulty' in data:
        clean['difficulty'] = as_number(data.get('difficulty', 2), 'difficulty', 1, 3, integer=True)
    if not partial or 'weighted' in data:
        clean['weighted'] = bool(data.get('weighted', False))
    return clean


@app.get('/api/exercises')
def list_exercises():
    sessions = store.list_sessions()
    cat = request.args.get('category')
    exs = [stats.exercise_summary(e, sessions) for e in store.list_exercises()]
    if cat and cat != 'Todos':
        exs = [e for e in exs if e['category'] == cat]
    return jsonify(exs)


@app.post('/api/exercises')
def create_exercise():
    data = parse_exercise(body())
    if any(e['name'].lower() == data['name'].lower() for e in store.list_exercises()):
        raise ValidationError('Ya existe un ejercicio con ese nombre')
    ex = store.add_exercise(data)
    return jsonify(stats.exercise_summary(ex, [])), 201


@app.get('/api/exercises/<eid>')
def get_exercise(eid):
    ex = store.get_exercise(eid)
    if not ex:
        return jsonify({'error': 'Ejercicio no encontrado'}), 404
    weeks = request.args.get('weeks', default=16, type=int)
    return jsonify(stats.exercise_detail(ex, store.list_sessions(), today(), max(4, min(weeks, 104))))


@app.put('/api/exercises/<eid>')
def update_exercise(eid):
    if not store.get_exercise(eid):
        return jsonify({'error': 'Ejercicio no encontrado'}), 404
    ex = store.update_exercise(eid, parse_exercise(body(), partial=True))
    return jsonify(stats.exercise_summary(ex, store.list_sessions()))


@app.delete('/api/exercises/<eid>')
def delete_exercise(eid):
    if not store.delete_exercise(eid):
        return jsonify({'error': 'Ejercicio no encontrado'}), 404
    return jsonify({'ok': True})


# ======================================================== estadísticas
@app.get('/api/records')
def get_records():
    recs = stats.records(store.list_exercises(), store.list_sessions())
    limit = request.args.get('limit', type=int)
    return jsonify(recs[:limit] if limit else recs)


@app.get('/api/stats/summary')
def get_summary():
    return jsonify(stats.summary(store.list_sessions(), store.get_profile(), store.list_body_weight(), today()))


@app.get('/api/stats/weekly-volume')
def get_weekly_volume():
    n = request.args.get('weeks', default=12, type=int)
    return jsonify(stats.weekly_volume(store.list_sessions(), today(), max(1, min(n, 104))))


@app.get('/api/stats/calendar')
def get_calendar():
    t = today()
    try:
        if request.args.get('from') or request.args.get('to'):
            start = date.fromisoformat(request.args.get('from', f'{t.year}-01-01'))
            end = date.fromisoformat(request.args.get('to', t.isoformat()))
        else:
            year = request.args.get('year', default=t.year, type=int)
            start, end = date(year, 1, 1), date(year, 12, 31)
    except ValueError:
        raise ValidationError('Fechas no válidas (formato AAAA-MM-DD)')
    if end < start or (end - start).days > 800:
        raise ValidationError('Rango de fechas no válido')
    goal = int(store.get_profile().get('weeklyGoal') or 4)
    return jsonify(stats.calendar(store.list_sessions(), start, end, t, goal))


# ============================================= frontend compilado (opcional)
# En la app de escritorio, el frontend (vite build) se sirve desde el mismo servidor.
FRONTEND_DIR = os.environ.get('GYM_FRONTEND_DIR')
if FRONTEND_DIR and os.path.isdir(FRONTEND_DIR):
    @app.get('/', defaults={'path': ''})
    @app.get('/<path:path>')
    def frontend(path):
        if path.startswith('api/'):
            return jsonify({'error': 'No encontrado'}), 404
        if path and os.path.isfile(os.path.join(FRONTEND_DIR, path)):
            return send_from_directory(FRONTEND_DIR, path)
        return send_from_directory(FRONTEND_DIR, 'index.html')


@app.get('/api/health')
def health():
    return jsonify({'status': 'ok', 'timestamp': datetime.now().isoformat()})


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8200))
    print(f'Training App API en http://localhost:{port}/api  (datos: {store.path})')
    app.run(debug=True, port=port)
