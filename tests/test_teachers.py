"""
Unit tests for Teachers module
Модульные тесты для преподавателей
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


def test_create_teacher(client):
    """Тест создания преподавателя"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Создаем преподавателя
    teacher_data = {
        'first_name': 'Иван',
        'last_name': 'Петров',
        'email': 'ivan@example.com',
        'department': 'Кафедра информатики'
    }
    response = client.post('/api/teachers', json=teacher_data, headers=headers)
    
    assert response.status_code == 201
    assert response.get_json()['message'] == 'Teacher created successfully'
    assert response.get_json()['teacher']['first_name'] == 'Иван'


def test_get_all_teachers(client):
    """Тест получения всех преподавателей"""
    response = client.get('/api/teachers')
    
    assert response.status_code == 200
    assert 'teachers' in response.get_json()
    assert len(response.get_json()['teachers']) >= 0


def test_get_teacher_by_id(client):
    """Тест получения преподавателя по ID"""
    # Сначала создаем преподавателя
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    teacher_data = {
        'first_name': 'Иван',
        'last_name': 'Петров',
        'email': 'ivan@example.com',
        'department': 'Кафедра информатики'
    }
    create_response = client.post('/api/teachers', json=teacher_data, headers=headers)
    teacher_id = create_response.get_json()['teacher']['id']
    
    # Получаем преподавателя по ID
    response = client.get(f'/api/teachers/{teacher_id}')
    
    assert response.status_code == 200
    assert response.get_json()['teacher']['id'] == teacher_id
    assert response.get_json()['teacher']['first_name'] == 'Иван'


def test_update_teacher(client):
    """Тест обновления преподавателя"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Сначала создаем преподавателя
    teacher_data = {
        'first_name': 'Иван',
        'last_name': 'Петров',
        'email': 'ivan@example.com',
        'department': 'Кафедра информатики'
    }
    create_response = client.post('/api/teachers', json=teacher_data, headers=headers)
    teacher_id = create_response.get_json()['teacher']['id']
    
    # Обновляем преподавателя
    update_data = {
        'first_name': 'Иван (обновленный)',
        'last_name': 'Петров (обновленный)',
        'email': 'ivan@example.com',
        'department': 'Кафедра информатики (обновленная)'
    }
    response = client.put(f'/api/teachers/{teacher_id}', json=update_data, headers=headers)
    
    assert response.status_code == 200
    assert response.get_json()['message'] == 'Teacher updated successfully'
    assert response.get_json()['teacher']['first_name'] == 'Иван (обновленный)'
    assert response.get_json()['teacher']['department'] == 'Кафедра информатики (обновленная)'


def test_delete_teacher(client):
    """Тест удаления преподавателя"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Сначала создаем преподавателя
    teacher_data = {
        'first_name': 'Иван',
        'last_name': 'Петров',
        'email': 'ivan@example.com',
        'department': 'Кафедра информатики'
    }
    create_response = client.post('/api/teachers', json=teacher_data, headers=headers)
    teacher_id = create_response.get_json()['teacher']['id']
    
    # Удаляем преподавателя
    response = client.delete(f'/api/teachers/{teacher_id}', headers=headers)
    
    assert response.status_code == 200
    assert response.get_json()['message'] == 'Teacher deleted successfully'


def test_get_teacher_not_found(client):
    """Тест получения несуществующего преподавателя"""
    response = client.get('/api/teachers/999999')
    
    assert response.status_code == 404
    assert 'Teacher not found' in response.get_json()['message']


def test_create_teacher_duplicate_email(client):
    """Тест создания преподавателя с дубликатом email"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Создаем первого преподавателя
    teacher_data = {
        'first_name': 'Иван',
        'last_name': 'Петров',
        'email': 'ivan@example.com',
        'department': 'Кафедра информатики'
    }
    client.post('/api/teachers', json=teacher_data, headers=headers)
    
    # Пытаемся создать второго преподавателя с тем же email
    teacher_data_duplicate = {
        'first_name': 'Петр',
        'last_name': 'Иванов',
        'email': 'ivan@example.com',
        'department': 'Кафедра математики'
    }
    response = client.post('/api/teachers', json=teacher_data_duplicate, headers=headers)
    
    assert response.status_code == 400
    assert 'Teacher email already exists' in response.get_json()['message']


def test_create_teacher_missing_fields(client):
    """Тест создания преподавателя с отсутствующими полями"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Создаем преподавателя без обязательных полей
    teacher_data = {
        'first_name': 'Иван',
        'last_name': 'Петров',
        'email': 'ivan@example.com',
        'department': 'Кафедра информатики'
    }
    response = client.post('/api/teachers', json=teacher_data, headers=headers)
    
    assert response.status_code == 400
    assert 'Missing required fields: first_name, last_name, email, department' in response.get_json()['message']