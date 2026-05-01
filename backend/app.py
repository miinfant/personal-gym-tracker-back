from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime
import json
from data_manager import DataManager

app = Flask(__name__)
CORS(app)

# Inicializar el gestor de datos
data_manager = DataManager()

# ========================
# ENDPOINTS DE ENTRENAMIENTOS
# ========================

@app.route('/api/trainingSessions', methods=['GET'])
def get_training_sessions():
    """Obtener todas las sesiones de entrenamiento"""
    sessions = data_manager.get_all_training_sessions()
    return jsonify(sessions), 200


@app.route('/api/trainingSessions', methods=['POST'])
def create_training_session():
    """Crear una nueva sesión de entrenamiento"""
    data = request.get_json()
    
    # Validar datos requeridos
    required_fields = ['timestamp', 'targetGroup', 'duration', 'intensity', 'type']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields'}), 400
    
    # Crear la sesión
    session = data_manager.add_training_session(
        timestamp=data['timestamp'],
        targetGroup=data['targetGroup'],
        duration=data['duration'],
        intensity=data['intensity'],
        type=data['type']
    )
    
    return jsonify(session), 201


@app.route('/api/trainingSessions/<session_id>', methods=['GET'])
def get_training_session(session_id):
    """Obtener una sesión de entrenamiento específica"""
    session = data_manager.get_training_session(session_id)
    if not session:
        return jsonify({'error': 'Session not found'}), 404
    return jsonify(session), 200


@app.route('/api/trainingSessions/<session_id>', methods=['PUT'])
def update_training_session(session_id):
    """Actualizar una sesión de entrenamiento"""
    data = request.get_json()
    session = data_manager.update_training_session(session_id, data)
    if not session:
        return jsonify({'error': 'Session not found'}), 404
    return jsonify(session), 200


@app.route('/api/trainingSessions/<session_id>', methods=['DELETE'])
def delete_training_session(session_id):
    """Eliminar una sesión de entrenamiento"""
    success = data_manager.delete_training_session(session_id)
    if not success:
        return jsonify({'error': 'Session not found'}), 404
    return jsonify({'message': 'Session deleted successfully'}), 200


# ========================
# ENDPOINTS DE EJERCICIOS
# ========================

@app.route('/api/exercises', methods=['GET'])
def get_exercises():
    """Obtener todos los ejercicios"""
    exercises = data_manager.get_all_exercises()
    return jsonify(exercises), 200


@app.route('/api/exercises', methods=['POST'])
def create_exercise():
    """Crear un nuevo ejercicio"""
    data = request.get_json()
    
    # Validar datos requeridos
    required_fields = ['name', 'category', 'muscleGroup', 'type', 'difficulty']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields'}), 400
    
    # Crear el ejercicio
    exercise = data_manager.add_exercise(
        name=data['name'],
        category=data['category'],
        muscleGroup=data['muscleGroup'],
        type=data['type'],
        difficulty=data['difficulty']
    )
    
    return jsonify(exercise), 201


@app.route('/api/exercises/<exercise_id>', methods=['GET'])
def get_exercise(exercise_id):
    """Obtener un ejercicio específico"""
    exercise = data_manager.get_exercise(exercise_id)
    if not exercise:
        return jsonify({'error': 'Exercise not found'}), 404
    return jsonify(exercise), 200


@app.route('/api/exercises/<exercise_id>', methods=['PUT'])
def update_exercise(exercise_id):
    """Actualizar un ejercicio"""
    data = request.get_json()
    exercise = data_manager.update_exercise(exercise_id, data)
    if not exercise:
        return jsonify({'error': 'Exercise not found'}), 404
    return jsonify(exercise), 200


@app.route('/api/exercises/<exercise_id>', methods=['DELETE'])
def delete_exercise(exercise_id):
    """Eliminar un ejercicio"""
    success = data_manager.delete_exercise(exercise_id)
    if not success:
        return jsonify({'error': 'Exercise not found'}), 404
    return jsonify({'message': 'Exercise deleted successfully'}), 200


# ========================
# ENDPOINTS DE SERIES DE EJERCICIOS
# ========================

@app.route('/api/exercises/<exercise_id>/sets', methods=['GET'])
def get_exercise_sets(exercise_id):
    """Obtener todas las series de un ejercicio"""
    sets = data_manager.get_exercise_sets(exercise_id)
    if sets is None:
        return jsonify({'error': 'Exercise not found'}), 404
    return jsonify(sets), 200


@app.route('/api/exercises/<exercise_id>/sets', methods=['POST'])
def add_exercise_set(exercise_id):
    """Añadir una nueva serie a un ejercicio"""
    data = request.get_json()
    
    # Validar datos requeridos
    required_fields = ['date', 'weight', 'reps', 'rir']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields'}), 400
    
    # Añadir la serie
    exercise = data_manager.add_exercise_set(
        exercise_id=exercise_id,
        date=data['date'],
        weight=data['weight'],
        reps=data['reps'],
        rir=data['rir']
    )
    
    if not exercise:
        return jsonify({'error': 'Exercise not found'}), 404
    
    return jsonify(exercise), 201


# ========================
# ENDPOINTS DE MÉTRICAS DEL USUARIO
# ========================

@app.route('/api/user/metrics', methods=['GET'])
def get_user_metrics():
    """Obtener métricas del usuario"""
    metrics = data_manager.get_user_metrics()
    return jsonify(metrics), 200


@app.route('/api/user/metrics', methods=['PUT'])
def update_user_metrics():
    """Actualizar métricas del usuario"""
    data = request.get_json()
    metrics = data_manager.update_user_metrics(data)
    return jsonify(metrics), 200


# ========================
# HEALTH CHECK
# ========================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Verificar que el servidor está corriendo"""
    return jsonify({'status': 'ok', 'timestamp': datetime.now().isoformat()}), 200


# ========================
# MANEJO DE ERRORES
# ========================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    print("🚀 Gym Progress Backend iniciado en http://localhost:8200")
    app.run(debug=True, port=8200)
