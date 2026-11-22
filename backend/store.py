"""
Almacenamiento en SQLite local (data/training.db).

Tablas:
  profile            clave/valor (JSON) con nombre, altura, objetivo semanal, tema, acento...
  exercises          biblioteca de ejercicios
  sessions           sesiones de entrenamiento
  session_exercises  ejercicios registrados en cada sesión (fuerza o cardio)
  sets               series (kg × reps) de cada ejercicio de una sesión
  body_weight        registro de peso corporal (una entrada por día)

Los métodos devuelven diccionarios con la misma forma que espera la API:
las sesiones llevan sus ejercicios y series anidados.
"""
import json
import os
import sqlite3
import threading
import uuid
from datetime import date, datetime

import seed

DEFAULT_PROFILE = {
    'name': '',
    'memberSince': None,       # 'YYYY-MM-DD'
    'heightCm': None,
    'weeklyGoal': 4,           # sesiones por semana para mantener la racha
    'units': 'kg',
    'theme': 'oscuro',         # 'claro' | 'oscuro'
    'accent': 'naranja',       # clave de acento o 'ninguno'
}

SCHEMA = """
CREATE TABLE IF NOT EXISTS profile (
    key   TEXT PRIMARY KEY,
    value TEXT
);
CREATE TABLE IF NOT EXISTS exercises (
    id         TEXT PRIMARY KEY,
    name       TEXT NOT NULL,
    category   TEXT NOT NULL,
    mechanic   TEXT NOT NULL,
    goal       TEXT NOT NULL,
    difficulty INTEGER NOT NULL,
    weighted   INTEGER NOT NULL DEFAULT 0,
    created_at TEXT
);
CREATE TABLE IF NOT EXISTS sessions (
    id           TEXT PRIMARY KEY,
    date         TEXT NOT NULL,
    name         TEXT NOT NULL,
    grp          TEXT NOT NULL,
    duration_min INTEGER NOT NULL,
    intensity    INTEGER NOT NULL,
    type         TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_sessions_date ON sessions(date);
CREATE TABLE IF NOT EXISTS session_exercises (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id   TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    position     INTEGER NOT NULL,
    exercise_id  TEXT REFERENCES exercises(id) ON DELETE SET NULL,
    name         TEXT NOT NULL,
    distance_km  REAL,
    duration_sec INTEGER
);
CREATE INDEX IF NOT EXISTS idx_se_session ON session_exercises(session_id);
CREATE INDEX IF NOT EXISTS idx_se_exercise ON session_exercises(exercise_id);
CREATE TABLE IF NOT EXISTS sets (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    session_exercise_id INTEGER NOT NULL REFERENCES session_exercises(id) ON DELETE CASCADE,
    position            INTEGER NOT NULL,
    kg                  REAL NOT NULL,
    reps                INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_sets_se ON sets(session_exercise_id);
CREATE TABLE IF NOT EXISTS body_weight (
    date TEXT PRIMARY KEY,
    kg   REAL NOT NULL
);
"""


def new_id(prefix: str) -> str:
    return prefix + uuid.uuid4().hex[:10]


def _num(v):
    """Devuelve int si el número no tiene decimales (100.0 → 100)."""
    return int(v) if isinstance(v, float) and v.is_integer() else v


