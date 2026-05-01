"""
Archivo de configuración de la API
Actualiza estas variables según tu entorno
"""

# API Configuration
API_BASE_URL = "http://localhost:5000/api"

# Endpoints de Entrenamientos
TRAINING_ENDPOINTS = {
    'list': f"{API_BASE_URL}/trainingSessions",
    'create': f"{API_BASE_URL}/trainingSessions",
    'get': f"{API_BASE_URL}/trainingSessions/{{session_id}}",
    'update': f"{API_BASE_URL}/trainingSessions/{{session_id}}",
    'delete': f"{API_BASE_URL}/trainingSessions/{{session_id}}"
}

# Endpoints de Ejercicios
EXERCISE_ENDPOINTS = {
    'list': f"{API_BASE_URL}/exercises",
    'create': f"{API_BASE_URL}/exercises",
    'get': f"{API_BASE_URL}/exercises/{{exercise_id}}",
    'update': f"{API_BASE_URL}/exercises/{{exercise_id}}",
    'delete': f"{API_BASE_URL}/exercises/{{exercise_id}}",
    'sets_list': f"{API_BASE_URL}/exercises/{{exercise_id}}/sets",
    'sets_add': f"{API_BASE_URL}/exercises/{{exercise_id}}/sets"
}

# Endpoints de Métricas
USER_ENDPOINTS = {
    'metrics_get': f"{API_BASE_URL}/user/metrics",
    'metrics_update': f"{API_BASE_URL}/user/metrics"
}

# Health Check
HEALTH_CHECK = f"{API_BASE_URL}/health"
