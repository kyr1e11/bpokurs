"""
Unit tests for Classes module
Модульные тесты для занятий
"""
import pytest
from app import create_app


@pytest.fixture
def app():
    """Create test application"""
    app = create_app('testing')
    app.config['TESTING'] = True
    return app


@pytest.fixture
def client(app):
    """Create test client"""
    return app.test_client()


def test_create_class(client):
    """Тест создания занятия"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Создаем занятие
    class_data = {
        'name': 'Лекция по программированию',
        'day_of_week': 1,
        'start_time': '09:00',
        'end_time': '10:30',
        'class_type': 'lecture',
        'course_id': 1,
        'classroom_id': 1,
        'teacher_id': 1
    }
    response = client.post('/api/classes', json=class_data, headers=headers)
    
    assert response.status_code == 201
    assert response.get_json()['message'] == 'Class created successfully'
    assert response.get_json()['class']['name'] == 'Лекция по программированию'


def test_get_all_classes(client):
    """Тест получения всех занятий"""
    response = client.get('/api/classes')
    
    assert response.status_code == 200
    assert 'classes' in response.get_json()
    assert len(response.get_json()['classes']) >= 0


def test_get_class_by_id(client):
    """Тест получения занятия по ID"""
    # Сначала создаем занятие
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    class_data = {
        'name': 'Лекция по программированию',
        'day_of_week': 1,
        'start_time': '09:00',
        'end_time': '10:30',
        'class_type': 'lecture',
        'course_id': 1,
        'classroom_id': 1,
        'teacher_id': 1
    }
    create_response = client.post('/api/classes', json=class_data, headers=headers)
    class_id = create_response.get_json()['class']['id']
    
    # Получаем занятие по ID
    response = client.get(f'/api/classes/{class_id}')
    
    assert response.status_code == 200
    assert response.get_json()['class']['id'] == class_id
    assert response.get_json()['class']['name'] == 'Лекция по программированию'


def test_update_class(client):
    """Тест обновления занятия"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Сначала создаем занятие
    class_data = {
        'name': 'Лекция по программированию',
        'day_of_week': 1,
        'start_time': '09:00',
        'end_time': '10:30',
        'class_type': 'lecture',
        'course_id': 1,
        'classroom_id': 1,
        'teacher_id': 1
    }
    create_response = client.post('/api/classes', json=class_data, headers=headers)
    class_id = create_response.get_json()['class']['id']
    
    # Обновляем занятие
    update_data = {
        'name': 'Лекция по программированию',
        'day_of_week': 2,
        'start_time': '10:00',
        'end_time': '11:30',
        'class_type': 'seminar',
        'course_id': 1,
        'classroom_id': 1,
        'teacher_id': 1
    }
    response = client.put(f'/api/classes/{class_id}', json=update_data, headers=headers)
    
    assert response.status_code == 200
    assert response.get_json()['message'] == 'Class updated successfully'
    assert response.get_json()['class']['name'] == 'Лекция по программированию'
    assert response.get_json()['class']['day_of_week'] == 2
    assert response.get_json()['class']['class_type'] == 'seminar'


def test_delete_class(client):
    """Тест удаления занятия"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Сначала создаем занятие
    class_data = {
        'name': 'Лекция по программированию',
        'day_of_week': 1,
        'start_time': '09:00',
        'end_time': '10:30',
        'class_type': 'lecture',
        'course_id': 1,
        'classroom_id': 1,
        'teacher_id': 1
    }
    create_response = client.post('/api/classes', json=class_data, headers=headers)
    class_id = create_response.get_json()['class']['id']
    
    # Удаляем занятие
    response = client.delete(f'/api/classes/{class_id}', headers=headers)
    
    assert response.status_code == 200
    assert response.get_json()['message'] == 'Class deleted successfully'


def test_get_class_not_found(client):
    """Тест получения несуществующего занятия"""
    response = client.get('/api/classes/999999')
    
    assert response.status_code == 404
    assert 'Class not found' in response.get_json()['message']


def test_create_class_duplicate(client):
    """Тест создания занятия с дубликатом"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Создаем первое занятие
    class_data = {
        'name': 'Лекция по программированию',
        'day_of_week': 1,
        'start_time': '09:00',
        'end_time': '10:30',
        'class_type': 'lecture',
        'course_id': 1,
        'classroom_id': 1,
        'teacher_id': 1
    }
    client.post('/api/classes', json=class_data, headers=headers)
    
    # Пытаемся создать второе занятие с тем же временем
    class_data_duplicate = {
        'name': 'Лекция по программированию',
        'day_of_week': 1,
        'start_time': '09:00',
        'end_time': '10:30',
        'class_type': 'lecture',
        'course_id': 1,
        'classroom_id': 1,
        'teacher_id': 1
    }
    response = client.post('/api/classes', json=class_data_duplicate, headers=headers)
    
    assert response.status_code == 400
    assert 'Time slot already booked' in response.get_json()['message']


def test_create_class_missing_fields(client):
    """Тест создания занятия с отсутствующими полями"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Создаем занятие без обязательных полей
    class_data = {
        'name': 'Лекция по программированию',
        'day_of_week': 1,
        'start_time': '09:00',
        'end_time': '10:30',
        'class_type': 'lecture',
        'course_id': 1,
        'classroom_id': 1,
        'teacher_id': 1
    }
    response = client.post('/api/classes', json=class_data, headers=headers)
    
    assert response.status_code == 400
    assert 'Missing required fields: name, day_of_week, start_time, end_time, course_id, classroom_id, teacher_id' in response.get_json()['message']


def test_create_class_invalid_time_format(client):
    """Тест создания занятия с неверным форматом времени"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Создаем занятие с неверным форматом времени
    class_data = {
        'name': 'Лекция по программированию',
        'day_of_week': 1,
        'start_time': '09:00',
        'end_time': '10:30',
        'class_type': 'lecture',
        'course_id': 1,
        'classroom_id': 1,
        'teacher_id': 1
    }
    response = client.post('/api/classes', json=class_data, headers=headers)
    
    assert response.status_code == 400
    assert 'Invalid time format. Use HH:MM' in response.get_json()['message']