class Store:
    def __init__(self, data_dir: str, seed_demo: bool = False):
        os.makedirs(data_dir, exist_ok=True)
        self.path = os.path.join(data_dir, 'training.db')
        self._lock = threading.RLock()
        is_new = not os.path.exists(self.path)
        self._conn = sqlite3.connect(self.path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute('PRAGMA foreign_keys = ON')
        self._conn.execute('PRAGMA journal_mode = WAL')
        self._conn.executescript(SCHEMA)
        if is_new:
            self._initialize(seed_demo)

    # ------------------------------------------------------------ arranque
    def _initialize(self, seed_demo: bool) -> None:
        today = date.today()
        if seed_demo:
            data = seed.build_demo(today)
            profile = {**DEFAULT_PROFILE, **data.get('profile', {})}
        else:
            data = {'exercises': seed.base_exercises(), 'sessions': [], 'bodyWeight': []}
            profile = {**DEFAULT_PROFILE, 'memberSince': today.isoformat()}
        with self._lock, self._conn:
            self._conn.executemany('INSERT INTO profile (key, value) VALUES (?, ?)',
                                   [(k, json.dumps(v)) for k, v in profile.items()])
            for ex in data['exercises']:
                self._insert_exercise(ex)
            for s in data['sessions']:
                self._insert_session(s)
            self._conn.executemany('INSERT OR REPLACE INTO body_weight (date, kg) VALUES (?, ?)',
                                   [(w['date'], w['kg']) for w in data['bodyWeight']])

    # ------------------------------------------------------------- profile
    def get_profile(self) -> dict:
        with self._lock:
            rows = self._conn.execute('SELECT key, value FROM profile').fetchall()
        stored = {r['key']: json.loads(r['value']) for r in rows}
        return {**DEFAULT_PROFILE, **{k: v for k, v in stored.items() if k in DEFAULT_PROFILE}}

    def update_profile(self, data: dict) -> dict:
        allowed = {k: v for k, v in data.items() if k in DEFAULT_PROFILE}
        with self._lock, self._conn:
            self._conn.executemany('INSERT OR REPLACE INTO profile (key, value) VALUES (?, ?)',
                                   [(k, json.dumps(v)) for k, v in allowed.items()])
        return self.get_profile()

    # ----------------------------------------------------------- exercises
    @staticmethod
    def _exercise_row(r) -> dict:
        return {'id': r['id'], 'name': r['name'], 'category': r['category'], 'mechanic': r['mechanic'],
                'goal': r['goal'], 'difficulty': r['difficulty'], 'weighted': bool(r['weighted']),
                'createdAt': r['created_at']}

    def _insert_exercise(self, ex: dict) -> None:
        self._conn.execute(
            'INSERT INTO exercises (id, name, category, mechanic, goal, difficulty, weighted, created_at) '
            'VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
            (ex['id'], ex['name'], ex['category'], ex['mechanic'], ex['goal'], ex['difficulty'],
             int(bool(ex.get('weighted'))), ex.get('createdAt')))

    def list_exercises(self) -> list:
        with self._lock:
            rows = self._conn.execute('SELECT * FROM exercises ORDER BY created_at DESC, rowid').fetchall()
        return [self._exercise_row(r) for r in rows]

    def get_exercise(self, exercise_id: str):
        with self._lock:
            r = self._conn.execute('SELECT * FROM exercises WHERE id = ?', (exercise_id,)).fetchone()
        return self._exercise_row(r) if r else None

    def add_exercise(self, data: dict) -> dict:
        ex = {'id': new_id('e'), **data, 'createdAt': datetime.now().isoformat(timespec='seconds')}
        with self._lock, self._conn:
            self._insert_exercise(ex)
        return self.get_exercise(ex['id'])

    def update_exercise(self, exercise_id: str, data: dict):
        cols = {'name': 'name', 'category': 'category', 'mechanic': 'mechanic', 'goal': 'goal',
                'difficulty': 'difficulty', 'weighted': 'weighted'}
        sets = {cols[k]: (int(bool(v)) if k == 'weighted' else v) for k, v in data.items() if k in cols}
        with self._lock, self._conn:
            if not self._conn.execute('SELECT 1 FROM exercises WHERE id = ?', (exercise_id,)).fetchone():
                return None
            if sets:
                self._conn.execute(f'UPDATE exercises SET {", ".join(f"{c} = ?" for c in sets)} WHERE id = ?',
                                   (*sets.values(), exercise_id))
            # Mantiene el nombre de los ejercicios registrados en sesiones
            if 'name' in data:
                self._conn.execute('UPDATE session_exercises SET name = ? WHERE exercise_id = ?',
                                   (data['name'], exercise_id))
        return self.get_exercise(exercise_id)

    def delete_exercise(self, exercise_id: str) -> bool:
        # Las sesiones conservan el nombre del ejercicio; exercise_id pasa a NULL (ON DELETE SET NULL)
        with self._lock, self._conn:
            cur = self._conn.execute('DELETE FROM exercises WHERE id = ?', (exercise_id,))
        return cur.rowcount > 0

    # ------------------------------------------------------------ sessions
    def _insert_session(self, s: dict) -> None:
        self._conn.execute(
            'INSERT INTO sessions (id, date, name, grp, duration_min, intensity, type) VALUES (?, ?, ?, ?, ?, ?, ?)',
            (s['id'], s['date'], s['name'], s['group'], s['durationMin'], s['intensity'], s['type']))
        self._insert_session_exercises(s['id'], s.get('exercises', []))

    def _insert_session_exercises(self, session_id: str, items: list) -> None:
        for pos, item in enumerate(items):
            cardio = item.get('cardio') or {}
            cur = self._conn.execute(
                'INSERT INTO session_exercises (session_id, position, exercise_id, name, distance_km, duration_sec) '
                'VALUES (?, ?, ?, ?, ?, ?)',
                (session_id, pos, item.get('exerciseId'), item['name'],
                 cardio.get('distanceKm') if cardio else None, cardio.get('durationSec') if cardio else None))
            self._conn.executemany(
                'INSERT INTO sets (session_exercise_id, position, kg, reps) VALUES (?, ?, ?, ?)',
                [(cur.lastrowid, i, st['kg'], st['reps']) for i, st in enumerate(item.get('sets') or [])])

    def _load_sessions(self, where: str = '', params: tuple = ()) -> list:
        with self._lock:
            srows = self._conn.execute(f'SELECT * FROM sessions {where} ORDER BY date DESC', params).fetchall()
            if not srows:
                return []
            ids = [r['id'] for r in srows]
            marks = ','.join('?' * len(ids))
            erows = self._conn.execute(
                f'SELECT * FROM session_exercises WHERE session_id IN ({marks}) ORDER BY session_id, position', ids).fetchall()
            se_ids = [r['id'] for r in erows]
            set_rows = []
            # SQLite limita el número de parámetros: se consulta por bloques
            for i in range(0, len(se_ids), 900):
                chunk = se_ids[i:i + 900]
                set_rows += self._conn.execute(
                    f'SELECT * FROM sets WHERE session_exercise_id IN ({",".join("?" * len(chunk))}) '
                    'ORDER BY session_exercise_id, position', chunk).fetchall()

        sets_by_se = {}
        for r in set_rows:
            sets_by_se.setdefault(r['session_exercise_id'], []).append({'kg': _num(r['kg']), 'reps': r['reps']})
        ex_by_session = {}
        for r in erows:
            item = {'exerciseId': r['exercise_id'], 'name': r['name']}
            if r['distance_km'] is not None:
                item['cardio'] = {'distanceKm': r['distance_km'], 'durationSec': r['duration_sec']}
            else:
                item['sets'] = sets_by_se.get(r['id'], [])
            ex_by_session.setdefault(r['session_id'], []).append(item)
        return [{'id': r['id'], 'date': r['date'], 'name': r['name'], 'group': r['grp'],
                 'durationMin': r['duration_min'], 'intensity': r['intensity'], 'type': r['type'],
                 'exercises': ex_by_session.get(r['id'], [])} for r in srows]

    def list_sessions(self) -> list:
        return self._load_sessions()

    def get_session(self, session_id: str):
        found = self._load_sessions('WHERE id = ?', (session_id,))
        return found[0] if found else None

    def add_session(self, data: dict) -> dict:
        s = {'id': new_id('s'), **data}
        with self._lock, self._conn:
            self._insert_session(s)
        return self.get_session(s['id'])

    def update_session(self, session_id: str, data: dict):
        cols = {'date': 'date', 'name': 'name', 'group': 'grp', 'durationMin': 'duration_min',
                'intensity': 'intensity', 'type': 'type'}
        sets = {cols[k]: v for k, v in data.items() if k in cols}
        with self._lock, self._conn:
            if not self._conn.execute('SELECT 1 FROM sessions WHERE id = ?', (session_id,)).fetchone():
                return None
            if sets:
                self._conn.execute(f'UPDATE sessions SET {", ".join(f"{c} = ?" for c in sets)} WHERE id = ?',
                                   (*sets.values(), session_id))
            if 'exercises' in data:
                self._conn.execute('DELETE FROM session_exercises WHERE session_id = ?', (session_id,))
                self._insert_session_exercises(session_id, data['exercises'])
        return self.get_session(session_id)

    def delete_session(self, session_id: str) -> bool:
        with self._lock, self._conn:
            cur = self._conn.execute('DELETE FROM sessions WHERE id = ?', (session_id,))
        return cur.rowcount > 0

    # --------------------------------------------------------- body weight
    def list_body_weight(self) -> list:
        with self._lock:
            rows = self._conn.execute('SELECT date, kg FROM body_weight ORDER BY date').fetchall()
        return [{'date': r['date'], 'kg': r['kg']} for r in rows]

    def add_body_weight(self, day: str, kg: float) -> dict:
        with self._lock, self._conn:
            self._conn.execute('INSERT OR REPLACE INTO body_weight (date, kg) VALUES (?, ?)', (day, kg))
        return {'date': day, 'kg': kg}
