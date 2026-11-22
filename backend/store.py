"""
Almacenamiento en un único fichero JSON (data/db.json).

Estructura:
{
  "profile":    {...},                  # nombre, altura, objetivo semanal, tema, acento...
  "exercises":  [{...}],                # biblioteca de ejercicios
  "sessions":   [{... "exercises": [{exerciseId, name, sets:[{kg, reps}] | cardio:{...}}]}],
  "bodyWeight": [{"date": "YYYY-MM-DD", "kg": 84.2}]
}

Las sesiones guardan sus ejercicios y series anidados, así que el volumen, los
récords, la progresión y el calendario se calculan a partir de ellas (ver stats.py).
"""
import json
import os
import threading
import uuid
from copy import deepcopy
from datetime import date, datetime

import seed

DEFAULT_PROFILE = {
    'name': '',
    'memberSince': None,       # 'YYYY-MM-DD'
    'heightCm': 188,
    'weeklyGoal': 4,           # sesiones por semana para mantener la racha
    'units': 'kg',
    'theme': 'oscuro',         # 'claro' | 'oscuro'
    'accent': 'naranja',       # clave de acento o 'ninguno'
}


def new_id(prefix: str) -> str:
    return prefix + uuid.uuid4().hex[:10]


class Store:
    def __init__(self, data_dir: str, seed_demo: bool = True):
        self.data_dir = data_dir
        self.path = os.path.join(data_dir, 'db.json')
        self._lock = threading.RLock()
        os.makedirs(data_dir, exist_ok=True)
        if not os.path.exists(self.path):
            self._write(self._initial_db(seed_demo))
        self._db = self._read()
        # Rellena campos de perfil nuevos si el fichero es de una versión anterior
        self._db['profile'] = {**DEFAULT_PROFILE, **self._db.get('profile', {})}
        for key in ('exercises', 'sessions', 'bodyWeight'):
            self._db.setdefault(key, [])

    # ------------------------------------------------------------------ io
    def _read(self) -> dict:
        with open(self.path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _write(self, db: dict) -> None:
        tmp = self.path + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(db, f, ensure_ascii=False, indent=2)
        os.replace(tmp, self.path)

    def _save(self) -> None:
        self._write(self._db)

    def _initial_db(self, seed_demo: bool) -> dict:
        profile = dict(DEFAULT_PROFILE)
        # Migra altura/peso del antiguo user_metrics.json si existe
        legacy_weight = None
        legacy = os.path.join(self.data_dir, 'user_metrics.json')
        if os.path.exists(legacy):
            try:
                with open(legacy, 'r', encoding='utf-8') as f:
                    m = json.load(f)
                profile['heightCm'] = m.get('height', profile['heightCm'])
                legacy_weight = m.get('weight')
            except (OSError, ValueError):
                pass

        if seed_demo:
            db = seed.build_demo(date.today(), current_weight=legacy_weight)
            db['profile'] = {**profile, **db.get('profile', {}), 'heightCm': profile['heightCm']}
            return db

        profile['memberSince'] = date.today().isoformat()
        body = [{'date': date.today().isoformat(), 'kg': legacy_weight}] if legacy_weight else []
        return {'profile': profile, 'exercises': seed.base_exercises(), 'sessions': [], 'bodyWeight': body}

    # ------------------------------------------------------------- profile
    def get_profile(self) -> dict:
        with self._lock:
            return deepcopy(self._db['profile'])

    def update_profile(self, data: dict) -> dict:
        with self._lock:
            allowed = {k: v for k, v in data.items() if k in DEFAULT_PROFILE}
            self._db['profile'].update(allowed)
            self._save()
            return deepcopy(self._db['profile'])

    # ----------------------------------------------------------- exercises
    def list_exercises(self) -> list:
        with self._lock:
            return deepcopy(self._db['exercises'])

    def get_exercise(self, exercise_id: str):
        with self._lock:
            ex = next((e for e in self._db['exercises'] if e['id'] == exercise_id), None)
            return deepcopy(ex)

    def add_exercise(self, data: dict) -> dict:
        with self._lock:
            ex = {'id': new_id('e'), **data, 'createdAt': datetime.now().isoformat(timespec='seconds')}
            self._db['exercises'].insert(0, ex)
            self._save()
            return deepcopy(ex)

    def update_exercise(self, exercise_id: str, data: dict):
        with self._lock:
            ex = next((e for e in self._db['exercises'] if e['id'] == exercise_id), None)
            if not ex:
                return None
            ex.update(data)
            # Mantiene el nombre de los ejercicios registrados en sesiones
            if 'name' in data:
                for s in self._db['sessions']:
                    for item in s.get('exercises', []):
                        if item.get('exerciseId') == exercise_id:
                            item['name'] = data['name']
            self._save()
            return deepcopy(ex)

    def delete_exercise(self, exercise_id: str) -> bool:
        with self._lock:
            before = len(self._db['exercises'])
            self._db['exercises'] = [e for e in self._db['exercises'] if e['id'] != exercise_id]
            if len(self._db['exercises']) == before:
                return False
            # Las sesiones conservan el nombre del ejercicio, pero ya no lo enlazan
            for s in self._db['sessions']:
                for item in s.get('exercises', []):
                    if item.get('exerciseId') == exercise_id:
                        item['exerciseId'] = None
            self._save()
            return True

    # ------------------------------------------------------------ sessions
    def list_sessions(self) -> list:
        with self._lock:
            return sorted(deepcopy(self._db['sessions']), key=lambda s: s['date'], reverse=True)

    def get_session(self, session_id: str):
        with self._lock:
            s = next((s for s in self._db['sessions'] if s['id'] == session_id), None)
            return deepcopy(s)

    def add_session(self, data: dict) -> dict:
        with self._lock:
            s = {'id': new_id('s'), **data}
            self._db['sessions'].append(s)
            self._save()
            return deepcopy(s)

    def update_session(self, session_id: str, data: dict):
        with self._lock:
            s = next((s for s in self._db['sessions'] if s['id'] == session_id), None)
            if not s:
                return None
            s.update(data)
            self._save()
            return deepcopy(s)

    def delete_session(self, session_id: str) -> bool:
        with self._lock:
            before = len(self._db['sessions'])
            self._db['sessions'] = [s for s in self._db['sessions'] if s['id'] != session_id]
            if len(self._db['sessions']) == before:
                return False
            self._save()
            return True

    # --------------------------------------------------------- body weight
    def list_body_weight(self) -> list:
        with self._lock:
            return sorted(deepcopy(self._db['bodyWeight']), key=lambda w: w['date'])

    def add_body_weight(self, day: str, kg: float) -> dict:
        with self._lock:
            # Una entrada por día: si ya existe, se sustituye
            self._db['bodyWeight'] = [w for w in self._db['bodyWeight'] if w['date'] != day]
            entry = {'date': day, 'kg': kg}
            self._db['bodyWeight'].append(entry)
            self._save()
            return dict(entry)
