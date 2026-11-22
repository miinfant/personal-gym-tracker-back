"""
Cálculos derivados que muestra el diseño "Training App":
volumen, racha semanal, récords, 1RM estimado, progresión, calendario y resúmenes.
Todas las funciones son puras: reciben listas de sesiones/ejercicios ya cargadas.
"""
from collections import defaultdict
from datetime import date, datetime, timedelta
from typing import Optional

INTENSITY_LABELS = ['Muy suave', 'Suave', 'Media', 'Alta', 'Máxima']


# ----------------------------------------------------------------- helpers
def session_day(s: dict) -> date:
    return datetime.fromisoformat(s['date']).date()


def week_start(d: date) -> date:
    return d - timedelta(days=d.weekday())


def round_half(v: float) -> float:
    return round(v * 2) / 2


def epley(kg: float, reps: int) -> float:
    """1RM estimado (fórmula de Epley). Con 1 repetición devuelve la propia carga."""
    if reps <= 1:
        return kg
    return kg * (1 + reps / 30)


def session_volume(s: dict) -> float:
    total = 0.0
    for item in s.get('exercises', []):
        for st in item.get('sets', []) or []:
            total += float(st.get('kg', 0)) * int(st.get('reps', 0))
    return round(total, 1)


def session_set_count(s: dict) -> int:
    return sum(len(item.get('sets', []) or []) for item in s.get('exercises', []))


def enrich_session(s: dict) -> dict:
    """Añade campos calculados a una sesión para la API."""
    return {**s, 'volumeKg': session_volume(s), 'setCount': session_set_count(s),
            'exerciseCount': len(s.get('exercises', []))}


def sessions_by_week(sessions: list) -> dict:
    weeks = defaultdict(list)
    for s in sessions:
        weeks[week_start(session_day(s))].append(s)
    return weeks


# ------------------------------------------------------------------ streak
def streaks(sessions: list, goal: int, today: date) -> dict:
    """Racha = semanas consecutivas (lun-dom) con al menos `goal` sesiones.
    La semana en curso solo suma si ya se ha cumplido; si no, no rompe la racha."""
    weeks = sessions_by_week([s for s in sessions if session_day(s) <= today])
    goal = max(1, int(goal))
    met = {w for w, lst in weeks.items() if len(lst) >= goal}

    current = 0
    w = week_start(today)
    if w not in met:
        w -= timedelta(weeks=1)
    while w in met:
        current += 1
        w -= timedelta(weeks=1)

    best = 0
    if met:
        run = 0
        w = min(met)
        last = week_start(today)
        while w <= last:
            run = run + 1 if w in met else 0
            best = max(best, run)
            w += timedelta(weeks=1)
    return {'current': current, 'best': max(best, current)}


# ----------------------------------------------------------------- records
def exercise_history(sessions: list, exercise_id: str) -> list:
    """Entradas cronológicas [{date, sessionId, sets}] de un ejercicio con series de carga."""
    out = []
    for s in sorted(sessions, key=lambda x: x['date']):
        for item in s.get('exercises', []):
            if item.get('exerciseId') == exercise_id and item.get('sets'):
                out.append({'date': s['date'][:10], 'sessionId': s['id'], 'sets': item['sets']})
    return out


def compute_record(history: list) -> Optional[dict]:
    """Récord actual de un ejercicio: marca, mejora sobre la marca anterior y fecha."""
    best = None
    prev = None
    best_date = None
    for h in history:
        top = max(float(st['kg']) for st in h['sets'])
        if best is None or top > best:
            prev, best, best_date = best, top, h['date']
    if best is None:
        return None
    return {'kg': best, 'previousKg': prev, 'deltaKg': None if prev is None else round(best - prev, 1),
            'date': best_date}


def exercise_summary(ex: dict, sessions: list) -> dict:
    hist = exercise_history(sessions, ex['id'])
    rec = compute_record(hist)
    times = len({s['id'] for s in sessions for it in s.get('exercises', []) if it.get('exerciseId') == ex['id']})
    return {**ex, 'prKg': rec['kg'] if rec else None, 'timesLogged': times,
            'lastDate': hist[-1]['date'] if hist else None}


def records(exercises: list, sessions: list) -> list:
    out = []
    for ex in exercises:
        rec = compute_record(exercise_history(sessions, ex['id']))
        if rec:
            out.append({'exerciseId': ex['id'], 'name': ex['name'], 'weighted': ex.get('weighted', False), **rec})
    out.sort(key=lambda r: r['date'], reverse=True)
    return out


def exercise_detail(ex: dict, sessions: list, today: date, weeks: int = 16) -> dict:
    hist = exercise_history(sessions, ex['id'])
    summary = exercise_summary(ex, sessions)
    best_1rm = max((epley(float(st['kg']), int(st['reps'])) for h in hist for st in h['sets']), default=None)

    # Progresión: mejor serie por semana en las últimas `weeks` semanas
    first_week = week_start(today) - timedelta(weeks=weeks - 1)
    best_before = None
    per_week = {}
    for h in hist:
        d = date.fromisoformat(h['date'])
        top = max(float(st['kg']) for st in h['sets'])
        w = week_start(d)
        if w < first_week:
            best_before = top if best_before is None else max(best_before, top)
        else:
            per_week[w] = max(per_week.get(w, 0), top)
    progression = []
    running = best_before
    for w in sorted(per_week):
        v = per_week[w]
        is_record = running is None or v > running
        running = v if running is None else max(running, v)
        progression.append({'weekStart': w.isoformat(), 'kg': v, 'isRecord': is_record})

    recent = []
    for h in reversed(hist[-5:]):
        rm = max(epley(float(st['kg']), int(st['reps'])) for st in h['sets'])
        recent.append({'date': h['date'], 'sessionId': h['sessionId'], 'sets': h['sets'], 'e1rmKg': round_half(rm)})

    return {**summary, 'e1rmKg': round_half(best_1rm) if best_1rm else None,
            'progression': progression, 'history': recent,
            'progressionFrom': first_week.isoformat(), 'progressionTo': week_start(today).isoformat()}


