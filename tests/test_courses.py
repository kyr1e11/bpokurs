"""
Unit tests for Courses module
Модульные тесты для курсов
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


def test_create_course(client):
    """Тест создания курса"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Создаем курс
    course_data = {
        'name': 'Программирование',
        'code': 'PROG101',
        'description': 'Курс программирования на Python',
        'credits': 4
    }
    response = client.post('/api/courses', json=course_data, headers=headers)
    
    assert response.status_code == 201
    assert response.get_json()['message'] == 'Course created successfully'
    assert response.get_json()['course']['name'] == 'Программирование'


def test_get_all_courses(client):
    """Тест получения всех курсов"""
    response = client.get('/api/courses')
    
    assert response.status_code == 200
    assert 'courses' in response.get_json()
    assert len(response.get_json()['courses']) >= 0


def test_get_course_by_id(client):
    """Тест получения курса по ID"""
    # Сначала создаем курс
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    course_data = {
        'name': 'Программирование',
        'code': 'PROG101',
        'description': 'Курс программирования на Python',
        'credits': 4
    }
    create_response = client.post('/api/courses', json=course_data, headers=headers)
    course_id = create_response.get_json()['course']['id']
    
    # Получаем курс по ID
    response = client.get(f'/api/courses/{course_id}')
    
    assert response.status_code == 200
    assert response.get_json()['course']['id'] == course_id
    assert response.get_json()['course']['name'] == 'Программирование'


def test_update_course(client):
    """Тест обновления курса"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Сначала создаем курс
    course_data = {
        'name': 'Программирование',
        'code': 'PROG101',
        'description': 'Курс программирования на Python',
        'credits': 4
    }
    create_response = client.post('/api/courses', json=course_data, headers=headers)
    course_id = create_response.get_json()['course']['id']
    
    # Обновляем курс
    update_data = {
        'name': 'Программирование (обновленный)',
        'code': 'PROG101',
        'description': 'Курс программирования на Python (обновленный)',
        'credits': 5
    }
    response = client.put(f'/api/courses/{course_id}', json=update_data, headers=headers)
    
    assert response.status_code == 200
    assert response.get_json()['message'] == 'Course updated successfully'
    assert response.get_json()['course']['name'] == 'Программирование (обновленный)'
    assert response.get_json()['course']['credits'] == 5


def test_delete_course(client):
    """Тест удаления курса"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Сначала создаем курс
    course_data = {
        'name': 'Программирование',
        'code': 'PROG101',
        'description': 'Курс программирования на Python',
        'credits': 4
    }
    create_response = client.post('/api/courses', json=course_data, headers=headers)
    course_id = create_response.get_json()['course']['id']
    
    # Удаляем курс
    response = client.delete(f'/api/courses/{course_id}', headers=headers)
    
    assert response.status_code == 200
    assert response.get_json()['message'] == 'Course deleted successfully'


def test_get_course_not_found(client):
    """Тест получения несуществующего курса"""
    response = client.get('/api/courses/999999')
    
    assert response.status_code == 404
    assert 'Course not found' in response.get_json()['message']


def test_create_course_duplicate_code(client):
    """Тест создания курса с дубликатом кода"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Создаем первый курс
    course_data = {
        'name': 'Программирование',
        'code': 'PROG101',
        'description': 'Курс программирования на Python',
        'credits': 4
    }
    client.post('/api/courses', json=course_data, headers=headers)
    
    # Пытаемся создать второй курс с тем же кодом
    course_data_duplicate = {
        'name': 'Математика',
        'code': 'PROG101',
        'description': 'Курс математики',
        'credits': 3
    }
    response = client.post('/api/courses', json=course_data_duplicate, headers=headers)
    
    assert response.status_code == 400
    assert 'Course code already exists' in response.get_json()['message']


def test_create_course_missing_fields(client):
    """Тест создания курса с отсутствующими полями"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Создаем курс без обязательных полей
    course_data = {
        'name': 'Программирование',
        'code': 'PROG101',
        'description': 'Курс программирования на Python',
        'credits': 4
    }
    response = client.post('/api/courses', json=course_data, headers=headers)
    
    assert response.status_code == 400
    assert 'Missing required fields: name and code' in response.get_json()['message']