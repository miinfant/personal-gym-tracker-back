"""
Datos de ejemplo para arrancar la app con un historial realista (≈ 1 año).
Se generan de forma determinista a partir de la fecha de hoy.
"""
import random
from datetime import date, datetime, timedelta


def base_exercises() -> list:
    """Biblioteca inicial (la del diseño + los ejercicios que usan las plantillas)."""
    rows = [
        # id, nombre, categoría, mecánica, objetivo, dificultad (1-3), lastrado
        ('e1', 'Press banca', 'Pecho', 'Compuesto', 'Fuerza', 2, False),
        ('e2', 'Press inclinado con mancuernas', 'Pecho', 'Compuesto', 'Hipertrofia', 2, False),
        ('e3', 'Aperturas en polea', 'Pecho', 'Aislamiento', 'Hipertrofia', 1, False),
        ('e4', 'Dominadas lastradas', 'Espalda', 'Compuesto', 'Fuerza', 3, True),
        ('e5', 'Remo con barra', 'Espalda', 'Compuesto', 'Fuerza', 2, False),
        ('e6', 'Jalón al pecho', 'Espalda', 'Compuesto', 'Hipertrofia', 1, False),
        ('e7', 'Sentadilla trasera', 'Piernas', 'Compuesto', 'Fuerza', 3, False),
        ('e8', 'Peso muerto', 'Piernas', 'Compuesto', 'Fuerza', 3, False),
        ('e9', 'Zancadas búlgaras', 'Piernas', 'Compuesto', 'Hipertrofia', 2, False),
        ('e10', 'Press militar', 'Hombros', 'Compuesto', 'Fuerza', 2, False),
        ('e11', 'Elevaciones laterales', 'Hombros', 'Aislamiento', 'Hipertrofia', 1, False),
        ('e12', 'Curl con barra', 'Brazos', 'Aislamiento', 'Hipertrofia', 1, False),
        ('e13', 'Fondos lastrados', 'Brazos', 'Compuesto', 'Fuerza', 2, True),
        ('e14', 'Peso muerto rumano', 'Piernas', 'Compuesto', 'Hipertrofia', 2, False),
        ('e15', 'Extensión de cuádriceps', 'Piernas', 'Aislamiento', 'Hipertrofia', 1, False),
        ('e16', 'Face pull', 'Hombros', 'Aislamiento', 'Resistencia', 1, False),
        ('e17', 'Curl martillo', 'Brazos', 'Aislamiento', 'Hipertrofia', 1, False),
        ('e18', 'Carrera continua', 'Cardio', 'Compuesto', 'Resistencia', 1, False),
    ]
    return [
        {'id': i, 'name': n, 'category': c, 'mechanic': m, 'goal': g, 'difficulty': d, 'weighted': w}
        for i, n, c, m, g, d, w in rows
    ]


# Plantillas: grupo -> (nombres posibles, tipo, [(id ejercicio, marca final, esquema [(factor, reps)])])
HEAVY = [(0.82, 5), (0.9, 5), (1.0, 3), (1.0, 3)]
MED = [(0.9, 8), (0.95, 6), (1.0, 5)]
LIGHT = [(0.9, 12), (1.0, 10), (1.0, 10)]
TEMPLATES = {
    'Piernas': (['Pierna — fuerza', 'Pierna — volumen'], 'Fuerza',
                [('e7', 140, HEAVY), ('e14', 100, MED), ('e9', 28, LIGHT), ('e15', 60, LIGHT)]),
    'Pecho': (['Empuje — pecho y tríceps'], 'Fuerza',
              [('e1', 100, HEAVY), ('e2', 36, MED), ('e3', 22, LIGHT), ('e13', 25, MED)]),
    'Espalda': (['Tirón — espalda y bíceps'], 'Fuerza',
                [('e4', 20, MED), ('e5', 90, MED), ('e6', 75, LIGHT), ('e12', 45, MED)]),
    'Hombros': (['Hombros y core'], 'Fuerza',
                [('e10', 62.5, HEAVY[:3]), ('e11', 14, LIGHT), ('e16', 32.5, LIGHT)]),
    'Brazos': (['Brazos'], 'Fuerza',
               [('e12', 45, MED), ('e13', 25, MED), ('e17', 20, LIGHT)]),
    'Pierna pesada': (['Pierna — peso muerto'], 'Fuerza',
                      [('e8', 180, HEAVY[:3]), ('e9', 28, LIGHT), ('e15', 60, LIGHT)]),
}
NAMES = {e['id']: e['name'] for e in base_exercises()}