# ------------------------------------------------------------------ volume
def weekly_volume(sessions: list, today: date, n: int = 12) -> list:
    by_week = sessions_by_week(sessions)
    cur = week_start(today)
    out = []
    for k in range(n - 1, -1, -1):
        w = cur - timedelta(weeks=k)
        lst = by_week.get(w, [])
        out.append({'weekStart': w.isoformat(), 'volumeKg': round(sum(session_volume(s) for s in lst), 1),
                    'sessions': len(lst)})
    return out


def _pct(a: float, b: float) -> Optional[int]:
    if not b:
        return None
    return round((a - b) / b * 100)


def body_weight_summary(entries: list, today: date) -> dict:
    if not entries:
        return {'currentKg': None, 'changeKg30d': None, 'date': None}
    entries = sorted(entries, key=lambda e: e['date'])
    cur = entries[-1]
    ref_day = (today - timedelta(days=30)).isoformat()
    older = [e for e in entries if e['date'] <= ref_day]
    ref = older[-1] if older else entries[0]
    change = None if ref is cur else round(cur['kg'] - ref['kg'], 1)
    return {'currentKg': cur['kg'], 'changeKg30d': change, 'date': cur['date']}


def summary(sessions: list, profile: dict, body: list, today: date) -> dict:
    goal = int(profile.get('weeklyGoal') or 4)
    past = [s for s in sessions if session_day(s) <= today]
    wk = week_start(today)
    this_week = [s for s in past if week_start(session_day(s)) == wk]
    last_week = [s for s in past if week_start(session_day(s)) == wk - timedelta(weeks=1)]
    vol_this = sum(session_volume(s) for s in this_week)
    vol_last = sum(session_volume(s) for s in last_week)

    d30 = today - timedelta(days=29)
    last30 = [s for s in past if session_day(s) >= d30]
    d7 = today - timedelta(days=6)
    last7 = [s for s in past if session_day(s) >= d7]
    vol30 = sum(session_volume(s) for s in last30)
    vol7 = sum(session_volume(s) for s in last7)
    avg_week_30 = vol30 * 7 / 30

    st = streaks(past, goal, today)
    return {
        'today': today.isoformat(),
        'weeklyGoal': goal,
        'streakWeeks': st['current'],
        'bestStreakWeeks': st['best'],
        'sessionsThisWeek': len(this_week),
        'weekVolumeKg': round(vol_this, 1),
        'lastWeekVolumeKg': round(vol_last, 1),
        'weekVolumeChangePct': _pct(vol_this, vol_last),
        'volume30dKg': round(vol30, 1),
        'avgIntensity30d': round(sum(s['intensity'] for s in last30) / len(last30), 1) if last30 else None,
        'minutesThisWeek': sum(int(s['durationMin']) for s in this_week),
        # Volumen de los últimos 7 días frente a la media semanal de los últimos 30
        'volumeVsAvgPct': _pct(vol7, avg_week_30),
        'sessionsThisYear': sum(1 for s in past if session_day(s).year == today.year),
        'bodyWeight': body_weight_summary(body, today),
        'heightCm': profile.get('heightCm'),
    }


# ---------------------------------------------------------------- calendar
def day_level(day_sessions: list) -> int:
    """Nivel 0-4 del heatmap según la intensidad máxima del día."""
    if not day_sessions:
        return 0
    m = max(int(s['intensity']) for s in day_sessions)
    return {1: 1, 2: 1, 3: 2, 4: 3, 5: 4}.get(m, 1)


def calendar(sessions: list, start: date, end: date, today: date, goal: int) -> dict:
    by_day = defaultdict(list)
    for s in sessions:
        d = session_day(s)
        if start <= d <= end:
            by_day[d].append(s)
    days = []
    d = start
    while d <= end:
        lst = by_day.get(d, [])
        days.append({'date': d.isoformat(), 'sessions': len(lst), 'level': day_level(lst),
                     'names': [s['name'] for s in lst]})
        d += timedelta(days=1)

    trained = [x for x in days if x['sessions'] > 0 and x['date'] <= today.isoformat()]
    by_month = defaultdict(int)
    for x in trained:
        by_month[int(x['date'][5:7])] += x['sessions']
    weeks = defaultdict(int)
    for x in trained:
        weeks[week_start(date.fromisoformat(x['date']))] += x['sessions']
    last_day = min(end, today)
    weeks_elapsed = 0
    if last_day >= start:
        weeks_elapsed = (week_start(last_day) - week_start(start)).days // 7 + 1
    best_month = max(by_month.items(), key=lambda kv: kv[1]) if by_month else None
    st = streaks(sessions, goal, today)
    return {
        'from': start.isoformat(), 'to': end.isoformat(), 'today': today.isoformat(),
        'days': days,
        'stats': {
            'sessions': sum(x['sessions'] for x in trained),
            'goalWeeks': sum(1 for v in weeks.values() if v >= goal),
            'weeksElapsed': weeks_elapsed,
            'weeklyGoal': goal,
            'streakWeeks': st['current'],
            'bestStreakWeeks': st['best'],
            'byMonth': [by_month.get(m, 0) for m in range(1, 13)],
            'bestMonth': best_month[0] if best_month else None,
            'bestMonthSessions': best_month[1] if best_month else 0,
        },
    }
