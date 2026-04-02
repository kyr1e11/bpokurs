"""
Pytest configuration
Конфигурация pytest для всех тестов
"""
import pytest
import sys
import os

# Добавляем родительскую директорию в sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from models import db


@pytest.fixture(scope='session')
def app():
    """Create test application"""
    app = create_app('testing')
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    # Создаем все таблицы
    with app.app_context():
        db.create_all()
    
    yield app
    
    # Очистка после тестов
    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture(scope='session')
def client(app):
    """Create test client"""
    return app.test_client()


@pytest.fixture(scope='session')
def admin_token(client):
    """Create admin token for authenticated requests"""
    # Регистрируем админа
    user_data = {
        'username': 'admin',
        'email': 'admin@example.com',
        'password': 'admin123',
        'role': 'admin'
    }
    client.post('/api/auth/register', json=user_data)
    
    # Входим
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    response = client.post('/api/auth/login', json=login_data)
    token = response.json()['access_token']
    
    return {
        'Authorization': f'Bearer {token}'
    }


@pytest.fixture(scope='session')
def test_user(client):
    """Create test user token"""
    # Регистрируем тестового пользователя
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
    token = response.json()['access_token']
    
    return {
        'Authorization': f'Bearer {token}'
    }


@pytest.fixture(scope='session')
def sample_course(client, admin_token):
    """Create sample course for tests"""
    headers = admin_token
    
    course_data = {
        'name': 'Программирование',
        'code': 'PROG101',
        'description': 'Курс программирования на Python',
        'credits': 4
    }
    response = client.post('/api/courses', json=course_data, headers=headers)
    
    return response.json()['course']['id']


@pytest.fixture(scope='session')
def sample_classroom(client, admin_token):
    """Create sample classroom for tests"""
    headers = admin_token
    
    classroom_data = {
        'name': 'Аудитория 101',
        'building': 'Главный корпус',
        'floor': 1,
        'capacity': 30,
        'equipment': 'Проектор, доска'
    }
    response = client.post('/api/classrooms', json=classroom_data, headers=headers)
    
    return response.json()['classroom']['id']


@pytest.fixture(scope='session')
def sample_teacher(client, admin_token):
    """Create sample teacher for tests"""
    headers = admin_token
    
    teacher_data = {
        'first_name': 'Иван',
        'last_name': 'Петров',
        'email': 'ivan@example.com',
        'department': 'Кафедра информатики'
    }
    response = client.post('/api/teachers', json=teacher_data, headers=headers)
    
    return response.json()['teacher']['id']


@pytest.fixture(scope='session')
def sample_student(client, admin_token):
    """Create sample student for tests"""
    headers = admin_token
    
    student_data = {
        'first_name': 'Анна',
        'last_name': 'Сидорова',
        'email': 'anna@example.com',
        'student_id': 'STU001',
        'group': 'Группа 1',
        'year': 1
    }
    response = client.post('/api/students', json=student_data, headers=headers)
    
    return response.json()['student']['id']


@pytest.fixture(scope='session')
def sample_class(client, admin_token, sample_course, sample_classroom, sample_teacher):
    """Create sample class for tests"""
    headers = admin_token
    
    class_data = {
        'name': 'Лекция по программированию',
        'day_of_week': 1,
        'start_time': '09:00',
        'end_time': '10:30',
        'class_type': 'lecture',
        'course_id': sample_course,
        'classroom_id': sample_classroom,
        'teacher_id': sample_teacher
    }
    response = client.post('/api/classes', json=class_data, headers=headers)
    
    return response.json()['class']['id']