def _round(v: float, top: float) -> float:
    step = 1 if top < 30 else 2.5
    return round(round(v / step) * step, 1)


def build_demo(today: date, current_weight=None) -> dict:
    rnd = random.Random(42)
    start = today - timedelta(days=today.weekday()) - timedelta(weeks=52)
    end = today - timedelta(days=1)
    total_days = (end - start).days or 1
    sessions = []
    # Patrón semanal: lunes, miércoles, jueves, sábado
    week_plan = [(0, 'Espalda'), (2, 'Pecho'), (3, 'Hombros'), (5, 'Piernas')]
    sid = 1
    week = 0
    d = start
    while d <= end:
        wk_start = d
        weeks_ago = (today - wk_start).days // 7
        vacation = 14 <= weeks_ago <= 15                     # dos semanas de vacaciones
        short_week = weeks_ago > 9 and rnd.random() < 0.22   # las últimas 9 semanas cumplen objetivo
        plan = list(week_plan)
        if week % 3 == 1:
            plan[3] = (5, 'Pierna pesada')
        if week % 4 == 2:
            plan.append((6, 'Cardio'))
        if week % 5 == 3:
            plan[2] = (3, 'Brazos')
        if short_week:
            plan.pop(rnd.randrange(len(plan)))
        for offset, group in ([] if vacation else plan):
            day = wk_start + timedelta(days=offset)
            if day > end:
                continue
            t = (day - start).days / total_days          # 0 → 1 a lo largo del año
            hour = rnd.choice([7, 8, 18, 19, 20])
            minute = rnd.choice([0, 15, 30, 45])
            when = datetime(day.year, day.month, day.day, hour, minute).isoformat(timespec='minutes')
            if group == 'Cardio':
                km = round(rnd.uniform(6, 10), 1)
                pace = rnd.uniform(5.2, 5.9) * 60
                secs = int(km * pace)
                sessions.append({
                    'id': f's{sid}', 'date': when, 'name': f'Carrera suave {km:g} km'.replace('.', ','),
                    'group': 'Cardio', 'durationMin': round(secs / 60) + 5, 'intensity': rnd.choice([2, 2, 3]),
                    'type': 'Cardio',
                    'exercises': [{'exerciseId': 'e18', 'name': NAMES['e18'],
                                   'cardio': {'distanceKm': km, 'durationSec': secs}}],
                })
            else:
                names, typ, items = TEMPLATES[group]
                exs = []
                for eid, final, scheme in items:
                    top = final * (0.8 + 0.2 * t) * rnd.uniform(0.97, 1.0)
                    sets = [{'kg': _round(top * f, final), 'reps': r} for f, r in scheme]
                    exs.append({'exerciseId': eid, 'name': NAMES[eid], 'sets': sets})
                real_group = 'Piernas' if group == 'Pierna pesada' else group
                sessions.append({
                    'id': f's{sid}', 'date': when, 'name': rnd.choice(names), 'group': real_group,
                    'durationMin': rnd.randint(45, 82), 'intensity': rnd.choice([3, 4, 4, 5]),
                    'type': typ, 'exercises': exs,
                })
            sid += 1
        d += timedelta(weeks=1)
        week += 1

    # Asegura que la última sesión de cada ejercicio principal alcance su marca final (récords recientes)
    for eid, final in (('e7', 140), ('e1', 100), ('e4', 20), ('e5', 90), ('e10', 62.5), ('e8', 180)):
        for s in reversed(sessions):
            item = next((x for x in s['exercises'] if x.get('exerciseId') == eid), None)
            if item:
                best = max(item['sets'], key=lambda x: x['kg'])
                best['kg'] = final
                best['reps'] = min(best['reps'], 3)
                break

    w_now = current_weight or 84.2
    body = []
    for i in range(0, 90, 6):
        day = today - timedelta(days=89 - i)
        body.append({'date': day.isoformat(), 'kg': round(w_now + 0.4 * (89 - i) / 30 + rnd.uniform(-0.1, 0.1), 1)})
    body.append({'date': today.isoformat(), 'kg': w_now})

    return {
        'profile': {'memberSince': (today - timedelta(days=700)).isoformat()},
        'exercises': base_exercises(),
        'sessions': sessions,
        'bodyWeight': body,
    }
