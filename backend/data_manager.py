import csv
import os
import json
from datetime import datetime
from typing import List, Dict, Optional
import uuid

class DataManager:
    """Gestor de datos para almacenar información en archivos CSV"""
    
    def __init__(self, data_dir='data'):
        self.data_dir = data_dir
        self.ensure_data_dir()
        self.initialize_files()
    
    def ensure_data_dir(self):
        """Asegurar que el directorio de datos existe"""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
    
    def initialize_files(self):
        """Inicializar los archivos CSV si no existen"""
        # Archivo de sesiones de entrenamiento
        training_sessions_file = os.path.join(self.data_dir, 'training_sessions.csv')
        if not os.path.exists(training_sessions_file):
            with open(training_sessions_file, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=['id', 'timestamp', 'targetGroup', 'duration', 'intensity', 'type'])
                writer.writeheader()
                # Añadir datos de ejemplo
                writer.writerows([
                    {'id': '29402', 'timestamp': '2023-10-24T10:30:00', 'targetGroup': 'HYPERTROPHY: POSTERIOR_CHAIN', 'duration': '72', 'intensity': '5', 'type': 'STRENGTH'},
                    {'id': '29401', 'timestamp': '2023-10-22T09:15:00', 'targetGroup': 'METABOLIC_CONDITIONING', 'duration': '45', 'intensity': '5', 'type': 'CARDIO'},
                    {'id': '29400', 'timestamp': '2023-10-21T11:00:00', 'targetGroup': 'MAX_STRENGTH: LOWER_LIFT', 'duration': '90', 'intensity': '3', 'type': 'STRENGTH'},
                    {'id': '29399', 'timestamp': '2023-10-19T08:45:00', 'targetGroup': 'RECOVERY: MOBILITY_FLOW', 'duration': '30', 'intensity': '1', 'type': 'MOBILITY'},
                ])
        
        # Archivo de ejercicios
        exercises_file = os.path.join(self.data_dir, 'exercises.csv')
        if not os.path.exists(exercises_file):
            with open(exercises_file, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=['id', 'name', 'category', 'muscleGroup', 'type', 'difficulty'])
                writer.writeheader()
                # Añadir ejercicios de ejemplo
                exercises_data = [
                    {'id': '1', 'name': 'BENCH PRESS', 'category': 'CHEST', 'muscleGroup': 'COMPOUND', 'type': 'STRENGTH', 'difficulty': 'HEAVY'},
                    {'id': '2', 'name': 'DEADLIFT', 'category': 'BACK', 'muscleGroup': 'COMPOUND', 'type': 'STRENGTH', 'difficulty': 'ELITE'},
                    {'id': '3', 'name': 'OVERHEAD PRESS', 'category': 'SHOULDERS', 'muscleGroup': 'COMPOUND', 'type': 'STRENGTH', 'difficulty': 'MODERATE'},
                    {'id': '4', 'name': 'PULL-UPS', 'category': 'BACK', 'muscleGroup': 'BODYWEIGHT', 'type': 'STRENGTH', 'difficulty': 'REPS'},
                    {'id': '5', 'name': 'SQUAT', 'category': 'LEGS', 'muscleGroup': 'COMPOUND', 'type': 'STRENGTH', 'difficulty': 'HEAVY'},
                    {'id': '6', 'name': 'BARBELL ROW', 'category': 'BACK', 'muscleGroup': 'COMPOUND', 'type': 'STRENGTH', 'difficulty': 'HYPERTROPHY'},
                    {'id': '7', 'name': 'INCLINE DB PRESS', 'category': 'CHEST', 'muscleGroup': 'STRENGTH', 'type': 'COMPOUND', 'difficulty': 'HIGH'},
                    {'id': '8', 'name': 'ROMANIAN DEADLIFT', 'category': 'LEGS', 'muscleGroup': 'COMPOUND', 'type': 'STRENGTH', 'difficulty': 'STABILITY'},
                    {'id': '9', 'name': 'LATERAL RAISES', 'category': 'SHOULDERS', 'muscleGroup': 'ISOLATION', 'type': 'HYPERTROPHY', 'difficulty': 'LIGHT'},
                    {'id': '10', 'name': 'HAMMER CURLS', 'category': 'ARMS', 'muscleGroup': 'ISOLATION', 'type': 'HYPERTROPHY', 'difficulty': 'MODERATE'},
                    {'id': '11', 'name': 'TRICEP DIPS', 'category': 'ARMS', 'muscleGroup': 'BODYWEIGHT', 'type': 'STRENGTH', 'difficulty': 'HIGH'},
                    {'id': '12', 'name': 'CALF RAISES', 'category': 'LEGS', 'muscleGroup': 'ISOLATION', 'type': 'HYPERTROPHY', 'difficulty': 'VOLUME'},
                ]
                writer.writerows(exercises_data)
        
        # Archivo de series de ejercicios (sets)
        exercise_sets_file = os.path.join(self.data_dir, 'exercise_sets.csv')
        if not os.path.exists(exercise_sets_file):
            with open(exercise_sets_file, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=['exercise_id', 'date', 'weight', 'reps', 'rir'])
                writer.writeheader()
                # Añadir datos de ejemplo para el ejercicio 5 (SQUAT)
                writer.writerows([
                    {'exercise_id': '5', 'date': '2023-10-15', 'weight': '150', 'reps': '5', 'rir': '8.0'},
                    {'exercise_id': '5', 'date': '2023-10-15', 'weight': '155', 'reps': '5', 'rir': '8.5'},
                    {'exercise_id': '5', 'date': '2023-10-15', 'weight': '160', 'reps': '5', 'rir': '9.5'},
                ])
        
        # Archivo de métricas del usuario
        user_metrics_file = os.path.join(self.data_dir, 'user_metrics.json')
        if not os.path.exists(user_metrics_file):
            metrics = {
                'dailySteps': 12482,
                'height': 188,
                'weight': 84.2,
                'lastUpdated': datetime.now().isoformat()
            }
            with open(user_metrics_file, 'w') as f:
                json.dump(metrics, f, indent=2)
    
    # ========================
    # MÉTODOS DE SESIONES DE ENTRENAMIENTO
    # ========================
    
    def get_all_training_sessions(self) -> List[Dict]:
        """Obtener todas las sesiones de entrenamiento"""
        sessions = []
        training_sessions_file = os.path.join(self.data_dir, 'training_sessions.csv')
        
        with open(training_sessions_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                sessions.append({
                    'id': row['id'],
                    'timestamp': row['timestamp'],
                    'targetGroup': row['targetGroup'],
                    'duration': int(row['duration']),
                    'intensity': int(row['intensity']),
                    'type': row['type']
                })
        
        # Ordenar por timestamp descendente
        sessions.sort(key=lambda x: x['timestamp'], reverse=True)
        return sessions
    
    def get_training_session(self, session_id: str) -> Optional[Dict]:
        """Obtener una sesión de entrenamiento específica"""
        sessions = self.get_all_training_sessions()
        return next((s for s in sessions if s['id'] == session_id), None)
    
    def add_training_session(self, timestamp: str, targetGroup: str, duration: int, intensity: int, type: str) -> Dict:
        """Añadir una nueva sesión de entrenamiento"""
        session_id = str(uuid.uuid4())[:8]
        training_sessions_file = os.path.join(self.data_dir, 'training_sessions.csv')
        
        new_session = {
            'id': session_id,
            'timestamp': timestamp,
            'targetGroup': targetGroup,
            'duration': duration,
            'intensity': intensity,
            'type': type
        }
        
        # Leer sesiones existentes
        sessions = []
        with open(training_sessions_file, 'r') as f:
            reader = csv.DictReader(f)
            sessions = list(reader)
        
        # Añadir nueva sesión
        sessions.insert(0, new_session)
        
        # Escribir de vuelta
        with open(training_sessions_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['id', 'timestamp', 'targetGroup', 'duration', 'intensity', 'type'])
            writer.writeheader()
            writer.writerows(sessions)
        
        return new_session
    
    def update_training_session(self, session_id: str, data: Dict) -> Optional[Dict]:
        """Actualizar una sesión de entrenamiento"""
        training_sessions_file = os.path.join(self.data_dir, 'training_sessions.csv')
        sessions = []
        found = False
        
        with open(training_sessions_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['id'] == session_id:
                    row.update(data)
                    found = True
                sessions.append(row)
        
        if not found:
            return None
        
        with open(training_sessions_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['id', 'timestamp', 'targetGroup', 'duration', 'intensity', 'type'])
            writer.writeheader()
            writer.writerows(sessions)
        
        return self.get_training_session(session_id)
    
    def delete_training_session(self, session_id: str) -> bool:
        """Eliminar una sesión de entrenamiento"""
        training_sessions_file = os.path.join(self.data_dir, 'training_sessions.csv')
        sessions = []
        found = False
        
        with open(training_sessions_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['id'] != session_id:
                    sessions.append(row)
                else:
                    found = True
        
        if not found:
            return False
        
        with open(training_sessions_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['id', 'timestamp', 'targetGroup', 'duration', 'intensity', 'type'])
            writer.writeheader()
            writer.writerows(sessions)
        
        return True
    
    # ========================
    # MÉTODOS DE EJERCICIOS
    # ========================
    
    def get_all_exercises(self) -> List[Dict]:
        """Obtener todos los ejercicios"""
        exercises = []
        exercises_file = os.path.join(self.data_dir, 'exercises.csv')
        
        with open(exercises_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                exercise_id = row['id']
                sets = self.get_exercise_sets(exercise_id)
                exercises.append({
                    'id': exercise_id,
                    'name': row['name'],
                    'category': row['category'],
                    'muscleGroup': row['muscleGroup'],
                    'type': row['type'],
                    'difficulty': row['difficulty'],
                    'sets': sets
                })
        
        return exercises
    
    def get_exercise(self, exercise_id: str) -> Optional[Dict]:
        """Obtener un ejercicio específico"""
        exercises = self.get_all_exercises()
        return next((e for e in exercises if e['id'] == exercise_id), None)
    
    def add_exercise(self, name: str, category: str, muscleGroup: str, type: str, difficulty: str) -> Dict:
        """Añadir un nuevo ejercicio"""
        exercise_id = str(uuid.uuid4())[:8]
        exercises_file = os.path.join(self.data_dir, 'exercises.csv')
        
        new_exercise = {
            'id': exercise_id,
            'name': name,
            'category': category,
            'muscleGroup': muscleGroup,
            'type': type,
            'difficulty': difficulty
        }
        
        # Leer ejercicios existentes
        exercises = []
        with open(exercises_file, 'r') as f:
            reader = csv.DictReader(f)
            exercises = list(reader)
        
        # Añadir nuevo ejercicio
        exercises.append(new_exercise)
        
        # Escribir de vuelta
        with open(exercises_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['id', 'name', 'category', 'muscleGroup', 'type', 'difficulty'])
            writer.writeheader()
            writer.writerows(exercises)
        
        return {**new_exercise, 'sets': []}
    
    def update_exercise(self, exercise_id: str, data: Dict) -> Optional[Dict]:
        """Actualizar un ejercicio"""
        exercises_file = os.path.join(self.data_dir, 'exercises.csv')
        exercises = []
        found = False
        
        with open(exercises_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['id'] == exercise_id:
                    row.update(data)
                    found = True
                exercises.append(row)
        
        if not found:
            return None
        
        with open(exercises_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['id', 'name', 'category', 'muscleGroup', 'type', 'difficulty'])
            writer.writeheader()
            writer.writerows(exercises)
        
        return self.get_exercise(exercise_id)
    
    def delete_exercise(self, exercise_id: str) -> bool:
        """Eliminar un ejercicio"""
        exercises_file = os.path.join(self.data_dir, 'exercises.csv')
        exercises = []
        found = False
        
        with open(exercises_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['id'] != exercise_id:
                    exercises.append(row)
                else:
                    found = True
        
        if not found:
            return False
        
        # También eliminar las series asociadas
        exercise_sets_file = os.path.join(self.data_dir, 'exercise_sets.csv')
        sets = []
        with open(exercise_sets_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['exercise_id'] != exercise_id:
                    sets.append(row)
        
        with open(exercise_sets_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['exercise_id', 'date', 'weight', 'reps', 'rir'])
            writer.writeheader()
            writer.writerows(sets)
        
        # Escribir ejercicios de vuelta
        with open(exercises_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['id', 'name', 'category', 'muscleGroup', 'type', 'difficulty'])
            writer.writeheader()
            writer.writerows(exercises)
        
        return True
    
    # ========================
    # MÉTODOS DE SERIES DE EJERCICIOS
    # ========================
    
    def get_exercise_sets(self, exercise_id: str) -> Optional[List[Dict]]:
        """Obtener todas las series de un ejercicio"""
        # Primero verificar que el ejercicio existe
        exercises_file = os.path.join(self.data_dir, 'exercises.csv')
        exercise_exists = False
        
        with open(exercises_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['id'] == exercise_id:
                    exercise_exists = True
                    break
        
        if not exercise_exists:
            return None
        
        sets = []
        exercise_sets_file = os.path.join(self.data_dir, 'exercise_sets.csv')
        
        with open(exercise_sets_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['exercise_id'] == exercise_id:
                    sets.append({
                        'date': row['date'],
                        'weight': float(row['weight']),
                        'reps': int(row['reps']),
                        'rir': float(row['rir'])
                    })
        
        return sets
    
    def add_exercise_set(self, exercise_id: str, date: str, weight: float, reps: int, rir: float) -> Optional[Dict]:
        """Añadir una nueva serie a un ejercicio"""
        # Verificar que el ejercicio existe
        exercise = self.get_exercise(exercise_id)
        if not exercise:
            return None
        
        exercise_sets_file = os.path.join(self.data_dir, 'exercise_sets.csv')
        
        new_set = {
            'exercise_id': exercise_id,
            'date': date,
            'weight': weight,
            'reps': reps,
            'rir': rir
        }
        
        # Leer series existentes
        sets = []
        with open(exercise_sets_file, 'r') as f:
            reader = csv.DictReader(f)
            sets = list(reader)
        
        # Añadir nueva serie
        sets.append(new_set)
        
        # Escribir de vuelta
        with open(exercise_sets_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['exercise_id', 'date', 'weight', 'reps', 'rir'])
            writer.writeheader()
            writer.writerows(sets)
        
        # Retornar el ejercicio actualizado
        return self.get_exercise(exercise_id)
    
    # ========================
    # MÉTODOS DE MÉTRICAS DEL USUARIO
    # ========================
    
    def get_user_metrics(self) -> Dict:
        """Obtener métricas del usuario"""
        user_metrics_file = os.path.join(self.data_dir, 'user_metrics.json')
        
        with open(user_metrics_file, 'r') as f:
            metrics = json.load(f)
        
        return metrics
    
    def update_user_metrics(self, data: Dict) -> Dict:
        """Actualizar métricas del usuario"""
        user_metrics_file = os.path.join(self.data_dir, 'user_metrics.json')
        
        # Obtener métricas actuales
        with open(user_metrics_file, 'r') as f:
            metrics = json.load(f)
        
        # Actualizar con nuevos datos
        metrics.update(data)
        metrics['lastUpdated'] = datetime.now().isoformat()
        
        # Escribir de vuelta
        with open(user_metrics_file, 'w') as f:
            json.dump(metrics, f, indent=2)
        
        return metrics
