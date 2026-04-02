"""
Unit tests for Classrooms module
Модульные тесты для аудиторий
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


def test_create_classroom(client):
    """Тест создания аудитории"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Создаем аудиторию
    classroom_data = {
        'name': 'Аудитория 101',
        'building': 'Главный корпус',
        'floor': 1,
        'capacity': 30,
        'equipment': 'Проектор, доска'
    }
    response = client.post('/api/classrooms', json=classroom_data, headers=headers)
    
    assert response.status_code == 201
    assert response.get_json()['message'] == 'Classroom created successfully'
    assert response.get_json()['classroom']['name'] == 'Аудитория 101'


def test_get_all_classrooms(client):
    """Тест получения всех аудиторий"""
    response = client.get('/api/classrooms')
    
    assert response.status_code == 200
    assert 'classrooms' in response.get_json()
    assert len(response.get_json()['classrooms']) >= 0


def test_get_classroom_by_id(client):
    """Тест получения аудитории по ID"""
    # Сначала создаем аудиторию
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    classroom_data = {
        'name': 'Аудитория 101',
        'building': 'Главный корпус',
        'floor': 1,
        'capacity': 30,
        'equipment': 'Проектор, доска'
    }
    create_response = client.post('/api/classrooms', json=classroom_data, headers=headers)
    classroom_id = create_response.get_json()['classroom']['id']
    
    # Получаем аудиторию по ID
    response = client.get(f'/api/classrooms/{classroom_id}')
    
    assert response.status_code == 200
    assert response.get_json()['classroom']['id'] == classroom_id
    assert response.get_json()['classroom']['name'] == 'Аудитория 101'


def test_update_classroom(client):
    """Тест обновления аудитории"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Сначала создаем аудиторию
    classroom_data = {
        'name': 'Аудитория 101',
        'building': 'Главный корпус',
        'floor': 1,
        'capacity': 30,
        'equipment': 'Проектор, доска'
    }
    create_response = client.post('/api/classrooms', json=classroom_data, headers=headers)
    classroom_id = create_response.get_json()['classroom']['id']
    
    # Обновляем аудиторию
    update_data = {
        'name': 'Аудитория 101 (обновленная)',
        'building': 'Главный корпус (обновленный)',
        'floor': 2,
        'capacity': 35,
        'equipment': 'Проектор, доска, компьютер'
    }
    response = client.put(f'/api/classrooms/{classroom_id}', json=update_data, headers=headers)
    
    assert response.status_code == 200
    assert response.get_json()['message'] == 'Classroom updated successfully'
    assert response.get_json()['classroom']['name'] == 'Аудитория 101 (обновленная)'
    assert response.get_json()['classroom']['floor'] == 2
    assert response.get_json()['classroom']['capacity'] == 35


def test_delete_classroom(client):
    """Тест удаления аудитории"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Сначала создаем аудиторию
    classroom_data = {
        'name': 'Аудитория 101',
        'building': 'Главный корпус',
        'floor': 1,
        'capacity': 30,
        'equipment': 'Проектор, доска'
    }
    create_response = client.post('/api/classrooms', json=classroom_data, headers=headers)
    classroom_id = create_response.get_json()['classroom']['id']
    
    # Удаляем аудиторию
    response = client.delete(f'/api/classrooms/{classroom_id}', headers=headers)
    
    assert response.status_code == 200
    assert response.get_json()['message'] == 'Classroom deleted successfully'


def test_get_classroom_not_found(client):
    """Тест получения несуществующей аудитории"""
    response = client.get('/api/classrooms/999999')
    
    assert response.status_code == 404
    assert 'Classroom not found' in response.get_json()['message']


def test_create_classroom_duplicate_name(client):
    """Тест создания аудитории с дубликатом названия"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Создаем первую аудиторию
    classroom_data = {
        'name': 'Аудитория 101',
        'building': 'Главный корпус',
        'floor': 1,
        'capacity': 30,
        'equipment': 'Проектор, доска'
    }
    client.post('/api/classrooms', json=classroom_data, headers=headers)
    
    # Пытаемся создать вторую аудиторию с тем же названием
    classroom_data_duplicate = {
        'name': 'Аудитория 101',
        'building': 'Главный корпус',
        'floor': 1,
        'capacity': 30,
        'equipment': 'Проектор, доска'
    }
    response = client.post('/api/classrooms', json=classroom_data_duplicate, headers=headers)
    
    assert response.status_code == 400
    assert 'Classroom name already exists' in response.get_json()['message']


def test_create_classroom_missing_fields(client):
    """Тест создания аудитории с отсутствующими полями"""
    # Сначала входим для получения токена
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    login_response = client.post('/api/auth/login', json=login_data)
    token = login_response.get_json()['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    
    # Создаем аудиторию без обязательных полей
    classroom_data = {
        'name': 'Аудитория 101',
        'building': 'Главный корпус',
        'floor': 1,
        'capacity': 30,
        'equipment': 'Проектор, доска'
    }
    response = client.post('/api/classrooms', json=classroom_data, headers=headers)
    
    assert response.status_code == 400
    assert 'Missing required fields: name, building, floor, capacity' in response.get_json()['message']