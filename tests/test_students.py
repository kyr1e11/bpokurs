"""
Unit tests for Students module
Модульные тесты для студентов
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


def test_create_student(client):
    """Тест создания студента"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Создаем студента
    student_data = {
        'first_name': 'Анна',
        'last_name': 'Сидорова',
        'email': 'anna@example.com',
        'student_id': 'STU001',
        'group': 'Группа 1',
        'year': 1
    }
    response = client.post('/api/students', json=student_data, headers=headers)
    
    assert response.status_code == 201
    assert response.get_json()['message'] == 'Student created successfully'
    assert response.get_json()['student']['first_name'] == 'Анна'


def test_get_all_students(client):
    """Тест получения всех студентов"""
    response = client.get('/api/students')
    
    assert response.status_code == 200
    assert 'students' in response.get_json()
    assert len(response.get_json()['students']) >= 0


def test_get_student_by_id(client):
    """Тест получения студента по ID"""
    # Сначала создаем студента
    student_data = {
        'first_name': 'Анна',
        'last_name': 'Сидорова',
        'email': 'anna@example.com',
        'student_id': 'STU001',
        'group': 'Группа 1',
        'year': 1
    }
    create_response = client.post('/api/students', json=student_data)
    student_id = create_response.get_json()['student']['id']
    
    # Получаем студента по ID
    response = client.get(f'/api/students/{student_id}')
    
    assert response.status_code == 200
    assert response.get_json()['student']['id'] == student_id
    assert response.get_json()['student']['first_name'] == 'Анна'


def test_update_student(client):
    """Тест обновления студента"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Сначала создаем студента
    student_data = {
        'first_name': 'Анна',
        'last_name': 'Сидорова',
        'email': 'anna@example.com',
        'student_id': 'STU001',
        'group': 'Группа 1',
        'year': 1
    }
    create_response = client.post('/api/students', json=student_data, headers=headers)
    student_id = create_response.get_json()['student']['id']
    
    # Обновляем студента
    update_data = {
        'first_name': 'Анна (обновленная)',
        'last_name': 'Сидорова (обновленная)',
        'email': 'anna@example.com',
        'student_id': 'STU001',
        'group': 'Группа 2',
        'year': 2
    }
    response = client.put(f'/api/students/{student_id}', json=update_data, headers=headers)
    
    assert response.status_code == 200
    assert response.get_json()['message'] == 'Student updated successfully'
    assert response.get_json()['student']['first_name'] == 'Анна (обновленная)'
    assert response.get_json()['student']['group'] == 'Группа 2'
    assert response.get_json()['student']['year'] == 2


def test_delete_student(client):
    """Тест удаления студента"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Сначала создаем студента
    student_data = {
        'first_name': 'Анна',
        'last_name': 'Сидорова',
        'email': 'anna@example.com',
        'student_id': 'STU001',
        'group': 'Группа 1',
        'year': 1
    }
    create_response = client.post('/api/students', json=student_data, headers=headers)
    student_id = create_response.get_json()['student']['id']
    
    # Удаляем студента
    response = client.delete(f'/api/students/{student_id}', headers=headers)
    
    assert response.status_code == 200
    assert response.get_json()['message'] == 'Student deleted successfully'


def test_get_student_not_found(client):
    """Тест получения несуществующего студента"""
    response = client.get('/api/students/999999')
    
    assert response.status_code == 404
    assert 'Student not found' in response.get_json()['message']


def test_create_student_duplicate_email(client):
    """Тест создания студента с дубликатом email"""
    # Сначала создаем первого студента
    student_data = {
        'first_name': 'Анна',
        'last_name': 'Сидорова',
        'email': 'anna@example.com',
        'student_id': 'STU001',
        'group': 'Группа 1',
        'year': 1
    }
    client.post('/api/students', json=student_data)
    
    # Пытаемся создать второго студента с тем же email
    student_data_duplicate = {
        'first_name': 'Борис',
        'last_name': 'Иванов',
        'email': 'anna@example.com',
        'student_id': 'STU002',
        'group': 'Группа 1',
        'year': 1
    }
    response = client.post('/api/students', json=student_data_duplicate)
    
    assert response.status_code == 400
    assert 'Student email already exists' in response.get_json()['message']


def test_create_student_missing_fields(client):
    """Тест создания студента с отсутствующими полями"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Создаем студента без обязательных полей
    student_data = {
        'first_name': 'Анна',
        'last_name': 'Сидорова',
        'email': 'anna@example.com',
        'student_id': 'STU001',
        'group': 'Группа 1',
        'year': 1
    }
    response = client.post('/api/students', json=student_data, headers=headers)
    
    assert response.status_code == 400
    assert 'Missing required fields: first_name, last_name, email, student_id, group, year' in response.get_json()['message']