"""
Unit tests for Authentication module
Модульные тесты для аутентификации
"""
import pytest
from app import create_app
from models import db, User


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


def test_register_user(client):
    """Тест регистрации пользователя"""
    user_data = {
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'test123',
        'role': 'user'
    }
    
    response = client.post('/api/auth/register', json=user_data)
    
    assert response.status_code == 201
    assert response.get_json()['message'] == 'User registered successfully'
    assert 'password' not in response.get_json()['user']
    assert response.get_json()['user']['username'] == 'testuser'
    assert response.get_json()['user']['email'] == 'test@example.com'


def test_login_success(client):
    """Тест успешного входа"""
    # Сначала создаем пользователя
    user_data = {
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'test123',
        'role': 'user'
    }
    client.post('/api/auth/register', json=user_data)
    
    # Входим
    login_data = {
        'username': 'testuser',
        'password': 'test123'
    }
    response = client.post('/api/auth/login', json=login_data)
    
    assert response.status_code == 200
    assert 'access_token' in response.get_json()
    assert 'user' in response.get_json()
    assert response.get_json()['user']['username'] == 'testuser'


def test_password_hashing(client):
    """Тест хеширования паролей"""
    # Проверяем, что пароли хешируются
    user_data = {
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'test123',
        'role': 'user'
    }
    client.post('/api/auth/register', json=user_data)
    
    # Получаем пользователя из базы
    user = db.session.get(User, User.username == 'testuser').first()
    
    # Проверяем, что пароль хеширован
    assert user.password_hash is not None
    assert user.password_hash != 'test123'
    assert user.check_password('test123')
    assert not user.check_password('wrongpassword')